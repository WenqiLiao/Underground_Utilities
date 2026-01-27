from game import TicTacToe
import sys

def main():
    #fallback
    args = sys.argv[1:]
    if len(args) == 0:
        rev = False
    else:
        rev = bool(args[0])
    TicTacToe(rev)

if __name__ == "__main__":
    main()


