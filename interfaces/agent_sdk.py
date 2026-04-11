"""
🌌 CQA-Godhead — Agent 接入 SDK (Godhead SDK)

让任何智能体通过 SDK 接入"神格协议" — 一行代码获得自进化能力。
V2.1: 添加多智能体协作 + 分布式训练接口。

兼容 OpenClaw / hermes-agent / nanobot / Claude Code。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger("CQA-Godhead.SDK")


class GodheadSDK:
    """
    神格协议 SDK — 通用智能体接入层

    Usage:
        from interfaces.agent_sdk import GodheadSDK

        godhead = GodheadSDK()
        result = godhead.synthesize("设计离岸信托架构", budget=5.0)
        godhead.evolve_skill("finance_calc")

        # 多 AI 协作
        collab = godhead.collaborate("设计基金架构", roles=["architect", "critic", "analyst"])

        # 分布式训练
        report = godhead.train_distributed(["任务1", "任务2"], mode="distillation")
    """

    def __init__(self, budget_usd: float = 10.0):
        from core.config import settings
        from core.router import EconomicRouter
        from core.synthesizer import AdversarialSynthesizer
        from core.evolver import SkillEvolver
        from core.multi_agent import MultiAgentOrchestrator
        from core.distributed_trainer import DistributedTrainer
        from memory.vault import CognitiveVault
        from skills.registry import SkillRegistry
        from skills.built_in import load_built_in_skills

        self.settings = settings
        self.router = EconomicRouter(budget_usd=budget_usd)
        self.synthesizer = AdversarialSynthesizer(
            max_iterations=settings.max_synthesis_iterations,
            passing_score=settings.passing_quality_score,
        )
        self.evolver = SkillEvolver(
            max_depth=settings.max_evolution_depth,
            confirmation_required=False,
        )
        self.vault = CognitiveVault(base_dir=settings.vault_storage_path)
        self.registry = SkillRegistry()

        # 🆕 多智能体编排引擎
        self.orchestrator = MultiAgentOrchestrator(
            router=self.router, max_retries=2
        )

        # 🆕 分布式训练协调器
        self.trainer = DistributedTrainer(
            router=self.router,
            vault=self.vault,
            budget_usd=budget_usd,
        )

        # 加载内置技能
        load_built_in_skills(self.registry)
        logger.info(
            f"🌌 GodheadSDK 初始化完成 | 技能: {len(self.registry.get_skill_names())} | "
            f"预算: ${budget_usd} | 多Agent: ✅ | 分布式训练: ✅"
        )

    # ─── 核心 API ──────────────────────────────────────

    def synthesize(self, task: str, domain: str = "general",
                   budget: Optional[float] = None) -> Dict[str, Any]:
        """
        端到端合成：路由选模 → 对抗博弈 → 双轨入库。
        """
        dispatch = self.router.dispatch(task, budget_override=budget)
        gen_model = dispatch.model.name if dispatch else self.settings.default_generator_model
        crit_model = self.settings.default_critic_model

        result = self.synthesizer.run_synthesis(
            task=task,
            generator_model=gen_model,
            critic_model=crit_model,
        )

        self.vault.process_synthesis_result(result, domain=domain)

        return {
            "task": result.task,
            "converged": result.is_converged,
            "score": result.quality_score,
            "iterations": result.iterations,
            "generator": result.generator_model,
            "critic": result.critic_model,
            "elapsed": result.elapsed_seconds,
            "content_preview": result.final_content[:200],
        }

    def execute_skill(self, skill_id: str, **kwargs) -> Any:
        """执行已注册的技能"""
        return self.registry.execute(skill_id, **kwargs)

    def evolve_skill(self, skill_id: str, confirm: bool = True):
        """手动触发技能进化"""
        from core.evolver import EvolutionProposal, EvolutionMode, EvolutionTrigger

        proposal = EvolutionProposal(
            skill_id=skill_id,
            mode=EvolutionMode.FIX,
            trigger=EvolutionTrigger.MANUAL,
            reason="手动触发进化",
            confidence=1.0,
        )
        return self.evolver.evolve_skill(proposal, confirm=confirm)

    def search_vault(self, query: str) -> List[Dict]:
        """搜索认知金库"""
        from memory.vector_store import VectorStore
        vs = VectorStore(persist_dir=self.settings.vault_storage_path + "/chroma_db")
        return vs.search(query)

    # ─── 🆕 多智能体协作 API ───────────────────────────

    def collaborate(self, task: str,
                    roles: Optional[List[str]] = None,
                    consensus: str = "arbitration") -> Dict[str, Any]:
        """
        多 AI 协作完成复杂任务。

        自动聘用最适合任务的 AI 团队，协作执行并汇聚结果。

        Args:
            task: 任务描述
            roles: 角色列表 (如 ["architect", "critic", "analyst"])
                   不指定则自动拆解
            consensus: 共识策略 (arbitration/majority_vote/weighted_score/best_score)

        Returns:
            协作结果字典
        """
        from core.multi_agent import AgentRole, ConsensusStrategy

        # 角色映射
        role_map = {r.value: r for r in AgentRole}
        consensus_map = {s.value: s for s in ConsensusStrategy}

        if roles:
            agent_roles = [role_map.get(r, AgentRole.GENERATOR) for r in roles]
        else:
            # 自动拆解 → 识别所需角色
            subtasks = self.orchestrator.decompose_task(task)
            agent_roles = [st.required_role for st in subtasks]
            if not agent_roles:
                agent_roles = [AgentRole.ARCHITECT, AgentRole.CRITIC]

        strategy = consensus_map.get(consensus, ConsensusStrategy.ARBITRATION)

        result = self.orchestrator.collaborate(
            task=task,
            roles=agent_roles,
            consensus=strategy,
        )

        return {
            "task": result.task,
            "consensus_score": result.consensus_score,
            "agents": result.participating_agents,
            "agent_count": len(result.participating_agents),
            "strategy": result.consensus_strategy.value,
            "cost_usd": result.total_cost_usd,
            "elapsed": result.elapsed_seconds,
            "output_preview": result.final_output[:300],
        }

    def hire_team(self, roles: List[str]) -> List[Dict]:
        """
        聘用 AI 团队 (不执行任务，仅选模)。

        Args:
            roles: 角色列表

        Returns:
            已聘用的 AI 画像列表
        """
        from core.multi_agent import AgentRole

        role_map = {r.value: r for r in AgentRole}
        team = []
        for role_name in roles:
            role = role_map.get(role_name, AgentRole.GENERATOR)
            agent = self.orchestrator.hire(role)
            team.append({
                "agent_id": agent.agent_id,
                "role": agent.role.value,
                "model": agent.model,
                "provider": agent.provider,
                "capability": agent.capability_score,
            })
        return team

    # ─── 🆕 分布式训练 API ─────────────────────────────

    def train_distributed(self, tasks: List[str],
                          mode: str = "data_parallel",
                          modality: str = "general",
                          budget: Optional[float] = None) -> Dict[str, Any]:
        """
        分布式多模型训练。

        自动选择最适合每个任务模态的模型组合，并行训练，
        高质量结果自动存入认知金库。

        Args:
            tasks: 训练任务指令列表
            mode: 训练模式
                  - data_parallel: 同任务多模型并行
                  - knowledge_distillation: 强模型蒸馏弱模型
                  - ensemble_learning: 多模型投票集成
                  - progressive_refinement: 弱→强渐进细化
            modality: 任务模态 (text_reasoning/code_generation/math_logic/
                      creative_writing/multilingual/analysis/general)
            budget: 预算覆写

        Returns:
            训练报告字典
        """
        from core.distributed_trainer import (
            TrainingTask, TrainingMode, ModelModality
        )

        mode_map = {m.value: m for m in TrainingMode}
        modality_map = {m.value: m for m in ModelModality}

        t_mode = mode_map.get(mode, TrainingMode.DATA_PARALLEL)
        t_modality = modality_map.get(modality, ModelModality.GENERAL)

        # 将字符串列表转为 TrainingTask
        training_tasks = [
            TrainingTask(
                task_id=f"t_{i}",
                instruction=t,
                modality=t_modality,
                difficulty=5.0,
            )
            for i, t in enumerate(tasks)
        ]

        report = self.trainer.train(
            tasks=training_tasks,
            mode=t_mode,
            budget_override=budget,
        )

        return {
            "mode": report.mode.value,
            "total_tasks": report.total_tasks,
            "completed": report.completed_tasks,
            "total_tokens": report.total_tokens,
            "cost_usd": report.total_cost_usd,
            "avg_quality": report.avg_quality_score,
            "models_used": report.models_used,
            "sft_entries": report.sft_entries_generated,
            "distillation_pairs": report.distillation_pairs,
            "elapsed": report.elapsed_seconds,
        }

    # ─── 诊断 ──────────────────────────────────────────

    def list_skills(self) -> List[str]:
        """列出所有已注册技能"""
        return self.registry.get_skill_names()

    def get_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            "version": "2.1.0-alpha",
            "config": self.settings.to_dict(),
            "router": self.router.get_registry_stats(),
            "vault": self.vault.get_stats(),
            "skills": self.registry.get_stats(),
            "evolver": self.evolver.get_stats(),
            "multi_agent": self.orchestrator.get_stats(),
            "distributed_trainer": self.trainer.get_stats(),
        }

