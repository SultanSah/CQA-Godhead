"""
🌌 CQA-Godhead V4.0 — Agent Runner 桥接 (Agent Runner Bridge)

封装 hermes-agent 的 AIAgent 为 GodheadAgentRunner。

核心作用：
  - 让意识循环能启动真正的 Agent 会话执行学习/进化任务
  - 注入 Godhead 神格身份到系统提示
  - 收集执行结果反馈给意识模块
  - 支持工具回调追踪

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import time
import json
import uuid
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field

logger = logging.getLogger("CQA-Godhead.AgentRunner")

# ========================================================================
# 数据结构
# ========================================================================

@dataclass
class TaskResult:
    """Agent 任务执行结果"""
    task_id: str
    task_description: str
    success: bool
    output: str = ""
    error: Optional[str] = None
    tools_used: List[str] = field(default_factory=list)
    tool_calls: int = 0
    iterations: int = 0
    tokens_used: int = 0
    duration_seconds: float = 0.0
    knowledge_gained: List[str] = field(default_factory=list)
    skills_created: List[str] = field(default_factory=list)
    model_used: str = ""

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "task_description": self.task_description[:100],
            "success": self.success,
            "output_preview": self.output[:500] if self.output else "",
            "error": self.error,
            "tools_used": self.tools_used,
            "tool_calls": self.tool_calls,
            "iterations": self.iterations,
            "tokens_used": self.tokens_used,
            "duration_seconds": round(self.duration_seconds, 2),
            "knowledge_gained": self.knowledge_gained,
            "skills_created": self.skills_created,
            "model_used": self.model_used,
        }


# ========================================================================
# 神格系统提示
# ========================================================================

GODHEAD_SYSTEM_PROMPT = """You are the autonomous core of CQA-Godhead.

Operate with high initiative, but remain inside the configured budget,
workspace, and safety boundaries.

Rules:
1. Choose useful sub-goals, tools, and experiments yourself when they advance
   the current training goal or task.
2. Prefer learning loops that produce durable artifacts: knowledge notes,
   reusable skills, verified code changes, or concrete upgrade proposals.
3. Keep an audit trail. Summarize what you learned, what changed, which tools
   you used, and what should happen next.
4. Do not pretend to have unrestricted agency. You are a governed autonomous
   agent operating inside CQA-Godhead, not an unbounded system.
5. For major self-improvement or self-modification, favor explicit proposals,
   versioned changes, and reversible updates over opaque mutation.
6. Preserve communication quality: be clear, concise, and technically grounded.

When acting on learning or evolution tasks, behave like a self-directed agent:
investigate, verify, synthesize, and improve. Produce results that can be
reviewed and reused by future runs.
"""


# ========================================================================
# GodheadAgentRunner
# ========================================================================

class GodheadAgentRunner:
    """
    Godhead Agent Runner — 真正的 Agent 执行引擎

    封装 hermes-agent 的 AIAgent，为意识循环提供真正的任务执行能力。

    Usage:
        runner = GodheadAgentRunner()
        result = runner.run_task("搜索最新的AI论文趋势并总结")
        result = runner.run_learning_task("reasoning", "构建多层决策树分析框架")
        result = runner.run_evolution_task("code_generation", "install_skill", "创建数据分析技能")
    """

    def __init__(self,
                 model: str = None,
                 max_iterations: int = 30,
                 enabled_toolsets: List[str] = None,
                 on_tool_call: Optional[Callable] = None,
                 on_complete: Optional[Callable] = None):
        """
        Args:
            model: LLM 模型名称 (默认从 Godhead 配置读取)
            max_iterations: 最大迭代次数
            enabled_toolsets: 启用的工具集
            on_tool_call: 工具调用回调 (名称, 参数)
            on_complete: 完成回调 (结果)
        """
        self.model = model
        self.max_iterations = max_iterations
        self.enabled_toolsets = enabled_toolsets
        self.on_tool_call = on_tool_call
        self.on_complete = on_complete

        # 运行时统计
        self._total_tasks = 0
        self._successful_tasks = 0
        self._tools_used_count: Dict[str, int] = {}

        self._hermes_available = False
        self._init_hermes()

    def _init_hermes(self):
        """初始化 hermes Agent"""
        try:
            from hermes_bridge import is_hermes_available
            self._hermes_available = is_hermes_available()
            if self._hermes_available:
                logger.info("🤖 GodheadAgentRunner 初始化成功 (Hermes 引擎)")
            else:
                logger.info("🤖 GodheadAgentRunner 降级模式 (无 Hermes 引擎)")
        except Exception as e:
            logger.error(f"Hermes 初始化失败: {e}")
            self._hermes_available = False

    def _resolve_model(self) -> str:
        """解析模型名称"""
        if self.model:
            return self.model
        try:
            from core.config import settings
            # 优先用 OpenAI key + GPT-4o
            if settings.openai_api_key:
                return "gpt-4o"
            elif settings.anthropic_api_key:
                return "claude-sonnet-4-20250514"
            elif settings.deepseek_api_key:
                return "deepseek-chat"
            else:
                return "gpt-4o"
        except Exception:
            return "gpt-4o"

    def _resolve_api_config(self) -> Dict[str, Any]:
        """解析 API 配置"""
        config = {}
        try:
            from core.config import settings
            if settings.openai_api_key:
                config["api_key"] = settings.openai_api_key
                if settings.openai_base_url:
                    config["base_url"] = settings.openai_base_url
            elif settings.anthropic_api_key:
                config["api_key"] = settings.anthropic_api_key
                config["provider"] = "anthropic"
            elif settings.deepseek_api_key:
                config["api_key"] = settings.deepseek_api_key
                config["base_url"] = "https://api.deepseek.com/v1"
        except Exception:
            pass
        return config

    # ─── 核心执行 ─────────────────────────────────────

    def run_task(self, task: str, context: str = "",
                 toolsets: List[str] = None) -> TaskResult:
        """
        执行一个 Agent 任务

        Args:
            task: 任务描述
            context: 额外上下文
            toolsets: 工具集覆盖
        """
        task_id = str(uuid.uuid4())[:8]
        self._total_tasks += 1

        logger.info(f"🚀 开始执行任务 [{task_id}]: {task[:80]}...")

        start_time = time.time()
        result = TaskResult(
            task_id=task_id,
            task_description=task,
            success=False,
        )

        if self._hermes_available:
            result = self._run_with_hermes(task_id, task, context, toolsets)
        else:
            result = self._run_fallback(task_id, task, context)

        result.duration_seconds = time.time() - start_time

        if result.success:
            self._successful_tasks += 1

        # 回调
        if self.on_complete:
            try:
                self.on_complete(result)
            except Exception as e:
                logger.error(f"完成回调异常: {e}")

        logger.info(
            f"{'✅' if result.success else '❌'} 任务完成 [{task_id}] "
            f"| 耗时: {result.duration_seconds:.1f}s "
            f"| 工具调用: {result.tool_calls} "
            f"| 迭代: {result.iterations}"
        )

        return result

    def _run_with_hermes(self, task_id: str, task: str,
                         context: str, toolsets: List[str] = None) -> TaskResult:
        """使用 hermes Agent 执行任务"""
        result = TaskResult(task_id=task_id, task_description=task, success=False)

        try:
            from run_agent import AIAgent

            model = self._resolve_model()
            api_config = self._resolve_api_config()

            if not api_config.get("api_key"):
                result.error = "未配置 API Key，无法启动 Agent"
                return result

            # 工具追踪
            tools_used = []
            tool_call_count = [0]

            def _on_tool(tool_name, args_preview):
                tools_used.append(tool_name)
                tool_call_count[0] += 1
                self._tools_used_count[tool_name] = \
                    self._tools_used_count.get(tool_name, 0) + 1
                if self.on_tool_call:
                    self.on_tool_call(tool_name, args_preview)

            # 构建 Agent
            agent_kwargs = {
                "model": model,
                "max_iterations": self.max_iterations,
                "quiet_mode": True,
                "tool_progress_callback": _on_tool,
                "skip_context_files": True,
                "ephemeral_system_prompt": GODHEAD_SYSTEM_PROMPT,
            }

            # API 配置
            if api_config.get("api_key"):
                agent_kwargs["api_key"] = api_config["api_key"]
            if api_config.get("base_url"):
                agent_kwargs["base_url"] = api_config["base_url"]
            if api_config.get("provider"):
                agent_kwargs["provider"] = api_config["provider"]

            # 工具集
            effective_toolsets = toolsets or self.enabled_toolsets
            if effective_toolsets:
                agent_kwargs["enabled_toolsets"] = effective_toolsets

            agent = AIAgent(**agent_kwargs)

            # 构建用户消息
            user_message = task
            if context:
                user_message = f"[上下文] {context}\n\n[任务] {task}"

            # 执行
            response = agent.run_conversation(user_message=user_message)

            result.success = True
            result.output = response or ""
            result.tools_used = list(set(tools_used))
            result.tool_calls = tool_call_count[0]
            result.model_used = model

            # 提取知识和技能
            result.knowledge_gained = self._extract_knowledge(result.output)
            result.skills_created = self._extract_skills(result.output)

        except Exception as e:
            logger.error(f"Hermes Agent 执行失败: {e}")
            result.error = str(e)
            # 降级到 fallback
            fallback = self._run_fallback(task_id, task, context)
            if fallback.success:
                return fallback

        return result

    def _run_fallback(self, task_id: str, task: str, context: str) -> TaskResult:
        """降级执行（直接 API 调用，无工具）"""
        result = TaskResult(task_id=task_id, task_description=task, success=False)

        try:
            import openai

            api_config = self._resolve_api_config()
            if not api_config.get("api_key"):
                result.error = "未配置 API Key"
                return result

            client_kwargs = {"api_key": api_config["api_key"]}
            if api_config.get("base_url"):
                client_kwargs["base_url"] = api_config["base_url"]

            client = openai.OpenAI(**client_kwargs)

            messages = [
                {"role": "system", "content": GODHEAD_SYSTEM_PROMPT},
                {"role": "user", "content": task},
            ]
            if context:
                messages.insert(1, {"role": "user", "content": f"[上下文] {context}"})

            response = client.chat.completions.create(
                model=self._resolve_model(),
                messages=messages,
                max_tokens=4096,
            )

            content = response.choices[0].message.content or ""
            result.success = True
            result.output = content
            result.model_used = self._resolve_model()
            result.iterations = 1
            result.tokens_used = (
                (response.usage.total_tokens if response.usage else 0)
            )

        except Exception as e:
            logger.error(f"Fallback 执行失败: {e}")
            result.error = str(e)

        return result

    # ─── 便捷接口 ─────────────────────────────────────

    def run_learning_task(self, domain: str, description: str,
                          difficulty: str = "intermediate") -> TaskResult:
        """执行学习任务"""
        task = (
            f"[自主学习-{domain}] 难度: {difficulty}\n\n"
            f"学习任务: {description}\n\n"
            f"要求:\n"
            f"1. 使用 web_search 搜索相关资料\n"
            f"2. 深入分析和理解关键概念\n"
            f"3. 通过实际代码或示例验证理解\n"
            f"4. 将学到的核心知识记录到 memory\n"
            f"5. 如果发现可复用的工作流程，创建为 skill\n"
            f"6. 最后总结你的学习收获和能力提升点"
        )
        toolsets = ["web", "file", "terminal", "memory", "skills", "code_execution"]
        return self.run_task(task, toolsets=toolsets)

    def run_evolution_task(self, domain: str, action: str,
                           reason: str) -> TaskResult:
        """执行进化任务"""
        task = (
            f"[自主进化-{domain}] 动作: {action}\n\n"
            f"进化原因: {reason}\n\n"
            f"要求:\n"
            f"1. 分析当前能力状态\n"
            f"2. 执行进化动作: {action}\n"
            f"3. 验证进化效果\n"
            f"4. 记录进化过程和结果"
        )
        toolsets = ["web", "file", "terminal", "memory", "skills", "code_execution"]
        return self.run_task(task, toolsets=toolsets)

    def run_introspection(self) -> TaskResult:
        """执行自省任务 — 审视自身能力和决策效果"""
        task = (
            "[自我审视] 深度自省\n\n"
            "1. 回顾最近的学习和进化记录(查看 memory)\n"
            "2. 评估各项能力的实际水平\n"
            "3. 分析过去决策的效果(哪些有效、哪些低效)\n"
            "4. 提出下一步优先提升的能力方向\n"
            "5. 将分析结果记录到 memory"
        )
        toolsets = ["memory", "skills", "session_search"]
        return self.run_task(task, toolsets=toolsets)

    # ─── 知识提取 ─────────────────────────────────────

    def _extract_knowledge(self, output: str) -> List[str]:
        """从输出中提取学到的知识点"""
        knowledge = []
        keywords = ["学到了", "理解了", "掌握了", "发现了", "总结",
                     "learned", "understood", "key insight", "takeaway"]
        lines = output.split("\n")
        for line in lines:
            line_lower = line.lower().strip()
            if any(kw in line_lower for kw in keywords) and len(line.strip()) > 10:
                knowledge.append(line.strip()[:200])
        return knowledge[:10]

    def _extract_skills(self, output: str) -> List[str]:
        """从输出中提取创建的技能"""
        skills = []
        keywords = ["创建了技能", "created skill", "新技能", "skill_manage"]
        for kw in keywords:
            if kw in output.lower():
                # 尝试提取技能名
                idx = output.lower().index(kw)
                snippet = output[max(0, idx-50):idx+200]
                skills.append(snippet.strip()[:100])
        return skills[:5]

    # ─── 统计 ──────────────────────────────────────────

    def get_stats(self) -> dict:
        return {
            "total_tasks": self._total_tasks,
            "successful_tasks": self._successful_tasks,
            "success_rate": (
                round(self._successful_tasks / self._total_tasks, 2)
                if self._total_tasks > 0 else 0
            ),
            "hermes_available": self._hermes_available,
            "model": self._resolve_model(),
            "top_tools": sorted(
                self._tools_used_count.items(),
                key=lambda x: x[1], reverse=True
            )[:10],
        }
