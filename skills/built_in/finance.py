"""
🌌 CQA-Godhead — 内置技能: 金融计算 (Finance Calculator)

继承自太虚框架 (Taixu Framework) 的 NPV & IRR 法宝。

Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import json
import math
from typing import List


def calculate_npv(discount_rate: float, cash_flows: list) -> str:
    """核算资本投资项目的净现值 (Net Present Value)。
    discount_rate: 年化贴现率(小数形式,如0.08代表8%)。
    cash_flows: 现金流列表,第0项为初始投资(通常为负数)。
    """
    try:
        rate = float(discount_rate)
        flows = [float(cf) for cf in cash_flows]

        npv = sum(cf / ((1 + rate) ** t) for t, cf in enumerate(flows))

        return json.dumps({
            "status": "success",
            "value": round(npv, 2),
            "discount_rate": f"{rate*100:.1f}%",
            "periods": len(flows),
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)


def calculate_irr(cash_flows: list, max_iter: int = 1000, tolerance: float = 1e-7) -> str:
    """核算资本投资项目的内部收益率 (Internal Rate of Return)。
    cash_flows: 现金流列表,第0项为初始投资(通常为负数)。
    max_iter: 最大迭代次数。
    tolerance: 收敛精度。
    """
    try:
        flows = [float(cf) for cf in cash_flows]
        low, high = -0.99, 10.0

        for _ in range(max_iter):
            mid = (low + high) / 2
            npv = sum(cf / ((1 + mid) ** t) for t, cf in enumerate(flows))

            if abs(npv) < tolerance:
                irr_pct = round(mid * 100, 4)
                return json.dumps({
                    "status": "success",
                    "value": round(mid, 6),
                    "value_percentage": f"{irr_pct}%",
                }, ensure_ascii=False)

            if npv > 0:
                low = mid
            else:
                high = mid

        return json.dumps({
            "status": "warning",
            "message": f"未在 {max_iter} 次迭代内完全收敛",
            "approximate_value": round((low + high) / 2, 6),
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)
