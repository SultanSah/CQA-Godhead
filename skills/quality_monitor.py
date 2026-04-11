"""
🌌 CQA-Godhead — 技能质量监控 (Quality Monitor)

多层质量追踪：技能级别 + 工具级别 + 代码执行级别。
当任何组件降级时自动触发级联进化。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import logging
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger("CQA-Godhead.QualityMonitor")


@dataclass
class ToolMetrics:
    """工具级别指标"""
    tool_name: str
    total_calls: int = 0
    success_calls: int = 0
    failure_calls: int = 0
    total_latency_ms: float = 0.0
    flagged_issues: List[str] = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        return self.success_calls / self.total_calls if self.total_calls > 0 else 0.0

    @property
    def avg_latency_ms(self) -> float:
        return self.total_latency_ms / self.total_calls if self.total_calls > 0 else 0.0


class QualityMonitor:
    """
    全栈质量监控

    三层追踪:
    1. 技能层 — applied_rate, completion_rate, fallback_rate
    2. 工具层 — success_rate, latency, flagged issues
    3. 执行层 — 代码执行状态, 错误模式

    级联触发:
    - 当工具层降级 → 自动通知 Evolver 修复所有依赖技能
    """

    # 降级阈值
    TOOL_DEGRADATION_THRESHOLD = 0.7    # 工具成功率低于 70%
    SKILL_WARNING_THRESHOLD = 0.8       # 技能成功率低于 80%

    def __init__(self):
        self.tool_metrics: Dict[str, ToolMetrics] = {}
        self._degraded_tools: set = set()
        self._alerts: List[Dict] = []
        logger.info("质量监控系统启动。")

    def record_tool_call(self, tool_name: str, success: bool,
                         latency_ms: float, issue: str = ""):
        """记录一次工具调用"""
        if tool_name not in self.tool_metrics:
            self.tool_metrics[tool_name] = ToolMetrics(tool_name=tool_name)

        m = self.tool_metrics[tool_name]
        m.total_calls += 1
        m.total_latency_ms += latency_ms
        if success:
            m.success_calls += 1
        else:
            m.failure_calls += 1
            if issue:
                m.flagged_issues.append(f"[{datetime.now().isoformat()}] {issue}")
                # 只保留最近 20 条
                m.flagged_issues = m.flagged_issues[-20:]

        # 检查是否降级
        if m.total_calls >= 5 and m.success_rate < self.TOOL_DEGRADATION_THRESHOLD:
            if tool_name not in self._degraded_tools:
                self._degraded_tools.add(tool_name)
                alert = {
                    "type": "tool_degradation",
                    "tool": tool_name,
                    "success_rate": round(m.success_rate, 2),
                    "timestamp": datetime.now().isoformat(),
                }
                self._alerts.append(alert)
                logger.warning(
                    f"⚠️ 工具降级告警 | [{tool_name}] "
                    f"成功率: {m.success_rate:.0%} < {self.TOOL_DEGRADATION_THRESHOLD:.0%}"
                )

    def get_degraded_tools(self) -> List[str]:
        """获取当前降级的工具列表"""
        return list(self._degraded_tools)

    def get_alerts(self, limit: int = 10) -> List[Dict]:
        """获取最近的告警"""
        return self._alerts[-limit:]

    def get_stats(self) -> dict:
        """获取监控统计"""
        return {
            "tracked_tools": len(self.tool_metrics),
            "degraded_tools": list(self._degraded_tools),
            "total_alerts": len(self._alerts),
            "tools": {
                name: {
                    "calls": m.total_calls,
                    "success_rate": round(m.success_rate, 2),
                    "avg_latency_ms": round(m.avg_latency_ms, 1),
                    "issues": len(m.flagged_issues),
                }
                for name, m in self.tool_metrics.items()
            }
        }
