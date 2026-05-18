import sys

from funin_rag.cli import main


if __name__ == "__main__":
    main(["run-pipeline", *sys.argv[1:]])
