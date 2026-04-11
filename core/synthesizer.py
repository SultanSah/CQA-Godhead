"""
🌌 CQA-Godhead — 对抗性数据合成引擎 V2.0 (Adversarial Synthesizer)

核心逻辑：Actor-Critic (生成-审查) 多轮博弈循环。
V2.0: 集成 EconomicRouter 智能选模，支持真实/Mock LLM 调用，
      添加 HITL 心魔劫拦截和流式输出。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import json
import time
from dataclasses import dataclass
from typing import Optional, Callable, Generator
from enum import Enum

logger = logging.getLogger("CQA-Godhead.Synthesizer")


# ========================================================================
# 数据结构
# ========================================================================

@dataclass
class SynthesisResult:
    """合成结果"""
    task: str
    final_content: str
    iterations: int
    is_converged: bool
    quality_score: float
    generator_model: str = ""
    critic_model: str = ""
    total_tokens: int = 0
    total_cost_usd: float = 0.0
    elapsed_seconds: float = 0.0


class SynthesisPhase(Enum):
    GENERATING = "generating"    # Actor 生成中
    CRITICIZING = "criticizing"  # Critic 审查中
    CONVERGED = "converged"      # 已收敛
    FUSED_OUT = "fused_out"      # 熔断


# ========================================================================
# 对抗合成引擎
# ========================================================================

class AdversarialSynthesizer:
    """
    对抗性数据合成引擎 V2.0

    核心循环:
      1. Generator (Actor) 生成内容
      2. Critic (审查官) 评判打分
      3. 若未通过 → 注入反馈，回到步骤 1
      4. 直到收敛 (score >= threshold) 或熔断 (max iterations)

    V2.0 新特性:
    - 集成 EconomicRouter 自动选模
    - Mock/Real 双模式 (无 API Key 时自动降级为 Mock)
    - HITL 心魔劫回调 (高风险操作拦截)
    - 详细的执行指标追踪
    """

    def __init__(self,
                 max_iterations: int = 5,
                 passing_score: float = 8.5,
                 enable_hitl: bool = False,
                 hitl_callback: Optional[Callable] = None):
        """
        Args:
            max_iterations: 最大博弈迭代次数 (经济学成本控制)
            passing_score: 审查官最低合格线 (0-10)
            enable_hitl: 是否启用 HITL 心魔劫
            hitl_callback: HITL 审批回调函数 (接收 dict, 返回 bool)
        """
        self.max_iterations = max_iterations
        self.passing_score = passing_score
        self.enable_hitl = enable_hitl
        self.hitl_callback = hitl_callback
        self._use_mock = True  # 默认 Mock 模式
        self._synthesis_history: list = []  # 合成历史

        # 尝试检测真实 LLM 可用性
        try:
            import litellm
            from .config import settings
            if settings.has_any_api_key():
                self._use_mock = False
                logger.info("合成引擎: 检测到 API Key，启用真实 LLM 模式。")
            else:
                logger.info("合成引擎: 无 API Key，启用 Mock 演示模式。")
        except ImportError:
            logger.info("合成引擎: litellm 未安装，启用 Mock 演示模式。")

        logger.info(
            f"对抗合成引擎 V2.0 启动 | 最大迭代: {max_iterations} | "
            f"合格线: {passing_score}/10 | 模式: {'Real' if not self._use_mock else 'Mock'}"
        )

    # ─── LLM 调用层 ─────────────────────────────────────────

    def _call_llm(self, model: str, messages: list, role_label: str = "") -> str:
        """
        统一 LLM 调用接口。
        有 API Key + litellm → 真实调用；否则 → Mock 模拟。
        """
        if self._use_mock:
            return self._mock_llm_call(role_label, messages[-1].get("content", ""))
        else:
            return self._real_llm_call(model, messages)

    def _real_llm_call(self, model: str, messages: list) -> str:
        """通过 litellm 调用真实 LLM"""
        try:
            import litellm
            response = litellm.completion(model=model, messages=messages)
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"LLM 调用失败 [{model}]: {e}")
            return f"[ERROR] LLM 调用失败: {e}"

    def _mock_llm_call(self, role: str, prompt: str) -> str:
        """Mock 模拟调用 (用于无 API Key 的演示和测试)"""
        if role == "generator":
            if "修订" in prompt or "重构" in prompt or "rejected" in prompt.lower():
                return (
                    "【修订版内容】\n"
                    "基于审查官的反馈，已重构以下关键架构：\n"
                    "1. 强化了跨境资金流转的税务合规隔离层\n"
                    "2. 增设了反洗钱 (AML) 三级过滤节点\n"
                    "3. 优化了信息不对称套利的法律防火墙\n"
                    "整体架构已满足顶级商业逻辑与法律合规要求。"
                )
            return (
                "【初稿内容】\n"
                "基于任务要求，生成的初步架构如下：\n"
                "1. 顶层控制实体 (BVI VISTA Trust)\n"
                "2. 中层投资隔离 (Cayman SPC)\n"
                "3. 底层业务落地 (Dubai DMCC)\n"
                "（注：部分跨境税务合规条款待进一步审查）"
            )
        elif role == "critic":
            if "修订" in prompt or "重构" in prompt or "rejected" in prompt.lower():
                return json.dumps({
                    "score": 9.2,
                    "feedback": "逻辑闭环已形成。税务合规层完整，AML 节点有效。符合最高决策者利益。",
                    "action": "approve"
                }, ensure_ascii=False)
            return json.dumps({
                "score": 6.5,
                "feedback": "发现致命漏洞：跨境资金流转的税务合规性未作充分隔离。请立即重构。",
                "action": "reject"
            }, ensure_ascii=False)
        return ""

    # ─── 主循环 ─────────────────────────────────────────────

    def run_synthesis(self, task: str,
                      generator_model: str = "",
                      critic_model: str = "") -> SynthesisResult:
        """
        执行对抗合成主循环。

        Args:
            task: 合成任务描述
            generator_model: 生成器模型 (空则使用默认)
            critic_model: 审查官模型 (空则使用默认)

        Returns:
            SynthesisResult
        """
        from .config import settings

        generator_model = generator_model or settings.default_generator_model
        critic_model = critic_model or settings.default_critic_model

        logger.info(f"启动合成飞轮 | 任务: '{task[:50]}...'")
        logger.info(f"交战配置 → 生成器: [{generator_model}] VS 审查官: [{critic_model}]")

        start_time = time.time()
        current_draft = ""
        iteration = 0
        converged = False
        final_score = 0.0

        while iteration < self.max_iterations:
            iteration += 1
            logger.info(f"--- 第 {iteration}/{self.max_iterations} 轮对抗博弈 ---")

            # ── 阶段一：生成器输出 ──
            gen_context = f"已有上下文：{current_draft}\n" if current_draft else ""
            gen_prompt = f"任务：{task}\n{gen_context}请生成或优化内容。"
            gen_messages = [
                {"role": "system", "content": "你是一个顶级的专业内容生成器。"},
                {"role": "user", "content": gen_prompt},
            ]

            current_draft = self._call_llm(generator_model, gen_messages, "generator")
            logger.info(f"生成器输出 ({len(current_draft)} 字符)")

            # ── HITL 心魔劫拦截 ──
            if self.enable_hitl and self.hitl_callback:
                hitl_data = {
                    "iteration": iteration,
                    "draft_preview": current_draft[:200],
                    "generator": generator_model,
                }
                approved = self.hitl_callback(hitl_data)
                if not approved:
                    logger.warning("HITL 审批被拒绝，合成中止。")
                    return SynthesisResult(
                        task=task, final_content=current_draft,
                        iterations=iteration, is_converged=False,
                        quality_score=0.0,
                        generator_model=generator_model,
                        critic_model=critic_model,
                        elapsed_seconds=time.time() - start_time,
                    )

            # ── 阶段二：审查官批判 ──
            critic_prompt = (
                "你是一个冷酷的顶级战略审核官。评估以下草案是否满足顶级商业与逻辑标准。\n"
                "输出严格的 JSON 格式: {\"score\": 0-10, \"feedback\": \"具体漏洞\", \"action\": \"approve/reject\"}\n\n"
                f"草案内容：\n{current_draft}"
            )
            critic_messages = [
                {"role": "system", "content": "你是CQA-Godhead的审查官。只输出JSON格式。"},
                {"role": "user", "content": critic_prompt},
            ]

            critic_response = self._call_llm(critic_model, critic_messages, "critic")

            try:
                evaluation = json.loads(critic_response)
                final_score = float(evaluation.get("score", 0.0))
                feedback = evaluation.get("feedback", "")
                action = evaluation.get("action", "reject")

                logger.info(f"审查结果 → 得分: {final_score}/10 | 动作: {action.upper()}")
                logger.info(f"  评语: {feedback[:100]}")

                if final_score >= self.passing_score and action == "approve":
                    logger.info("✅ 博弈收敛：审查官验收通过。认知提纯完成。")
                    converged = True
                    break
                else:
                    logger.warning("❌ 草案被打回，注入反馈启动下一轮迭代...")
                    current_draft = (
                        f"【前序版本被审查官拒绝】\n原内容：{current_draft}\n"
                        f"【审查官强制修订要求】：{feedback}\n请严格按照要求重构。"
                    )

            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"审查官未输出标准 JSON: {e}，强制重试。")
                continue

        if not converged:
            logger.warning(
                f"达到最大迭代次数 ({self.max_iterations}) 仍未收敛，"
                "强制熔断以控制经济成本。"
            )

        elapsed = time.time() - start_time

        result = SynthesisResult(
            task=task,
            final_content=current_draft,
            iterations=iteration,
            is_converged=converged,
            quality_score=final_score,
            generator_model=generator_model,
            critic_model=critic_model,
            elapsed_seconds=round(elapsed, 2),
        )

        # 记录历史
        self._synthesis_history.append({
            "task": task[:80],
            "converged": converged,
            "score": final_score,
            "iterations": iteration,
            "elapsed": round(elapsed, 2),
        })
        if len(self._synthesis_history) > 20:
            self._synthesis_history = self._synthesis_history[-20:]

        return result

    def get_stats(self) -> dict:
        """合成引擎统计"""
        total = len(self._synthesis_history)
        converged = sum(1 for h in self._synthesis_history if h["converged"])
        avg_iter = sum(h["iterations"] for h in self._synthesis_history) / total if total else 0
        avg_score = sum(h["score"] for h in self._synthesis_history) / total if total else 0
        return {
            "total_sessions": total,
            "convergence_rate": round(converged / total, 2) if total else 0,
            "avg_iterations": round(avg_iter, 1),
            "avg_quality_score": round(avg_score, 1),
            "mode": "Real" if not self._use_mock else "Mock",
            "max_iterations": self.max_iterations,
            "passing_score": self.passing_score,
        }


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    synth = AdversarialSynthesizer(max_iterations=3, passing_score=8.5)

    result = synth.run_synthesis(
        task="起草一套结合欧盟标准的中国P2P绿色能源社区微电网评级体系",
        generator_model="llama-3-70b-instruct",
        critic_model="gpt-4o",
    )

    print(f"\n{'='*50}")
    print(f" 合成结果")
    print(f"{'='*50}")
    print(f"  收敛: {result.is_converged}")
    print(f"  迭代: {result.iterations}")
    print(f"  评分: {result.quality_score}/10")
    print(f"  耗时: {result.elapsed_seconds}s")
    print(f"  内容: {result.final_content[:200]}...")
