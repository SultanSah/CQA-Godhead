"""
🌌 CQA-Godhead — 内置技能: 安全代码沙盒 (Code Sandbox)

继承太虚框架炼丹炉理念：在受限环境中安全执行代码。
当前版本使用 Python exec() 受限命名空间执行。

Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import json
import io
import sys
import time
import logging

logger = logging.getLogger("CQA-Godhead.Sandbox")

# 安全白名单：允许执行代码访问的内置名称
SAFE_BUILTINS = {
    "abs": abs, "all": all, "any": any, "bool": bool,
    "dict": dict, "enumerate": enumerate, "filter": filter,
    "float": float, "format": format, "frozenset": frozenset,
    "getattr": getattr, "hasattr": hasattr, "hash": hash,
    "int": int, "isinstance": isinstance, "issubclass": issubclass,
    "iter": iter, "len": len, "list": list, "map": map,
    "max": max, "min": min, "next": next, "print": print,
    "range": range, "repr": repr, "reversed": reversed,
    "round": round, "set": set, "slice": slice, "sorted": sorted,
    "str": str, "sum": sum, "tuple": tuple, "type": type,
    "zip": zip, "True": True, "False": False, "None": None,
}


def execute_code(code: str, timeout_seconds: int = 10) -> str:
    """在受限沙盒中执行 Python 代码。
    code: 要执行的 Python 代码字符串。
    timeout_seconds: 超时秒数(默认10秒)。
    """
    try:
        # 危险检查
        dangerous = ["import os", "import subprocess", "import sys",
                      "eval(", "exec(", "__import__", "open(",
                      "os.system", "subprocess."]
        for pattern in dangerous:
            if pattern in code:
                return json.dumps({
                    "status": "blocked",
                    "message": f"安全拦截: 代码包含危险操作 [{pattern}]",
                }, ensure_ascii=False)

        # 捕获 stdout
        old_stdout = sys.stdout
        sys.stdout = captured = io.StringIO()

        # 受限命名空间
        namespace = {"__builtins__": SAFE_BUILTINS}

        start = time.time()
        exec(code, namespace)
        elapsed = time.time() - start

        sys.stdout = old_stdout
        output = captured.getvalue()

        return json.dumps({
            "status": "success",
            "output": output.strip(),
            "elapsed_seconds": round(elapsed, 3),
        }, ensure_ascii=False)

    except Exception as e:
        sys.stdout = sys.__stdout__
        return json.dumps({
            "status": "error",
            "error_type": type(e).__name__,
            "message": str(e),
        }, ensure_ascii=False)
