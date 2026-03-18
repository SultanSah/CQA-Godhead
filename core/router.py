# core/router.py

import logging
from dataclasses import dataclass
from typing import Dict, Optional

# 初始化最高级别的日志记录，用于追踪经济学套利过程
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [CQA-Godhead] - %(levelname)s - %(message)s')

@dataclass
class ModelProfile:
    """
    大模型经济学画像 (Model Economic Profile)
    定义不同模型的逻辑能力与边际成本
    """
    name: str
    capability_score: float  # 逻辑能力得分 (0.0 - 10.0)，代表 Utility
    input_cost_per_1k: float # 每1000 Tokens的输入成本 (USD)
    output_cost_per_1k: float # 每1000 Tokens的输出成本 (USD)
    model_type: str          # 'reasoning' (推理型) 或 'washing' (清洗型)

class EconomicRouter:
    """
    多维经济学路由调度器 (Multi-Dimensional Economic Router)
    核心职责：根据任务复杂度和预算，动态匹配ROI最高的大模型API。
    """
    
    def __init__(self):
        # 预设全球顶尖算力池的经济学参数 (Alpha版模拟数据，可随时更新)
        self.model_registry: Dict[str, ModelProfile] = {
            "gpt-4o": ModelProfile("gpt-4o", 9.5, 0.005, 0.015, "reasoning"),
            "claude-3.5-sonnet": ModelProfile("claude-3.5-sonnet", 9.8, 0.003, 0.015, "reasoning"),
            "llama-3-70b-instruct": ModelProfile("llama-3-70b-instruct", 7.5, 0.0005, 0.0005, "washing"),
            "gemma-2-9b": ModelProfile("gemma-2-9b", 6.0, 0.0001, 0.0001, "washing")
        }
        logging.info("Economic Router 初始化完成。已加载全球算力池定价模型。")

    def _evaluate_task_complexity(self, task_description: str) -> float:
        """
        [内部模块] 评估任务的信息熵与逻辑复杂度
        Alpha版：通过关键词进行简单的启发式评估。未来版本将接入独立的轻量级判别模型。
        """
        high_logic_keywords = ["架构", "博弈", "推演", "法律", "商业计划", "量子", "合规"]
        complexity = 5.0  # 基础复杂度
        
        for keyword in high_logic_keywords:
            if keyword in task_description:
                complexity += 1.5
                
        # 复杂度上限为 10.0
        return min(complexity, 10.0)

    def _calculate_roi(self, model: ModelProfile, task_complexity: float, estimated_tokens: int = 2000) -> float:
        """
        [核心算法] 计算单位成本效用 (Return on Intelligence / Utility per Cost)
        公式: ROI = (模型能力与任务复杂度的匹配度) / (预估总成本)
        """
        # 1. 预估成本 (假设输入输出比例为 1:1)
        estimated_cost = (estimated_tokens / 1000) * (model.input_cost_per_1k + model.output_cost_per_1k) / 2
        if estimated_cost == 0:
            return float('inf') # 规避零成本除数（如本地完全开源模型）

        # 2. 效用衰减惩罚：如果模型能力远低于任务复杂度，效用断崖式下跌
        capability_delta = model.capability_score - task_complexity
        if capability_delta < -2.0:
            utility_penalty = 0.1 # 强行拦截低智模型处理复杂任务
        else:
            utility_penalty = 1.0

        # 3. 计算最终效用
        utility = model.capability_score * utility_penalty
        
        # 4. 返回 ROI (经济学效率)
        roi = utility / estimated_cost
        return roi

    def dispatch(self, task_description: str, budget_limit: float) -> Optional[ModelProfile]:
        """
        执行调度：遍历算力池，选出在预算内ROI最高的模型。
        """
        logging.info(f"接收到新任务：'{task_description}' | 预算约束：${budget_limit}")
        
        complexity = self._evaluate_task_complexity(task_description)
        logging.info(f"任务逻辑复杂度评估结果：{complexity}/10.0")

        best_model = None
        highest_roi = -1.0

        for name, profile in self.model_registry.items():
            # 基础预算拦截 (Alpha版简单假设单次调用消耗2000 tokens)
            estimated_cost = (profile.input_cost_per_1k + profile.output_cost_per_1k)
            if estimated_cost > budget_limit:
                continue
                
            roi = self._calculate_roi(profile, complexity)
            logging.debug(f"模型 {name} - 预估ROI: {roi:.2f}")

            if roi > highest_roi:
                highest_roi = roi
                best_model = profile

        if best_model:
            logging.info(f"最优调度决策：已锁定模型 [{best_model.name}]，预计ROI: {highest_roi:.2f}，模型类型: {best_model.model_type}")
            return best_model
        else:
            logging.error("调度失败：当前预算无法覆盖任何满足任务复杂度的模型。")
            return None

# ==========================================
# 本地测试桩 (Stub for local testing)
# ==========================================
if __name__ == "__main__":
    router = EconomicRouter()
    
    # 模拟场景1：高度复杂的跨国架构设计，预算充足
    task_1 = "设计一份针对阿联酋Golden Visa的离岸信托资金流转架构推演"
    router.dispatch(task_description=task_1, budget_limit=0.1)
    
    print("-" * 40)
    
    # 模拟场景2：低逻辑要求的大批量数据清洗，预算极低
    task_2 = "将以下100篇绿色建筑标准的PDF文本提取出核心关键词"
    router.dispatch(task_description=task_2, budget_limit=0.001)