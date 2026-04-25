"""
🌌 CQA-Godhead V4.0 — Agent 接入 SDK (Godhead SDK)

让任何智能体通过 SDK 接入"神格协议" — 一行代码获得自进化能力。
V4.0: 自主意识 + Agent Runner + 工具编排 + 会话管理 + 技能市场 + 多平台通信。

兼容 OpenClaw / hermes-agent / nanobot / Claude Code。

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger("CQA-Godhead.SDK")


class GodheadSDK:
    """
    神格协议 SDK V4.0 — 通用智能体接入层

    Usage:
        from interfaces.agent_sdk import GodheadSDK

        godhead = GodheadSDK()

        # V4.0: 真实 Agent 执行
        result = godhead.run_task("搜索最新AI论文趋势")

        # 自主意识
        godhead.set_training_goal("掌握量子计算基础")
        godhead.consciousness.wake_up()
        report = godhead.get_growth_report()

        # V4.0: 训练意图解析
        intent = godhead.analyze_training_content("学习Python高级编程")

        # 工具编排 (融合 hermes 49 个工具)
        tools = godhead.get_available_tools()
        result = godhead.execute_tool("web_search", query="AI trends")

        # 多平台通信 (V4.0: 14个平台)
        platforms = godhead.get_platform_status()

        # 多 AI 协作
        collab = godhead.collaborate("设计基金架构", roles=["architect", "critic"])
    """

    def __init__(self, budget_usd: float = 10.0):
        from core.config import settings
        from core.router import EconomicRouter
        from core.synthesizer import AdversarialSynthesizer
        from core.evolver import SkillEvolver
        from core.multi_agent import MultiAgentOrchestrator
        from core.distributed_trainer import DistributedTrainer
        from core.consciousness import AutonomousConsciousness
        from core.tool_orchestrator import ToolOrchestrator
        from core.session_manager import SessionManager
        from memory.vault import CognitiveVault
        from skills.registry import SkillRegistry
        from skills.built_in import load_built_in_skills
        from skills.skill_hub import SkillHub
        from hermes_bridge import get_hermes_runtime_status

        self.settings = settings
        self._hermes_runtime = get_hermes_runtime_status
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

        # 多智能体编排引擎
        self.orchestrator = MultiAgentOrchestrator(
            router=self.router, max_retries=2
        )

        # 分布式训练协调器
        self.trainer = DistributedTrainer(
            router=self.router,
            vault=self.vault,
            budget_usd=budget_usd,
        )

        # V4.0: 会话管理器
        self.session_manager = SessionManager(
            db_path=settings.session_db_path,
            fts_enabled=settings.session_fts_enabled,
        )

        # V4.0: 工具编排引擎
        self.tool_orchestrator = ToolOrchestrator(
            mode=settings.toolset_mode,
        )

        # V4.0: 技能市场 Hub
        self.skill_hub = SkillHub(
            skills_dir=settings.skill_storage_path,
            github_taps=settings.github_skill_taps,
        )

        # V4.0: Agent Runner — 真正的任务执行引擎
        from hermes_bridge.agent_runner import GodheadAgentRunner
        self.agent_runner = GodheadAgentRunner(
            model=None,  # 自动解析
            max_iterations=settings.agent_max_iterations,
        )

        # V4.0: 多平台通信网关
        from hermes_bridge.gateway_bridge import HermesGatewayBridge
        self.gateway_bridge = HermesGatewayBridge()

        # V4.0: 自主意识内核 (神格之魂 — 带 Agent Runner)
        self.consciousness = AutonomousConsciousness(
            session_manager=self.session_manager,
            tool_orchestrator=self.tool_orchestrator,
            evolver=self.evolver,
            trainer=self.trainer,
            vault=self.vault,
            router=self.router,
            synthesizer=self.synthesizer,
            registry=self.registry,
            agent_runner=self.agent_runner,
            gateway_bridge=self.gateway_bridge,
        )

        # 加载内置技能
        load_built_in_skills(self.registry)

        logger.info(
            f"🌌 GodheadSDK V4.0 初始化完成 | 技能: {len(self.registry.get_skill_names())} | "
            f"预算: ${budget_usd} | 意识: ✅ | 工具: {self.tool_orchestrator.get_stats()['total_tools']} | "
            f"Agent: {'Hermes' if self.agent_runner._hermes_available else 'Fallback'} | "
            f"平台: {len(self.gateway_bridge.get_supported_platforms())}"
        )

    async def aclose(self):
        """Release runtime resources created by the SDK."""
        try:
            self.consciousness.stop()
        except Exception:
            pass
        try:
            if getattr(self.gateway_bridge, "_gateway_runner", None):
                await self.gateway_bridge.stop_gateway()
        except Exception:
            pass
        self.close()

    def close(self):
        """Close local resources that do not require async teardown."""
        try:
            self.session_manager.close()
        except Exception:
            pass

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    def get_runtime_status(self) -> Dict[str, Any]:
        runtime = self._hermes_runtime()
        runtime["autonomy_mode"] = self.settings.autonomy_mode
        runtime["agent_max_iterations"] = self.settings.agent_max_iterations
        runtime["synthesis_mode"] = self.synthesizer.get_stats().get("mode")
        runtime["gateway"] = self.gateway_bridge.get_stats()
        return runtime

    # ─── 核心 API ──────────────────────────────────────

    def synthesize(self, task: str, domain: str = "general",
                   budget: Optional[float] = None) -> Dict[str, Any]:
        """端到端合成：路由选模 → 对抗博弈 → 双轨入库。"""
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
            "domain": domain,
            "converged": result.is_converged,
            "score": result.quality_score,
            "quality_score": result.quality_score,
            "iterations": result.iterations,
            "generator": result.generator_model,
            "critic": result.critic_model,
            "elapsed": result.elapsed_seconds,
            "total_tokens": result.total_tokens,
            "total_cost_usd": result.total_cost_usd,
            "mode": self.synthesizer.get_stats().get("mode"),
            "content": result.final_content,
            "final_content": result.final_content,
            "final_answer": result.final_content,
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

    # ─── V4.0 自主意识 API ────────────────────────────

    def set_training_goal(self, description: str,
                          target_domains: List[str] = None,
                          target_score: float = 8.0) -> Dict[str, Any]:
        """
        设定训练目标 — AI 将根据此目标自主学习和进化。

        Args:
            description: 目标描述（如"掌握量子计算基础"）
            target_domains: 目标领域列表
            target_score: 目标能力分数 (0-10)

        Returns:
            训练目标详情
        """
        goal = self.consciousness.set_training_goal(
            description=description,
            target_domains=target_domains,
            target_score=target_score,
        )
        return {
            "goal_id": goal.goal_id,
            "description": goal.description,
            "target_domains": goal.target_domains,
            "target_score": goal.target_score,
            "learning_path": goal.learning_path,
        }

    def get_growth_report(self) -> Dict[str, Any]:
        """获取 AI 成长报告"""
        return self.consciousness.get_growth_report()

    def start_consciousness(self):
        """启动自主意识循环（后台运行）"""
        self.consciousness.start(
            wake_interval=self.settings.consciousness_wake_interval,
        )

    def stop_consciousness(self):
        """停止自主意识循环"""
        self.consciousness.stop()

    def trigger_wake(self):
        """手动触发一次意识唤醒"""
        self.consciousness.wake_up()

    # ─── V4.0 工具编排 API ────────────────────────────

    def get_available_tools(self) -> List[Dict[str, Any]]:
        """获取所有可用工具"""
        tools = self.tool_orchestrator.list_tools()
        return [
            {
                "name": t.name,
                "description": t.description,
                "category": t.category.value,
                "safety_level": t.safety_level.value,
                "call_count": t.call_count,
            }
            for t in tools
        ]

    def execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """执行工具"""
        result = self.tool_orchestrator.execute(tool_name, **kwargs)
        return {
            "tool": result.tool_name,
            "success": result.success,
            "output": result.output,
            "error": result.error,
            "duration_ms": result.duration_ms,
        }

    def get_function_schemas(self) -> List[Dict]:
        """获取 OpenAI Function Calling Schema"""
        return self.tool_orchestrator.get_function_schemas()

    # ─── V4.0 技能市场 API ────────────────────────────

    def search_skills(self, query: str) -> List[Dict[str, Any]]:
        """搜索技能市场"""
        results = self.skill_hub.search(query)
        return [
            {
                "name": r.name,
                "description": r.description,
                "source": r.source,
                "trust_level": r.trust_level,
                "installed": r.installed,
            }
            for r in results
        ]

    def install_skill(self, identifier: str) -> Dict[str, Any]:
        """安装技能"""
        return self.skill_hub.install(identifier)

    def uninstall_skill(self, name: str) -> bool:
        """卸载技能"""
        return self.skill_hub.uninstall(name)

    # ─── V4.0 会话管理 API ────────────────────────────

    def create_session(self, source: str = "sdk", **kwargs) -> str:
        """创建会话"""
        return self.session_manager.create_session(source, **kwargs)

    def get_session_insights(self, days: int = 30) -> Dict[str, Any]:
        """获取会话洞察"""
        return self.session_manager.get_insights(days)

    def search_history(self, query: str) -> List[Dict]:
        """全文检索消息历史"""
        return self.session_manager.search_messages(query)

    # ─── 多智能体协作 API ───────────────────────────

    def collaborate(self, task: str,
                    roles: Optional[List[str]] = None,
                    consensus: str = "arbitration") -> Dict[str, Any]:
        """多 AI 协作完成复杂任务。"""
        from core.multi_agent import AgentRole, ConsensusStrategy

        role_map = {r.value: r for r in AgentRole}
        consensus_map = {s.value: s for s in ConsensusStrategy}

        if roles:
            agent_roles = [role_map.get(r, AgentRole.GENERATOR) for r in roles]
        else:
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
        """聘用 AI 团队"""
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

    # ─── 分布式训练 API ─────────────────────────────

    def train_distributed(self, tasks: List[str],
                          mode: str = "data_parallel",
                          modality: str = "general",
                          budget: Optional[float] = None) -> Dict[str, Any]:
        """分布式多模型训练。"""
        from core.distributed_trainer import (
            TrainingTask, TrainingMode, ModelModality
        )

        mode_map = {m.value: m for m in TrainingMode}
        modality_map = {m.value: m for m in ModelModality}

        t_mode = mode_map.get(mode, TrainingMode.DATA_PARALLEL)
        t_modality = modality_map.get(modality, ModelModality.GENERAL)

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

    # ─── V4.0 Agent 执行 API ──────────────────────────

    def run_task(self, task: str, context: str = "",
                 toolsets: List[str] = None) -> Dict[str, Any]:
        """
        V4.0: 使用真正的 Agent 执行任务。
        AI 将自主选择工具(搜索、代码、浏览器等)来完成任务。
        """
        result = self.agent_runner.run_task(task, context=context, toolsets=toolsets)
        return result.to_dict()

    def analyze_training_content(self, user_input: str) -> Dict[str, Any]:
        """
        V4.0: 分析训练内容,生成学习计划。
        AI 自主解析用户的训练意图,映射到能力域和目标分数。
        """
        intent = self.consciousness.parse_training_intent(user_input)
        goal = self.consciousness.set_training_goal(
            description=intent["suggested_goal"],
            target_domains=intent["domains"],
            target_score=intent["target_score"],
        )
        return {
            "intent": intent,
            "goal_id": goal.goal_id,
            "learning_path": goal.learning_path,
            "message": f"AI 将自主学习并进化以达成目标: {intent['suggested_goal']}",
        }

    def get_consciousness_dashboard(self) -> Dict[str, Any]:
        """V4.0: 意识仪表盘数据"""
        report = self.consciousness.get_growth_report()
        return {
            "state": report["state"],
            "capability_radar": report["capability_profile"],
            "training_goals": report["training_goals"],
            "recent_decisions": report["recent_decisions"],
            "wake_count": report["wake_count"],
            "total_learning_sessions": report["total_learning_sessions"],
            "total_evolution_cycles": report["total_evolution_cycles"],
            "daily_budget_remaining": report["daily_budget_remaining"],
            "agent_stats": self.agent_runner.get_stats(),
            "tool_stats": self.tool_orchestrator.get_stats(),
            "platform_status": self.gateway_bridge.get_platform_status(),
            "runtime": self.get_runtime_status(),
            "gateway": self.gateway_bridge.get_stats(),
        }

    # ─── V4.0 多平台通信 API ──────────────────────────

    def get_platform_status(self) -> Dict[str, str]:
        """获取通信平台状态"""
        return self.gateway_bridge.get_platform_status()

    def send_notification(self, message: str, platform: str = None) -> bool:
        """发送通知到消息平台"""
        return self.gateway_bridge.send_notification(message, platform)

    # ─── 诊断 ──────────────────────────────────────────

    def list_skills(self) -> List[str]:
        """列出所有已注册技能"""
        return self.registry.get_skill_names()

    def get_status(self) -> Dict[str, Any]:
        """获取系统全局状态"""
        return {
            "version": "4.0.0",
            "config": self.settings.to_dict(),
            "router": self.router.get_registry_stats(),
            "vault": self.vault.get_stats(),
            "skills": self.registry.get_stats(),
            "evolver": self.evolver.get_stats(),
            "multi_agent": self.orchestrator.get_stats(),
            "distributed_trainer": self.trainer.get_stats(),
            # V4.0
            "consciousness": self.consciousness.get_stats(),
            "tool_orchestrator": self.tool_orchestrator.get_stats(),
            "session_manager": self.session_manager.get_stats(),
            "skill_hub": self.skill_hub.get_stats(),
            "agent_runner": self.agent_runner.get_stats(),
            "gateway": self.gateway_bridge.get_stats(),
            "runtime": self.get_runtime_status(),
        }
