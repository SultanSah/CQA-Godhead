#!/usr/bin/env python3
"""
CQA-Godhead V4.0 shortcut launcher.

Project: CQA-Godhead
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

if __name__ == "__main__":
    from main import main

    main()
