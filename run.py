#!/usr/bin/env python3
"""
CQA-Godhead V2.0 — 快捷启动脚本

Repository: https://github.com/SultanSah/CQA-Godhead
"""

import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

if __name__ == "__main__":
    from main import main
    main()
