"""
🌌 CQA-Godhead — 多维经济学路由调度器 V2.0 (Economic Router)

核心职责：根据任务复杂度和预算，动态匹配 ROI 最高的大模型 API。
支持实时 Token 计费追踪和预算熔断。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import time
from dataclasses import dataclass, field
from typing import Dict, Optional, List
from enum import Enum

logger = logging.getLogger("CQA-Godhead.Router")


# ========================================================================
# 模型经济学画像
# ========================================================================

class ModelType(Enum):
    REASONING = "reasoning"   # 推理型 (高逻辑/高成本)
    WASHING = "washing"       # 清洗型 (低逻辑/低成本)
    BALANCED = "balanced"     # 均衡型


@dataclass
class ModelProfile:
    """大模型经济学画像"""
    name: str
    provider: str                 # 提供商: openai/anthropic/groq/together
    capability_score: float       # 逻辑能力 (0.0 - 10.0)
    input_cost_per_1k: float      # 每 1K Token 输入成本 (USD)
    output_cost_per_1k: float     # 每 1K Token 输出成本 (USD)
    model_type: ModelType = ModelType.BALANCED
    max_tokens: int = 4096        # 最大输出 Token
    is_available: bool = True     # 可用性标记


@dataclass
class DispatchResult:
    """调度结果"""
    model: ModelProfile
    task_complexity: float
    estimated_roi: float
    estimated_cost_usd: float
    dispatch_time_ms: float


@dataclass
class BudgetTracker:
    """预算追踪器"""
    total_budget_usd: float
    spent_usd: float = 0.0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    api_calls: int = 0

    @property
    def remaining_usd(self) -> float:
        return max(0, self.total_budget_usd - self.spent_usd)

    @property
    def is_exhausted(self) -> bool:
        return self.remaining_usd <= 0

    def record_usage(self, input_tokens: int, output_tokens: int, cost_usd: float):
        """记录一次 API 调用的消耗"""
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.spent_usd += cost_usd
        self.api_calls += 1

    def get_stats(self) -> dict:
        return {
            "total_budget": self.total_budget_usd,
            "spent": round(self.spent_usd, 6),
            "remaining": round(self.remaining_usd, 6),
            "usage_pct": round((self.spent_usd / self.total_budget_usd) * 100, 1) if self.total_budget_usd > 0 else 0,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "api_calls": self.api_calls,
        }


# ========================================================================
# 经济学路由器
# ========================================================================

class EconomicRouter:
    """
    多维经济学路由调度器 V2.0

    升级特性 (相比 V1.0):
    - 实时预算追踪与熔断
    - 模型可用性健康检查
    - 提供商级别的 API Key 验证
    - 复杂度评估增强 (多语言关键词)
    """

    # 高逻辑关键词 (中/英双语)
    HIGH_LOGIC_KEYWORDS_ZH = [
        "架构", "博弈", "推演", "法律", "商业计划", "量子", "合规",
        "金融", "投资", "风控", "审计", "战略", "信托", "基金", "税务",
        "离岸", "合规", "监管", "隐私", "安全", "密码学",
    ]
    HIGH_LOGIC_KEYWORDS_EN = [
        "architecture", "game theory", "legal", "compliance", "financial",
        "investment", "risk", "audit", "strategy", "trust", "fund",
        "offshore", "privacy", "security", "cryptography", "quantum",
    ]

    def __init__(self, budget_usd: float = 10.0):
        from .config import settings

        self.budget = BudgetTracker(total_budget_usd=budget_usd)

        # 全球算力池经济学画像
        self.model_registry: Dict[str, ModelProfile] = {
            "gpt-4o": ModelProfile(
                "gpt-4o", "openai", 9.5, 0.0025, 0.010,
                ModelType.REASONING, 4096
            ),
            "gpt-4o-mini": ModelProfile(
                "gpt-4o-mini", "openai", 7.5, 0.00015, 0.0006,
                ModelType.BALANCED, 4096
            ),
            "claude-3.5-sonnet": ModelProfile(
                "claude-3.5-sonnet", "anthropic", 9.8, 0.003, 0.015,
                ModelType.REASONING, 4096
            ),
            "llama-3-70b-instruct": ModelProfile(
                "llama-3-70b-instruct", "groq", 7.5, 0.00059, 0.00079,
                ModelType.WASHING, 4096
            ),
            "deepseek-chat": ModelProfile(
                "deepseek-chat", "openai", 8.5, 0.00014, 0.00028,
                ModelType.BALANCED, 4096
            ),
            "qwen-plus": ModelProfile(
                "qwen-plus", "openai", 8.0, 0.0004, 0.0012,
                ModelType.BALANCED, 4096
            ),
        }

        # 根据可用的 API Key 标记模型可用性
        available_providers = settings.get_available_providers()
        for model in self.model_registry.values():
            model.is_available = model.provider in available_providers or not settings.has_any_api_key()

        available_count = sum(1 for m in self.model_registry.values() if m.is_available)
        logger.info(f"经济学路由器初始化 | 算力池: {len(self.model_registry)} 模型 | 可用: {available_count} | 预算: ${budget_usd}")

    def _evaluate_task_complexity(self, task_description: str) -> float:
        """
        评估任务的信息熵与逻辑复杂度
        V2.0: 中英双语关键词 + 长度衰减
        """
        complexity = 5.0

        desc_lower = task_description.lower()
        for keyword in self.HIGH_LOGIC_KEYWORDS_ZH:
            if keyword in task_description:
                complexity += 1.0

        for keyword in self.HIGH_LOGIC_KEYWORDS_EN:
            if keyword in desc_lower:
                complexity += 1.0

        # 长文本加权 (超过 200 字的任务往往更复杂)
        if len(task_description) > 200:
            complexity += 0.5
        if len(task_description) > 500:
            complexity += 0.5

        return min(complexity, 10.0)

    def _calculate_roi(self, model: ModelProfile, complexity: float,
                       estimated_tokens: int = 2000) -> float:
        """
        ROI = Utility / Cost
        V2.0: 效用衰减惩罚 + 预算感知
        """
        estimated_cost = (estimated_tokens / 1000) * (
            model.input_cost_per_1k + model.output_cost_per_1k
        ) / 2

        if estimated_cost <= 0:
            return float('inf')

        # 效用衰减：模型能力远低于任务复杂度时断崖惩罚
        capability_delta = model.capability_score - complexity
        if capability_delta < -3.0:
            utility_penalty = 0.05  # 几乎不考虑
        elif capability_delta < -2.0:
            utility_penalty = 0.1
        elif capability_delta < -1.0:
            utility_penalty = 0.5
        else:
            utility_penalty = 1.0

        utility = model.capability_score * utility_penalty
        return utility / estimated_cost

    def dispatch(self, task_description: str,
                 budget_override: Optional[float] = None,
                 model_type_filter: Optional[ModelType] = None) -> Optional[DispatchResult]:
        """
        执行调度：遍历可用算力池，选出预算内 ROI 最高的模型。

        Args:
            task_description: 任务描述
            budget_override: 本次任务的预算覆写 (None 则使用剩余预算)
            model_type_filter: 仅考虑指定类型的模型

        Returns:
            DispatchResult 或 None (无可用模型)
        """
        start_time = time.time()

        effective_budget = budget_override or self.budget.remaining_usd
        if effective_budget <= 0:
            logger.error("预算熔断：剩余预算为零，拒绝调度。")
            return None

        complexity = self._evaluate_task_complexity(task_description)
        logger.info(f"任务复杂度: {complexity:.1f}/10.0 | 有效预算: ${effective_budget:.4f}")

        best_model = None
        highest_roi = -1.0
        best_cost = 0.0

        for name, profile in self.model_registry.items():
            if not profile.is_available:
                continue
            if model_type_filter and profile.model_type != model_type_filter:
                continue

            estimated_cost = (profile.input_cost_per_1k + profile.output_cost_per_1k)
            if estimated_cost > effective_budget:
                continue

            roi = self._calculate_roi(profile, complexity)

            # V2.1: 预算衰减惩罚 — 预算越紧缩，越偏好低成本模型
            budget_ratio = effective_budget / self.budget.total_budget_usd if self.budget.total_budget_usd > 0 else 1.0
            if budget_ratio < 0.2:
                roi *= (0.3 if profile.model_type == ModelType.REASONING else 1.5)
            elif budget_ratio < 0.5:
                roi *= (0.7 if profile.model_type == ModelType.REASONING else 1.2)

            if roi > highest_roi:
                highest_roi = roi
                best_model = profile
                best_cost = estimated_cost

        dispatch_time = (time.time() - start_time) * 1000

        if best_model:
            result = DispatchResult(
                model=best_model,
                task_complexity=complexity,
                estimated_roi=highest_roi,
                estimated_cost_usd=best_cost,
                dispatch_time_ms=round(dispatch_time, 2),
            )
            logger.info(
                f"调度决策 → [{best_model.name}] | ROI: {highest_roi:.1f} | "
                f"类型: {best_model.model_type.value} | 耗时: {dispatch_time:.1f}ms"
            )
            return result
        else:
            logger.error("调度失败：当前预算/约束下无满足条件的模型。")
            return None

    def register_model(self, name: str, provider: str, capability: float,
                       input_cost: float, output_cost: float,
                       model_type: ModelType = ModelType.BALANCED) -> ModelProfile:
        """动态注册新模型到算力池"""
        profile = ModelProfile(
            name=name, provider=provider, capability_score=capability,
            input_cost_per_1k=input_cost, output_cost_per_1k=output_cost,
            model_type=model_type, is_available=True,
        )
        self.model_registry[name] = profile
        logger.info(f"🆕 注册新模型 → [{name}] 能力={capability} 类型={model_type.value}")
        return profile

    def remove_model(self, name: str) -> bool:
        """从算力池移除模型"""
        if name in self.model_registry:
            del self.model_registry[name]
            logger.info(f"🗑️ 移除模型 → [{name}]")
            return True
        return False

    def set_model_availability(self, name: str, available: bool):
        """设置模型可用性 (用于运行时健康检查)"""
        if name in self.model_registry:
            self.model_registry[name].is_available = available
            status = "可用" if available else "不可用"
            logger.info(f"模型状态更新 → [{name}] → {status}")

    def get_registry_stats(self) -> dict:
        """获取算力池统计"""
        return {
            "total_models": len(self.model_registry),
            "available_models": sum(1 for m in self.model_registry.values() if m.is_available),
            "budget": self.budget.get_stats(),
            "models": {
                name: {
                    "provider": p.provider,
                    "capability": p.capability_score,
                    "type": p.model_type.value,
                    "available": p.is_available,
                    "cost_per_1k": round(p.input_cost_per_1k + p.output_cost_per_1k, 6),
                }
                for name, p in self.model_registry.items()
            }
        }


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    router = EconomicRouter(budget_usd=1.0)

    # 场景 1: 高复杂度
    task_1 = "设计一份针对阿联酋Golden Visa的离岸信托资金流转架构推演"
    result_1 = router.dispatch(task_1)
    if result_1:
        print(f"  → 模型: {result_1.model.name}, ROI: {result_1.estimated_roi:.1f}")

    print("-" * 40)

    # 场景 2: 低复杂度
    task_2 = "将以下100篇PDF文本提取出核心关键词"
    result_2 = router.dispatch(task_2)
    if result_2:
        print(f"  → 模型: {result_2.model.name}, ROI: {result_2.estimated_roi:.1f}")
