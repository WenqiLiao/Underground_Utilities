from shapely.geometry import Polygon, Point
from shapely.ops import transform
from pyproj import Transformer

# NYC best-practice projected CRS (feet): NAD83 / New York Long Island (ftUS)
CRS_WGS84 = "EPSG:4326"
CRS_NYC = "EPSG:2263"   # units: US feet

to_nyc = Transformer.from_crs(CRS_WGS84, CRS_NYC, always_xy=True).transform
to_wgs = Transformer.from_crs(CRS_NYC, CRS_WGS84, always_xy=True).transform

def inset_block_corners(block_entry, offset_feet=None):
    """
    Returns a new list of corners for the same polygon inset inward.
    If offset_feet is None, determines it dynamically based on the 
    distance from the centroid to the closest corner (plus a small margin).
    """
    poly_wgs = Polygon(block_entry["corners"])
    if not poly_wgs.is_valid:
        poly_wgs = poly_wgs.buffer(0)   # fix minor self-intersections

    # project to feet
    poly_nyc = transform(to_nyc, poly_wgs)

    # Determine offset dynamically if not provided
    if offset_feet is None:
        centroid = poly_nyc.centroid
        # Calculate distance from centroid to all corners
        # "centermost corner" = closest vertex
        min_dist = min([Point(c).distance(centroid) for c in poly_nyc.exterior.coords])
        
        # "little bit more than the centermost corner"
        # adding 5 feet as the "little bit" to ensure we exclude that corner
        offset_feet = min_dist + 5

    # inset inward
    inset_nyc = poly_nyc.buffer(-offset_feet)

    # if the inset collapses (too aggressive offset), stop
    if inset_nyc.is_empty:
        return None

    # sometimes you can get a MultiPolygon; keep the largest piece
    if inset_nyc.geom_type == "MultiPolygon":
        inset_nyc = max(inset_nyc.geoms, key=lambda g: g.area)

    # back to lon/lat
    inset_wgs = transform(to_wgs, inset_nyc)

    # return exterior corners (like your original structure)
    return list(inset_wgs.exterior.coords)



from shapely.geometry import Polygon
import geopandas as gpd

# blocks is your full list of dicts: [{"block_id": ..., "corners": [...]}, ...]
blocks_sample = set(range(670, 700))

# keep only block entries in sample range and build inset polygons
inset_polys = []
inset_ids = []

# for b in blocks:
#     if b["block_id"] in blocks_sample:
#         inset_corners = inset_block_corners(b, offset_feet=None)  # your function
#         if inset_corners is None:
#             continue
#         inset_polys.append(Polygon(inset_corners))
#         inset_ids.append(b["block_id"])

inset_blocks_gdf = gpd.GeoDataFrame(
    {"block_id": inset_ids},
    geometry=inset_polys,
    crs="EPSG:4326"
)

# This block above applies the inner polygon creation to only a small sample 
# of points (bc I was doing testing) so you can ignore that part

# edges_gdf = gpd.GeoDataFrame(
#     sample_df.copy(),
#     geometry="geometry",     # this should be your edge LineString
#     crs="EPSG:4326"
# )


# spatial join: keep only edges that do NOT intersect inset polygons
# hits = gpd.sjoin(
#     edges_gdf,
#     inset_blocks_gdf[["block_id", "geometry"]],
#     how="left",
#     predicate="intersects"
# )

# rows with a match have block_id filled in; drop them
# sample_df_filtered = hits[hits["block_id"].isna()].drop(columns=["index_right", "block_id"])




