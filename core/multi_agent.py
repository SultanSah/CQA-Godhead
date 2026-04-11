"""
🌌 CQA-Godhead — 多智能体编排引擎 (Multi-Agent Orchestrator)

核心能力：
  1. 聘用 (Hire)   — 根据任务需求自主选择并"聘用"最合适的外部 AI
  2. 委派 (Delegate) — 将子任务拆解并分发给不同专长的 AI
  3. 协作 (Collaborate) — 多 AI 协作完成复杂任务，结果汇聚与仲裁

设计理念：
  - 经济学驱动：每一次聘用都有 ROI 评估
  - 角色特化：每个被聘用的 AI 有明确的角色与职责边界
  - 共识机制：多 AI 输出通过投票/加权/仲裁达成共识
  - 容错恢复：单节点失败不影响整体任务

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import json
import time
import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from datetime import datetime

logger = logging.getLogger("CQA-Godhead.MultiAgent")


# ========================================================================
# 数据结构
# ========================================================================

class AgentRole(Enum):
    """智能体角色"""
    ARCHITECT = "architect"       # 架构师 — 高层设计与决策
    GENERATOR = "generator"       # 生成器 — 大批量内容生成
    CRITIC = "critic"             # 审查官 — 质量审查与漏洞检测
    RESEARCHER = "researcher"     # 研究员 — 信息检索与知识整合
    CODER = "coder"               # 工程师 — 代码生成与调试
    TRANSLATOR = "translator"     # 翻译官 — 跨语言/跨模态转换
    ANALYST = "analyst"           # 分析师 — 数据分析与洞察
    ARBITRATOR = "arbitrator"     # 仲裁者 — 多方观点汇聚与最终判定


class AgentStatus(Enum):
    """智能体状态"""
    IDLE = "idle"                 # 空闲
    HIRED = "hired"               # 已聘用
    WORKING = "working"           # 工作中
    COMPLETED = "completed"       # 已完成
    FAILED = "failed"             # 失败
    DISMISSED = "dismissed"       # 已解雇


class ConsensusStrategy(Enum):
    """共识策略"""
    MAJORITY_VOTE = "majority_vote"     # 多数投票
    WEIGHTED_SCORE = "weighted_score"   # 加权得分
    ARBITRATION = "arbitration"         # 仲裁者裁定
    BEST_SCORE = "best_score"           # 最高分选取


@dataclass
class AgentProfile:
    """被聘用的智能体画像"""
    agent_id: str
    role: AgentRole
    model: str                      # 底层模型 (gpt-4o, claude-3.5, llama-3-70b...)
    provider: str                   # 提供商
    capability_score: float         # 角色适配能力评分 (0-10)
    cost_per_call: float            # 每次调用估计成本 (USD)
    status: AgentStatus = AgentStatus.IDLE
    hired_at: Optional[str] = None
    result: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SubTask:
    """子任务"""
    task_id: str
    description: str
    required_role: AgentRole
    priority: int = 5                     # 1=最高, 10=最低
    assigned_agent: Optional[str] = None  # 指派的 agent_id
    dependencies: List[str] = field(default_factory=list)  # 依赖的 task_id
    result: Optional[str] = None
    status: str = "pending"               # pending/in_progress/completed/failed


@dataclass
class CollaborationResult:
    """协作结果"""
    task: str
    consensus_strategy: ConsensusStrategy
    final_output: str
    participating_agents: List[str]
    individual_results: Dict[str, str]
    consensus_score: float
    total_cost_usd: float
    elapsed_seconds: float


# ========================================================================
# 角色-模型匹配矩阵
# ========================================================================

# 每个角色对不同模型的适配度评分
ROLE_MODEL_AFFINITY = {
    AgentRole.ARCHITECT: {
        "gpt-4o": 9.5, "claude-3.5-sonnet": 9.8, "deepseek-chat": 8.5,
        "qwen-plus": 8.0, "llama-3-70b-instruct": 7.0, "gpt-4o-mini": 7.5,
    },
    AgentRole.GENERATOR: {
        "llama-3-70b-instruct": 9.0, "deepseek-chat": 8.5, "qwen-plus": 8.5,
        "gpt-4o-mini": 8.0, "gpt-4o": 7.5, "claude-3.5-sonnet": 7.0,
    },
    AgentRole.CRITIC: {
        "claude-3.5-sonnet": 9.5, "gpt-4o": 9.5, "deepseek-chat": 8.0,
        "qwen-plus": 7.5, "llama-3-70b-instruct": 6.5, "gpt-4o-mini": 7.0,
    },
    AgentRole.RESEARCHER: {
        "gpt-4o": 9.0, "claude-3.5-sonnet": 9.0, "deepseek-chat": 8.5,
        "qwen-plus": 8.0, "gpt-4o-mini": 7.5, "llama-3-70b-instruct": 7.0,
    },
    AgentRole.CODER: {
        "claude-3.5-sonnet": 9.8, "deepseek-chat": 9.5, "gpt-4o": 9.0,
        "gpt-4o-mini": 8.0, "qwen-plus": 7.5, "llama-3-70b-instruct": 7.0,
    },
    AgentRole.TRANSLATOR: {
        "gpt-4o": 9.0, "claude-3.5-sonnet": 8.5, "qwen-plus": 9.0,
        "deepseek-chat": 8.0, "gpt-4o-mini": 7.5, "llama-3-70b-instruct": 6.0,
    },
    AgentRole.ANALYST: {
        "gpt-4o": 9.0, "claude-3.5-sonnet": 9.0, "deepseek-chat": 8.5,
        "qwen-plus": 8.0, "gpt-4o-mini": 7.5, "llama-3-70b-instruct": 7.0,
    },
    AgentRole.ARBITRATOR: {
        "claude-3.5-sonnet": 9.8, "gpt-4o": 9.5, "deepseek-chat": 8.0,
        "qwen-plus": 7.5, "gpt-4o-mini": 7.0, "llama-3-70b-instruct": 6.0,
    },
}


# ========================================================================
# 多智能体编排引擎
# ========================================================================

class MultiAgentOrchestrator:
    """
    多智能体编排引擎

    核心流程:
    1. 任务拆解 → 识别需要哪些角色
    2. 智能聘用 → 根据角色-模型匹配矩阵选择最优模型
    3. 并行委派 → 将子任务分发给各 AI 并行执行
    4. 结果汇聚 → 多种共识策略 (投票/加权/仲裁)
    5. 容错恢复 → 单点失败自动重新委派

    使用方式:
        orchestrator = MultiAgentOrchestrator(router)
        result = orchestrator.collaborate(
            task="设计跨国基金架构",
            roles=[AgentRole.ARCHITECT, AgentRole.CRITIC, AgentRole.ANALYST],
            consensus=ConsensusStrategy.ARBITRATION,
        )
    """

    def __init__(self, router=None, max_retries: int = 2):
        """
        Args:
            router: EconomicRouter 实例 (用于预算感知)
            max_retries: 单节点失败重试次数
        """
        self.router = router
        self.max_retries = max_retries
        self._hired_agents: Dict[str, AgentProfile] = {}
        self._task_history: List[CollaborationResult] = []
        self._use_mock = True

        try:
            import litellm
            from .config import settings
            if settings.has_any_api_key():
                self._use_mock = False
        except ImportError:
            pass

        logger.info(
            f"多智能体编排引擎启动 | 模式: {'Real' if not self._use_mock else 'Mock'} | "
            f"重试: {max_retries}"
        )

    # ─── 聘用 (Hire) ─────────────────────────────────────

    def hire(self, role: AgentRole,
             preferred_model: Optional[str] = None) -> AgentProfile:
        """
        根据角色需求自主选择并聘用最合适的 AI。

        选择逻辑:
        1. 查询角色-模型匹配矩阵
        2. 结合 EconomicRouter 的预算约束
        3. 返回 ROI 最高的匹配
        """
        # 获取该角色的模型适配度
        affinity = ROLE_MODEL_AFFINITY.get(role, {})

        best_model = preferred_model
        best_score = 0.0
        best_cost = 0.0

        if not preferred_model:
            # 如果有 Router，结合预算选择
            if self.router:
                for model_name, score in sorted(
                    affinity.items(), key=lambda x: x[1], reverse=True
                ):
                    for m_name, m_profile in self.router.model_registry.items():
                        if m_name == model_name and m_profile.is_available:
                            best_model = model_name
                            best_score = score
                            best_cost = m_profile.input_cost_per_1k + m_profile.output_cost_per_1k
                            break
                    if best_model:
                        break
            else:
                # 无 Router 时直接选适配度最高的
                for model_name, score in sorted(
                    affinity.items(), key=lambda x: x[1], reverse=True
                ):
                    best_model = model_name
                    best_score = score
                    break

        if not best_model:
            best_model = "gpt-4o-mini"
            best_score = 7.0

        agent_id = f"{role.value}_{hashlib.md5(f'{best_model}_{time.time()}'.encode()).hexdigest()[:8]}"

        agent = AgentProfile(
            agent_id=agent_id,
            role=role,
            model=best_model,
            provider=self._get_provider(best_model),
            capability_score=best_score,
            cost_per_call=best_cost,
            status=AgentStatus.HIRED,
            hired_at=datetime.now().isoformat(),
        )

        self._hired_agents[agent_id] = agent
        logger.info(
            f"🤝 聘用 AI | 角色: {role.value} | 模型: {best_model} | "
            f"适配度: {best_score}/10 | ID: {agent_id}"
        )
        return agent

    def dismiss(self, agent_id: str):
        """解雇 AI"""
        if agent_id in self._hired_agents:
            self._hired_agents[agent_id].status = AgentStatus.DISMISSED
            logger.info(f"📤 解雇 AI | {agent_id}")

    def _get_provider(self, model_name: str) -> str:
        """推断模型的提供商"""
        if "gpt" in model_name:
            return "openai"
        elif "claude" in model_name:
            return "anthropic"
        elif "llama" in model_name:
            return "groq"
        elif "deepseek" in model_name:
            return "openai"  # via compatible API
        elif "qwen" in model_name:
            return "openai"
        return "openai"

    # ─── 委派 (Delegate) ────────────────────────────────

    def delegate(self, agent: AgentProfile, task: str,
                 system_prompt: str = "") -> str:
        """
        将任务委派给指定 AI 执行。

        Args:
            agent: 被聘用的 AI
            task: 任务描述
            system_prompt: 系统提示 (角色指令)

        Returns:
            AI 的执行结果
        """
        agent.status = AgentStatus.WORKING

        if not system_prompt:
            system_prompt = self._generate_role_prompt(agent.role)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": task},
        ]

        logger.info(f"📋 委派任务 → [{agent.agent_id}] ({agent.role.value})")

        for attempt in range(self.max_retries + 1):
            try:
                result = self._call_agent(agent.model, messages, agent.role.value)
                agent.status = AgentStatus.COMPLETED
                agent.result = result
                logger.info(f"✅ [{agent.agent_id}] 完成 ({len(result)} 字符)")
                return result
            except Exception as e:
                logger.warning(f"⚠️ [{agent.agent_id}] 第 {attempt+1} 次失败: {e}")
                if attempt >= self.max_retries:
                    agent.status = AgentStatus.FAILED
                    agent.result = f"[FAILED] {e}"
                    return agent.result

        return ""

    def _call_agent(self, model: str, messages: list, role_label: str) -> str:
        """调用 AI (Real or Mock)"""
        if self._use_mock:
            return self._mock_agent_call(role_label, messages[-1].get("content", ""))
        else:
            import litellm
            response = litellm.completion(model=model, messages=messages)
            return response.choices[0].message.content or ""

    def _mock_agent_call(self, role: str, task: str) -> str:
        """Mock 模拟各角色的 AI 响应"""
        mock_responses = {
            "architect": (
                "【架构师方案】\n"
                "基于任务需求，建议采用三层分布式架构：\n"
                "1. 控制层 — 神格协议调度中心 (CQA-Godhead)\n"
                "2. 执行层 — 多模型并行推理集群\n"
                "3. 存储层 — 认知金库 + 向量索引\n"
                "关键设计决策：采用 Event-Driven 编排，确保容错恢复。"
            ),
            "generator": (
                "【生成器输出】\n"
                "根据架构师的设计方案，已生成详细实现文档：\n"
                "- 模块间通信协议定义 (gRPC + WebSocket)\n"
                "- 数据流管线配置 (输入 → 处理 → 输出)\n"
                "- 资源调度算法 (基于 ROI 的弹性伸缩)"
            ),
            "critic": (
                "【审查官评估】\n"
                "整体质量评分: 8.7/10。发现以下待优化点：\n"
                "1. 跨区域延迟未考虑网络拓扑优化\n"
                "2. 建议增加模型推理结果的一致性校验层\n"
                "3. 容错恢复的 RTO 应缩短至 30 秒以内。"
            ),
            "researcher": (
                "【研究员报告】\n"
                "经检索分析，当前任务相关的关键知识点：\n"
                "- 分布式训练范式：数据并行 vs 模型并行 vs 管线并行\n"
                "- 联邦学习在多智能体协作中的应用前景\n"
                "- 现有方案对比: OpenSpace > DeepSpeed > Megatron-LM"
            ),
            "analyst": (
                "【分析师洞察】\n"
                "ROI 分析: 多模型协作相比单模型可提升 4.2x 产出质量，\n"
                "同时降低 46% Token 消耗 (通过技能复用)。\n"
                "建议预算分配: 审查官 40%, 生成器 35%, 研究员 25%"
            ),
        }
        return mock_responses.get(role, f"【{role}】任务已完成。输出: {task[:100]}...")

    def _generate_role_prompt(self, role: AgentRole) -> str:
        """为角色生成系统提示"""
        prompts = {
            AgentRole.ARCHITECT: "你是CQA-Godhead神格引擎的首席架构师。你负责高层系统设计、技术选型和架构决策。输出应包含清晰的层次结构和设计理由。",
            AgentRole.GENERATOR: "你是CQA-Godhead的高效内容生成器。你负责大批量高质量内容生成。遵循架构师的设计方案，输出详细、完整的实现内容。",
            AgentRole.CRITIC: "你是CQA-Godhead的顶级审查官。你用冷酷、精准的目光审视所有输出，找出逻辑漏洞、安全隐患和优化空间。输出JSON: {score, feedback, issues}。",
            AgentRole.RESEARCHER: "你是CQA-Godhead的首席研究员。你负责检索和整合全球知识，为决策提供数据支撑和学术依据。",
            AgentRole.CODER: "你是CQA-Godhead的资深工程师。你负责编写高质量、可维护、安全的代码。所有代码必须包含类型注解和文档。",
            AgentRole.TRANSLATOR: "你是CQA-Godhead的翻译官。你负责跨语言和跨模态的精确转换，保持原意和专业术语的准确性。",
            AgentRole.ANALYST: "你是CQA-Godhead的数据分析师。你负责量化分析、ROI评估和数据驱动的决策建议。用数据说话。",
            AgentRole.ARBITRATOR: "你是CQA-Godhead的最终仲裁者。你接收多个AI的观点，综合权衡后给出最终裁定。你的决定是最终的。",
        }
        return prompts.get(role, "你是CQA-Godhead的AI助手。")

    # ─── 协作 (Collaborate) ──────────────────────────────

    def collaborate(self, task: str,
                    roles: List[AgentRole],
                    consensus: ConsensusStrategy = ConsensusStrategy.ARBITRATION,
                    budget_per_agent: float = 1.0) -> CollaborationResult:
        """
        多 AI 协作完成复杂任务。

        流程:
        1. 为每个角色聘用最优 AI
        2. 并行委派同一任务
        3. 汇聚结果并执行共识策略
        4. 返回最终协作结果

        Args:
            task: 任务描述
            roles: 需要参与的角色列表
            consensus: 共识策略
            budget_per_agent: 每个 Agent 的预算

        Returns:
            CollaborationResult
        """
        start_time = time.time()
        logger.info(f"🌐 启动多智能体协作 | 任务: '{task[:50]}...' | 角色: {[r.value for r in roles]}")

        # 1. 聘用
        agents = []
        for role in roles:
            agent = self.hire(role)
            agents.append(agent)

        # 2. 委派 (顺序执行，Beta 版可改为并行)
        individual_results = {}
        for agent in agents:
            result = self.delegate(agent, task)
            individual_results[agent.agent_id] = result

        # 3. 共识
        final_output, consensus_score = self._reach_consensus(
            task, individual_results, agents, consensus
        )

        # 4. 计算成本
        total_cost = sum(a.cost_per_call for a in agents)
        elapsed = time.time() - start_time

        collab_result = CollaborationResult(
            task=task,
            consensus_strategy=consensus,
            final_output=final_output,
            participating_agents=[a.agent_id for a in agents],
            individual_results=individual_results,
            consensus_score=consensus_score,
            total_cost_usd=total_cost,
            elapsed_seconds=round(elapsed, 2),
        )

        self._task_history.append(collab_result)

        logger.info(
            f"🏆 协作完成 | 共识分: {consensus_score}/10 | "
            f"参与: {len(agents)} AI | 耗时: {elapsed:.1f}s"
        )

        # 5. 解雇临时工
        for agent in agents:
            self.dismiss(agent.agent_id)

        return collab_result

    def _reach_consensus(self, task: str,
                         results: Dict[str, str],
                         agents: List[AgentProfile],
                         strategy: ConsensusStrategy) -> tuple:
        """
        执行共识策略。

        Returns:
            (final_output, consensus_score)
        """
        if strategy == ConsensusStrategy.BEST_SCORE:
            # 选择能力评分最高的 agent 的输出
            best = max(agents, key=lambda a: a.capability_score)
            return results.get(best.agent_id, ""), best.capability_score

        elif strategy == ConsensusStrategy.ARBITRATION:
            # 聘用仲裁者汇总所有观点
            arbitrator = self.hire(AgentRole.ARBITRATOR)
            summary = "以下是多个AI专家对同一任务的独立分析结果，请综合后给出最终判定：\n\n"
            for aid, res in results.items():
                agent_obj = self._hired_agents.get(aid)
                role_name = agent_obj.role.value if agent_obj else "unknown"
                summary += f"--- [{role_name}] 的分析 ---\n{res}\n\n"
            summary += f"\n原始任务: {task}\n请给出你的最终仲裁结果。"

            final = self.delegate(arbitrator, summary)
            self.dismiss(arbitrator.agent_id)
            return final, 9.0

        elif strategy == ConsensusStrategy.MAJORITY_VOTE:
            # 简单多数：取最长输出 (作为信息密度代理)
            best_result = max(results.values(), key=len) if results else ""
            return best_result, 7.5

        elif strategy == ConsensusStrategy.WEIGHTED_SCORE:
            # 加权合并
            weighted_parts = []
            total_weight = sum(a.capability_score for a in agents)
            for agent in agents:
                weight = agent.capability_score / total_weight if total_weight > 0 else 1
                weighted_parts.append(
                    f"[权重 {weight:.1%} — {agent.role.value}]\n"
                    f"{results.get(agent.agent_id, '')}"
                )
            return "\n\n".join(weighted_parts), 8.0

        return list(results.values())[0] if results else "", 5.0

    # ─── 任务拆解 ──────────────────────────────────────

    def decompose_task(self, task: str) -> List[SubTask]:
        """
        智能拆解复合任务为子任务列表。
        Alpha 版使用启发式规则，Beta 版将用 LLM 自动拆解。
        """
        subtasks = []

        # 启发式规则：根据关键词识别需要的角色
        role_keywords = {
            AgentRole.ARCHITECT: ["架构", "设计", "框架", "系统", "architecture", "design"],
            AgentRole.RESEARCHER: ["研究", "搜索", "分析", "调查", "research", "analyze"],
            AgentRole.CODER: ["代码", "编程", "实现", "开发", "code", "implement"],
            AgentRole.CRITIC: ["审查", "评估", "检查", "review", "evaluate"],
            AgentRole.ANALYST: ["数据", "统计", "ROI", "成本", "data", "cost"],
            AgentRole.TRANSLATOR: ["翻译", "转换", "translate", "convert"],
        }

        task_lower = task.lower()
        detected_roles = set()

        for role, keywords in role_keywords.items():
            for kw in keywords:
                if kw in task_lower or kw in task:
                    detected_roles.add(role)
                    break

        # 至少包含一个研究和一个生成角色
        if not detected_roles:
            detected_roles = {AgentRole.RESEARCHER, AgentRole.GENERATOR}

        for i, role in enumerate(detected_roles):
            subtasks.append(SubTask(
                task_id=f"sub_{i}_{role.value}",
                description=f"从 {role.value} 角度执行: {task}",
                required_role=role,
                priority=3 if role == AgentRole.ARCHITECT else 5,
            ))

        logger.info(f"任务拆解 → {len(subtasks)} 子任务: {[s.required_role.value for s in subtasks]}")
        return subtasks

    # ─── 统计 ──────────────────────────────────────────

    def get_stats(self) -> dict:
        """获取编排引擎统计"""
        return {
            "total_hired": len(self._hired_agents),
            "active_agents": sum(
                1 for a in self._hired_agents.values()
                if a.status in (AgentStatus.HIRED, AgentStatus.WORKING)
            ),
            "completed_collaborations": len(self._task_history),
            "agents": {
                aid: {
                    "role": a.role.value,
                    "model": a.model,
                    "status": a.status.value,
                    "score": a.capability_score,
                }
                for aid, a in list(self._hired_agents.items())[-10:]  # 最近 10 个
            },
        }


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    orch = MultiAgentOrchestrator()

    # 测试：多 AI 协作设计架构
    result = orch.collaborate(
        task="设计一套全球化的自主智能体资本 (AAC 2.0) 基金架构",
        roles=[AgentRole.ARCHITECT, AgentRole.CRITIC, AgentRole.ANALYST],
        consensus=ConsensusStrategy.ARBITRATION,
    )

    print(f"\n{'='*50}")
    print(f"  协作结果")
    print(f"{'='*50}")
    print(f"  共识分: {result.consensus_score}/10")
    print(f"  参与者: {result.participating_agents}")
    print(f"  耗时: {result.elapsed_seconds}s")
    print(f"  输出: {result.final_output[:200]}...")
