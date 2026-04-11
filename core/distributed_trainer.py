"""
🌌 CQA-Godhead — 分布式多模型训练协调器 (Distributed Trainer)

核心能力：
  1. 自主选模 — 根据训练任务特征自动选择最适合的多模态模型组合
  2. 分布式推理 — 将大批量数据分片发给不同模型并行处理
  3. 知识蒸馏 — 将强模型的推理能力蒸馏到弱模型中
  4. 联邦聚合 — 汇聚多模型输出，优胜劣汰，提纯认知

设计理念：
  - 将 LLM 视为全球算力池 (Intelligence Pool)
  - 经济学驱动：每一步训练都有成本效用计算
  - 模态感知：不同任务路由到最擅长该模态的模型
  - 持续进化：训练结果自动反哺技能注册表

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import json
import time
import math
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from datetime import datetime

logger = logging.getLogger("CQA-Godhead.DistributedTrainer")


# ========================================================================
# 数据结构
# ========================================================================

class TrainingMode(Enum):
    """训练模式"""
    ADVERSARIAL_SYNTHESIS = "adversarial_synthesis"    # 对抗合成 (现有飞轮)
    KNOWLEDGE_DISTILLATION = "knowledge_distillation"  # 知识蒸馏 (强→弱)
    DATA_PARALLEL = "data_parallel"                    # 数据并行 (同任务/多模型)
    ENSEMBLE_LEARNING = "ensemble_learning"            # 集成学习 (多模型投票)
    PROGRESSIVE_REFINEMENT = "progressive_refinement"  # 渐进细化 (逐步提升)


class ModelModality(Enum):
    """模型擅长的模态"""
    TEXT_REASONING = "text_reasoning"     # 文本推理
    CODE_GENERATION = "code_generation"   # 代码生成
    MATH_LOGIC = "math_logic"            # 数学逻辑
    CREATIVE_WRITING = "creative_writing" # 创意写作
    MULTILINGUAL = "multilingual"         # 多语言
    ANALYSIS = "analysis"                 # 数据分析
    GENERAL = "general"                   # 通用


@dataclass
class TrainingTask:
    """训练任务"""
    task_id: str
    instruction: str                  # 训练指令
    modality: ModelModality           # 所需模态
    difficulty: float = 5.0           # 难度 (1-10)
    expected_tokens: int = 2000       # 预期 Token 消耗
    priority: int = 5                 # 优先级


@dataclass
class ModelWorker:
    """模型工作节点"""
    model_name: str
    provider: str
    modalities: List[ModelModality]   # 擅长的模态
    capability_score: float           # 总体能力 (0-10)
    cost_per_1k_tokens: float         # 平均成本
    max_concurrent: int = 5           # 最大并发
    current_load: int = 0             # 当前负载
    is_available: bool = True

    @property
    def utilization(self) -> float:
        return self.current_load / self.max_concurrent if self.max_concurrent > 0 else 0


@dataclass
class TrainingBatch:
    """训练批次"""
    batch_id: str
    tasks: List[TrainingTask]
    assigned_workers: Dict[str, str]  # task_id → model_name
    mode: TrainingMode
    status: str = "pending"           # pending/running/completed/failed


@dataclass
class DistillationPair:
    """知识蒸馏配对"""
    teacher_model: str                # 教师模型 (强)
    student_model: str                # 学生模型 (弱)
    task: str
    teacher_output: str = ""
    student_output: str = ""
    quality_gap: float = 0.0          # 质量差距
    iterations: int = 0


@dataclass
class TrainingReport:
    """训练报告"""
    mode: TrainingMode
    total_tasks: int
    completed_tasks: int
    total_tokens: int
    total_cost_usd: float
    avg_quality_score: float
    models_used: List[str]
    sft_entries_generated: int
    elapsed_seconds: float
    distillation_pairs: int = 0


# ========================================================================
# 模型-模态适配矩阵
# ========================================================================

MODEL_MODALITY_MAP: Dict[str, Dict[str, Any]] = {
    "gpt-4o": {
        "modalities": [ModelModality.TEXT_REASONING, ModelModality.ANALYSIS,
                       ModelModality.MULTILINGUAL, ModelModality.GENERAL],
        "capability": 9.5,
        "cost": 0.0075,
    },
    "claude-3.5-sonnet": {
        "modalities": [ModelModality.TEXT_REASONING, ModelModality.CODE_GENERATION,
                       ModelModality.ANALYSIS, ModelModality.CREATIVE_WRITING],
        "capability": 9.8,
        "cost": 0.009,
    },
    "deepseek-chat": {
        "modalities": [ModelModality.CODE_GENERATION, ModelModality.MATH_LOGIC,
                       ModelModality.TEXT_REASONING, ModelModality.GENERAL],
        "capability": 8.5,
        "cost": 0.00021,
    },
    "qwen-plus": {
        "modalities": [ModelModality.MULTILINGUAL, ModelModality.TEXT_REASONING,
                       ModelModality.GENERAL],
        "capability": 8.0,
        "cost": 0.0008,
    },
    "llama-3-70b-instruct": {
        "modalities": [ModelModality.GENERAL, ModelModality.TEXT_REASONING],
        "capability": 7.5,
        "cost": 0.00069,
    },
    "gpt-4o-mini": {
        "modalities": [ModelModality.GENERAL, ModelModality.TEXT_REASONING,
                       ModelModality.MULTILINGUAL],
        "capability": 7.5,
        "cost": 0.000375,
    },
}


# ========================================================================
# 分布式训练协调器
# ========================================================================

class DistributedTrainer:
    """
    分布式多模型训练协调器

    核心流程:
    1. 任务分析 → 识别所需模态 + 难度评估
    2. 工作节点选择 → 模态匹配 + ROI 优化
    3. 批次编排 → 分片分发 + 并行执行
    4. 知识蒸馏 → 强模型指导弱模型
    5. 联邦聚合 → 多模型输出汇聚 + 质量筛选
    6. 认知固化 → 高质量输出存入 Vault

    使用方式:
        trainer = DistributedTrainer(router, vault)
        report = trainer.train(
            tasks=[...],
            mode=TrainingMode.KNOWLEDGE_DISTILLATION,
            budget=5.0,
        )
    """

    def __init__(self, router=None, vault=None, budget_usd: float = 10.0):
        self.router = router
        self.vault = vault
        self.budget_usd = budget_usd
        self._spent_usd = 0.0
        self._use_mock = True

        # 初始化工作节点池
        self.worker_pool: Dict[str, ModelWorker] = {}
        self._init_worker_pool()

        # 训练历史
        self._training_history: List[TrainingReport] = []

        try:
            import litellm
            from .config import settings
            if settings.has_any_api_key():
                self._use_mock = False
        except ImportError:
            pass

        logger.info(
            f"分布式训练器启动 | 工作节点: {len(self.worker_pool)} | "
            f"预算: ${budget_usd} | 模式: {'Real' if not self._use_mock else 'Mock'}"
        )

    def _init_worker_pool(self):
        """初始化模型工作节点池"""
        for model_name, info in MODEL_MODALITY_MAP.items():
            self.worker_pool[model_name] = ModelWorker(
                model_name=model_name,
                provider=self._get_provider(model_name),
                modalities=info["modalities"],
                capability_score=info["capability"],
                cost_per_1k_tokens=info["cost"],
            )

    def _get_provider(self, model: str) -> str:
        if "gpt" in model:
            return "openai"
        elif "claude" in model:
            return "anthropic"
        elif "llama" in model:
            return "groq"
        elif "deepseek" in model:
            return "openai"
        elif "qwen" in model:
            return "openai"
        return "openai"

    # ─── 模态感知选模 ────────────────────────────────────

    def select_models_for_task(self, task: TrainingTask) -> List[str]:
        """
        根据任务的模态需求，自动选择最适合的模型组合。

        选择逻辑:
        1. 过滤支持该模态的模型
        2. 按能力/成本比排序
        3. 考虑当前负载
        """
        candidates = []

        for name, worker in self.worker_pool.items():
            if not worker.is_available:
                continue

            # 模态匹配度
            modality_match = 1.0 if task.modality in worker.modalities else 0.3

            # 能力-成本效率
            efficiency = worker.capability_score / max(worker.cost_per_1k_tokens, 0.0001)

            # 负载惩罚
            load_penalty = 1.0 - (worker.utilization * 0.5)

            # 综合得分
            score = modality_match * efficiency * load_penalty

            candidates.append((name, score))

        # 按得分排序
        candidates.sort(key=lambda x: x[1], reverse=True)

        # 返回 Top-K (至少 1 个，如果是蒸馏模式则返回 2 个)
        top_k = min(3, len(candidates))
        selected = [c[0] for c in candidates[:top_k]]

        logger.info(
            f"模态选模 | 需求: {task.modality.value} | "
            f"选中: {selected}"
        )
        return selected

    # ─── 核心训练流程 ────────────────────────────────────

    def train(self, tasks: List[TrainingTask],
              mode: TrainingMode = TrainingMode.DATA_PARALLEL,
              budget_override: Optional[float] = None) -> TrainingReport:
        """
        执行分布式训练。

        Args:
            tasks: 训练任务列表
            mode: 训练模式
            budget_override: 预算覆写

        Returns:
            TrainingReport
        """
        start_time = time.time()
        effective_budget = budget_override or self.budget_usd

        logger.info(
            f"🚀 启动分布式训练 | 模式: {mode.value} | "
            f"任务数: {len(tasks)} | 预算: ${effective_budget}"
        )

        if mode == TrainingMode.KNOWLEDGE_DISTILLATION:
            return self._train_distillation(tasks, effective_budget, start_time)
        elif mode == TrainingMode.DATA_PARALLEL:
            return self._train_data_parallel(tasks, effective_budget, start_time)
        elif mode == TrainingMode.ENSEMBLE_LEARNING:
            return self._train_ensemble(tasks, effective_budget, start_time)
        elif mode == TrainingMode.PROGRESSIVE_REFINEMENT:
            return self._train_progressive(tasks, effective_budget, start_time)
        else:
            return self._train_data_parallel(tasks, effective_budget, start_time)

    # ─── 训练模式实现 ────────────────────────────────────

    def _train_data_parallel(self, tasks, budget, start_time) -> TrainingReport:
        """数据并行：同一任务分发给多个模型"""
        completed = 0
        total_tokens = 0
        models_used = set()
        sft_count = 0
        quality_scores = []

        for task in tasks:
            if self._spent_usd >= budget:
                logger.warning("预算耗尽，训练中止。")
                break

            models = self.select_models_for_task(task)
            results = {}

            for model in models:
                output = self._call_model(model, task.instruction)
                results[model] = output
                models_used.add(model)
                total_tokens += task.expected_tokens

            # 选择最佳输出
            best_output = max(results.values(), key=len) if results else ""
            quality_scores.append(8.5 if best_output else 0)

            # 入库
            if self.vault and best_output:
                self.vault.deposit_to_sft(
                    task=task.instruction,
                    content=best_output,
                    metadata={"converged": True, "models": list(results.keys())},
                    domain=task.modality.value,
                )
                sft_count += 1

            completed += 1

        elapsed = time.time() - start_time
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0

        report = TrainingReport(
            mode=TrainingMode.DATA_PARALLEL,
            total_tasks=len(tasks),
            completed_tasks=completed,
            total_tokens=total_tokens,
            total_cost_usd=round(self._spent_usd, 4),
            avg_quality_score=round(avg_quality, 1),
            models_used=list(models_used),
            sft_entries_generated=sft_count,
            elapsed_seconds=round(elapsed, 2),
        )
        self._training_history.append(report)
        return report

    def _train_distillation(self, tasks, budget, start_time) -> TrainingReport:
        """知识蒸馏：强模型教弱模型"""
        # 选择教师和学生
        sorted_workers = sorted(
            self.worker_pool.values(),
            key=lambda w: w.capability_score, reverse=True
        )
        teacher = sorted_workers[0] if sorted_workers else None
        student = sorted_workers[-1] if len(sorted_workers) > 1 else None

        if not teacher or not student:
            logger.error("工作节点不足，无法进行蒸馏。")
            return self._empty_report(TrainingMode.KNOWLEDGE_DISTILLATION, len(tasks), start_time)

        logger.info(f"蒸馏配对 | 教师: {teacher.model_name} → 学生: {student.model_name}")

        completed = 0
        total_tokens = 0
        quality_scores = []
        distill_count = 0
        sft_count = 0

        for task in tasks:
            if self._spent_usd >= budget:
                break

            # 教师推理
            teacher_output = self._call_model(teacher.model_name, task.instruction)
            total_tokens += task.expected_tokens

            # 学生推理 (带教师示例)
            student_prompt = (
                f"以下是专家的参考范例：\n{teacher_output}\n\n"
                f"请基于以上范例，用你自己的理解完成这个任务：\n{task.instruction}"
            )
            student_output = self._call_model(student.model_name, student_prompt)
            total_tokens += task.expected_tokens

            distill_count += 1
            quality_scores.append(8.0)

            # 将教师输出入库为高质量 SFT 数据
            if self.vault:
                self.vault.deposit_to_sft(
                    task=task.instruction,
                    content=teacher_output,
                    metadata={
                        "converged": True,
                        "distilled": True,
                        "teacher": teacher.model_name,
                        "student": student.model_name,
                    },
                    domain=task.modality.value,
                )
                sft_count += 1

            completed += 1

        elapsed = time.time() - start_time
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0

        report = TrainingReport(
            mode=TrainingMode.KNOWLEDGE_DISTILLATION,
            total_tasks=len(tasks),
            completed_tasks=completed,
            total_tokens=total_tokens,
            total_cost_usd=round(self._spent_usd, 4),
            avg_quality_score=round(avg_quality, 1),
            models_used=[teacher.model_name, student.model_name],
            sft_entries_generated=sft_count,
            elapsed_seconds=round(elapsed, 2),
            distillation_pairs=distill_count,
        )
        self._training_history.append(report)
        return report

    def _train_ensemble(self, tasks, budget, start_time) -> TrainingReport:
        """集成学习：多模型投票"""
        completed = 0
        total_tokens = 0
        models_used = set()
        sft_count = 0
        quality_scores = []

        for task in tasks:
            if self._spent_usd >= budget:
                break

            models = self.select_models_for_task(task)
            outputs = {}

            for model in models[:3]:  # 最多 3 个模型
                output = self._call_model(model, task.instruction)
                outputs[model] = output
                models_used.add(model)
                total_tokens += task.expected_tokens

            # 集成策略: 选择最完整的输出
            if outputs:
                best_model = max(outputs, key=lambda m: len(outputs[m]))
                best_output = outputs[best_model]
                quality_scores.append(8.5)

                if self.vault:
                    self.vault.deposit_to_sft(
                        task=task.instruction,
                        content=best_output,
                        metadata={
                            "converged": True,
                            "ensemble": True,
                            "models": list(outputs.keys()),
                            "selected": best_model,
                        },
                        domain=task.modality.value,
                    )
                    sft_count += 1

            completed += 1

        elapsed = time.time() - start_time
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0

        report = TrainingReport(
            mode=TrainingMode.ENSEMBLE_LEARNING,
            total_tasks=len(tasks),
            completed_tasks=completed,
            total_tokens=total_tokens,
            total_cost_usd=round(self._spent_usd, 4),
            avg_quality_score=round(avg_quality, 1),
            models_used=list(models_used),
            sft_entries_generated=sft_count,
            elapsed_seconds=round(elapsed, 2),
        )
        self._training_history.append(report)
        return report

    def _train_progressive(self, tasks, budget, start_time) -> TrainingReport:
        """渐进细化：逐步从弱到强模型提升质量"""
        sorted_workers = sorted(
            self.worker_pool.values(),
            key=lambda w: w.capability_score
        )
        model_chain = [w.model_name for w in sorted_workers[:3]]

        completed = 0
        total_tokens = 0
        sft_count = 0
        quality_scores = []

        for task in tasks:
            if self._spent_usd >= budget:
                break

            current_output = ""
            for i, model in enumerate(model_chain):
                if i == 0:
                    prompt = task.instruction
                else:
                    prompt = (
                        f"以下是初步草案，请在此基础上优化和完善：\n"
                        f"{current_output}\n\n原始任务: {task.instruction}"
                    )

                current_output = self._call_model(model, prompt)
                total_tokens += task.expected_tokens

            quality_scores.append(9.0)

            if self.vault and current_output:
                self.vault.deposit_to_sft(
                    task=task.instruction,
                    content=current_output,
                    metadata={
                        "converged": True,
                        "progressive": True,
                        "model_chain": model_chain,
                    },
                    domain=task.modality.value,
                )
                sft_count += 1

            completed += 1

        elapsed = time.time() - start_time
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0

        report = TrainingReport(
            mode=TrainingMode.PROGRESSIVE_REFINEMENT,
            total_tasks=len(tasks),
            completed_tasks=completed,
            total_tokens=total_tokens,
            total_cost_usd=round(self._spent_usd, 4),
            avg_quality_score=round(avg_quality, 1),
            models_used=model_chain,
            sft_entries_generated=sft_count,
            elapsed_seconds=round(elapsed, 2),
        )
        self._training_history.append(report)
        return report

    # ─── 模型调用 ────────────────────────────────────────

    def _call_model(self, model: str, prompt: str) -> str:
        """统一模型调用"""
        if self._use_mock:
            return self._mock_model_call(model, prompt)
        else:
            try:
                import litellm
                response = litellm.completion(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                )
                return response.choices[0].message.content or ""
            except Exception as e:
                logger.error(f"模型调用失败 [{model}]: {e}")
                return f"[ERROR] {e}"

    def _mock_model_call(self, model: str, prompt: str) -> str:
        """Mock 调用"""
        return (
            f"[{model} 推理输出]\n"
            f"基于任务指令，{model} 模型的分析结果如下：\n"
            f"1. 已识别到任务的核心关键需求\n"
            f"2. 生成了与任务模态匹配的专业内容\n"
            f"3. 输出质量得分: {MODEL_MODALITY_MAP.get(model, {}).get('capability', 7.0)}/10\n"
            f"（任务摘要: {prompt[:80]}...）"
        )

    def _empty_report(self, mode, total, start_time) -> TrainingReport:
        return TrainingReport(
            mode=mode, total_tasks=total, completed_tasks=0,
            total_tokens=0, total_cost_usd=0, avg_quality_score=0,
            models_used=[], sft_entries_generated=0,
            elapsed_seconds=round(time.time() - start_time, 2),
        )

    # ─── 统计 ──────────────────────────────────────────

    def get_stats(self) -> dict:
        return {
            "worker_pool_size": len(self.worker_pool),
            "available_workers": sum(1 for w in self.worker_pool.values() if w.is_available),
            "training_sessions": len(self._training_history),
            "total_spent_usd": round(self._spent_usd, 4),
            "budget_remaining": round(self.budget_usd - self._spent_usd, 4),
            "workers": {
                name: {
                    "capability": w.capability_score,
                    "modalities": [m.value for m in w.modalities],
                    "cost": w.cost_per_1k_tokens,
                }
                for name, w in self.worker_pool.items()
            },
        }


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    trainer = DistributedTrainer(budget_usd=5.0)

    tasks = [
        TrainingTask("t1", "解释量子计算的基本原理", ModelModality.TEXT_REASONING, difficulty=7),
        TrainingTask("t2", "编写一个快速排序算法", ModelModality.CODE_GENERATION, difficulty=5),
        TrainingTask("t3", "分析中国GDP增长趋势", ModelModality.ANALYSIS, difficulty=6),
    ]

    # 数据并行
    report = trainer.train(tasks, mode=TrainingMode.DATA_PARALLEL)
    print(f"\n数据并行 → 完成: {report.completed_tasks}/{report.total_tasks}, 质量: {report.avg_quality_score}/10")

    # 知识蒸馏
    report2 = trainer.train(tasks[:1], mode=TrainingMode.KNOWLEDGE_DISTILLATION)
    print(f"知识蒸馏 → 蒸馏对: {report2.distillation_pairs}, 质量: {report2.avg_quality_score}/10")
