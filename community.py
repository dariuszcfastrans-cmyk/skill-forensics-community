#!/usr/bin/env -S python3 -B
"""Start the bilingual catalog."""
from app import main

if __name__ == '__main__':
    raise SystemExit(main(community_only=True))
