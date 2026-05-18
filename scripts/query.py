import sys

from funin_rag.cli import main


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python scripts/query.py 'question'")
    main(["ask", *sys.argv[1:]])
