# main.py

import argparse
import sys

# Change the import to use the refactored core logic
from generator import generate 


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate interactive Career Map")
    parser.add_argument("--open", action="store_true", help="Open in browser after generation")
    args = parser.parse_args()
    
    try:
        # If any file loading/processing fails in generator.py, it should raise an exception
        generate(open_after=args.open)
    except Exception as e:
        print(f"❌ Critical Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()