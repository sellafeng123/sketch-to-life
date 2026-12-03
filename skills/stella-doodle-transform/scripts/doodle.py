#!/usr/bin/env python3
"""Single portable entry point for host agents: doctor, prepare, render, check."""
import argparse
from pathlib import Path
import subprocess
import sys

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['doctor', 'prepare', 'render', 'check'])
    if len(sys.argv) == 1 or sys.argv[1] in ('--help', '-h'):
        parser.print_help()
        return 0
    args = parser.parse_args(sys.argv[1:2])
    rest = sys.argv[2:]
    script = {'doctor': 'doctor.py', 'prepare': 'prepare_scene.py', 'render': 'render.py', 'check': 'check_scene.py'}[args.command]
    return subprocess.call([sys.executable, str(Path(__file__).resolve().parent/script), *rest])

if __name__ == '__main__':
    raise SystemExit(main())
