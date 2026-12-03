#!/usr/bin/env python3
"""Read-only dependency check; never installs packages or calls image services."""
import argparse
import json
import sys
from runtime import diagnose

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffmpeg')
    args = parser.parse_args()
    report = diagnose(args.ffmpeg)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report['ok'] else 1)
