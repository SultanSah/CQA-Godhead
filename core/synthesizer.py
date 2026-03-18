# core/synthesizer.py

import logging
import json
from dataclasses import dataclass
from typing import List, Dict, Optional

# 继承路由模块的配置（假设在同一级目录运行或稍后打包）
# from core.router import ModelProfile, EconomicRouter 
# 为了Alpha版独立运行演示，我们在此处构建轻量级Mock结构

logging.basicConfig(level=logging.INFO, format='%(asctime)s - [CQA-Synthesizer] - %(levelname)s - %(message)s')

@dataclass
class SynthesisResult:
    """合成数据结果载体"""
    task: str
    final_content: str
    iterations: int
    is_converged: bool
    quality_score: float

class AdversarialSynthesizer:
    """
    对抗性数据合成引擎 (Adversarial Data Synthesis Engine)
    核心逻辑：Actor-Critic (生成-审查) 多轮博弈循环
    """
    
    def __init__(self, max_iterations: int = 3, passing_score: float = 8.5):
        """
        :param max_iterations: 最大对抗迭代次数，控制API成本上限
        :param passing_score: 审查官判定的最低合格线 (0-10)
        """
        self.max_iterations = max_iterations
        self.passing_score = passing_score
        logging.info(f"对抗合成引擎启动 | 最大迭代: {max_iterations}次 | 熔断阈值: {passing_score}/10.0")

    def _mock_llm_call(self, role: str, prompt: str, context: str = "") -> str:
        """
        [接口预留层] 真正部署时，这里将对接 LiteLLM 或 OpenAI/Anthropic SDK
        Alpha 版仅作逻辑推演与状态机模拟。
        """
        if role == "generator":
            return f"【初稿内容】基于任务要求，生成的初步架构如下...\n（包含部分潜在逻辑漏洞与常识性偏误）"
        
        elif role == "critic":
            # 模拟审查官的严苛判定逻辑
            if "修订" in context:
                return '{"score": 9.0, "feedback": "逻辑闭环已形成，符合最高决策者利益。", "action": "approve"}'
            else:
                return '{"score": 6.5, "feedback": "发现致命漏洞：跨境资金流转的税务合规性未作充分隔离。请立即重构这部分逻辑。", "action": "reject"}'
        
        return ""

    def run_synthesis_loop(self, task: str, generator_model: str, critic_model: str) -> SynthesisResult:
        """
        执行对抗合成主循环 (The Adversarial Loop)
        """
        logging.info(f"启动合成飞轮 | 任务: '{task}'")
        logging.info(f"交战配置 -> 生成器: [{generator_model}] VS 审查官: [{critic_model}]")

        current_draft = ""
        iteration = 0
        converged = False
        final_score = 0.0

        while iteration < self.max_iterations:
            iteration += 1
            logging.info(f"--- 开启第 {iteration} 轮对抗博弈 ---")

            # 阶段一：生成器输出 (Actor Generate)
            gen_prompt = f"任务：{task}\n已有上下文：{current_draft}\n请生成或优化内容。"
            logging.debug(f"正在调用 {generator_model} 生成内容...")
            current_draft = self._mock_llm_call("generator", gen_prompt, context=current_draft)

            # 阶段二：审查官批判 (Critic Evaluate)
            critic_prompt = f"你是一个冷酷的顶级战略审核官。评估以下草案是否满足顶级商业与逻辑标准。输出JSON：score(0-10), feedback(具体漏洞), action(approve/reject)。\n草案内容：{current_draft}"
            logging.debug(f"正在调用 {critic_model} 进行红蓝对抗审查...")
            critic_response_str = self._mock_llm_call("critic", critic_prompt, context=f"第{iteration}次提交" if iteration > 1 else "")
            
            try:
                evaluation = json.loads(critic_response_str)
                final_score = evaluation.get("score", 0.0)
                feedback = evaluation.get("feedback", "")
                action = evaluation.get("action", "reject")
                
                logging.info(f"审查结果 -> 得分: {final_score}/10 | 动作: {action.upper()} | 评语: {feedback}")

                if final_score >= self.passing_score and action == "approve":
                    logging.info("博弈收敛：审查官验收通过。认知提纯完成。")
                    converged = True
                    break
                else:
                    logging.warning("草案被打回，准备将审查意见注入生成器，启动下一轮迭代...")
                    current_draft = f"【前序版本被拒】\n原内容：{current_draft}\n【审查官强制要求】：{feedback}\n请严格按照要求重构。"

            except json.JSONDecodeError:
                logging.error("审查官未输出标准JSON格式，强制进行下一次降级重试。")
                continue

        if not converged:
            logging.warning(f"达到最大迭代次数 ({self.max_iterations}) 仍未收敛，强制熔断以控制经济成本。")

        return SynthesisResult(
            task=task,
            final_content=current_draft,
            iterations=iteration,
            is_converged=converged,
            quality_score=final_score
        )

# ==========================================
# 本地测试桩 (Stub for local testing)
# ==========================================
if __name__ == "__main__":
    synthesizer = AdversarialSynthesizer(max_iterations=3, passing_score=8.5)
    
    # 模拟场景：以超充之城 (Supercharging City) 基础设施标准构想为高难度任务测试
    test_task = "起草一套结合欧盟标准的中国P2P绿色能源社区与储能微电网底层评级标准体系"
    
    # 假设经济学路由器 (Economic Router) 已经给出了调度分配
    worker = "llama-3-70b-instruct"    # 负责干脏活累活的廉价生成器
    judge = "gpt-4o"                   # 负责把控核心主权利益的顶配审查官
    
    result = synthesizer.run_synthesis_loop(test_task, worker, judge)
    
    print("\n" + "="*50)
    print(" 最终提纯数据 (JSONL 准备格式)")
    print("="*50)
    output_data = {
        "instruction": test_task,
        "output": result.final_content,
        "metadata": {
            "converged": result.is_converged,
            "iterations": result.iterations,
            "score": result.quality_score
        }
    }
    print(json.dumps(output_data, ensure_ascii=False, indent=2))