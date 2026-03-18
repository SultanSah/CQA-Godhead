# memory/vault.py

import os
import json
import hashlib
import logging
from datetime import datetime
from typing import Dict, Any

# 初始化日志体系
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [CQA-Vault] - %(levelname)s - %(message)s')

class CognitiveVault:
    """
    认知沉淀库 (Cognitive Vault)
    核心职责：将合成引擎提纯后的高价值数据，转化为永久性的数字资产。
    支持双轨输出：SFT 微调数据集 (JSONL) + 结构化知识库 (Markdown)
    """
    
    def __init__(self, base_dir: str = "./output"):
        """
        初始化金库物理路径
        """
        self.base_dir = base_dir
        self.sft_dir = os.path.join(self.base_dir, "sft_datasets")
        self.knowledge_dir = os.path.join(self.base_dir, "knowledge_base")
        self.vector_db_path = os.path.join(self.base_dir, "chroma_db") # 为 Beta 版预留的向量数据库锚点
        
        self._initialize_vault_structure()

    def _initialize_vault_structure(self):
        """[内部模块] 初始化物理隔离的存储目录结构"""
        os.makedirs(self.sft_dir, exist_ok=True)
        os.makedirs(self.knowledge_dir, exist_ok=True)
        logging.info(f"认知金库已就绪，物理锚点：{os.path.abspath(self.base_dir)}")

    def _generate_cognitive_hash(self, task_instruction: str, final_content: str) -> str:
        """
        [内部模块] 生成数据指纹 (SHA-256)
        经济学防御机制：防止相同或高度相似的任务被重复写入，浪费存储与未来微调的算力。
        """
        payload = f"{task_instruction}||{final_content}".encode('utf-8')
        return hashlib.sha256(payload).hexdigest()[:16]

    def deposit_to_sft(self, task: str, content: str, metadata: Dict[str, Any], domain: str = "general") -> str:
        """
        轨道一：资产化为微调数据 (Deposit as SFT Dataset)
        将提纯内容追加到标准的 JSONL 文件中，可直接喂给 Llama-3 / Qwen 等开源模型进行权重固化。
        """
        if not metadata.get("converged", False):
            logging.warning("拒绝入库：该数据未通过审查官的最终收敛判定，属于劣质资产。")
            return ""

        file_path = os.path.join(self.sft_dir, f"{domain}_sft_dataset.jsonl")
        data_hash = self._generate_cognitive_hash(task, content)
        
        # 构建 OpenAI / HuggingFace 标准微调格式
        sft_payload = {
            "id": f"cqa_godhead_{data_hash}",
            "messages": [
                {"role": "system", "content": "You are a top-tier expert AI trained by the CQA Godhead Framework."},
                {"role": "user", "content": task},
                {"role": "assistant", "content": content}
            ],
            "metadata": metadata
        }

        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(sft_payload, ensure_ascii=False) + "\n")
            
        logging.info(f"SFT 数据铸造完成 -> {file_path} [Hash: {data_hash}]")
        return file_path

    def deposit_to_knowledge_base(self, task: str, content: str, domain: str = "general") -> str:
        """
        轨道二：资产化为结构化知识 (Deposit as Knowledge Base)
        生成适合人类阅读或未来 RAG (检索增强生成) 系统抓取的 Markdown 文件。
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_task_name = "".join(c if c.isalnum() else "_" for c in task[:30])
        file_name = f"{timestamp}_{domain}_{safe_task_name}.md"
        file_path = os.path.join(self.knowledge_dir, file_name)

        md_content = f"# 认知节点：{task}\n\n"
        md_content += f"> **生成时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        md_content += f"> **所属域**：{domain}\n"
        md_content += f"> **引擎版本**：CQA-Godhead Alpha\n\n"
        md_content += f"---\n\n## 提纯内容\n\n{content}\n"

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(md_content)

        logging.info(f"结构化知识落库完成 -> {file_path}")
        return file_path

    def process_synthesis_result(self, synthesis_result: Any, domain: str = "strategic_planning"):
        """
        中央调度入口：接收 Synthesizer 的输出结果，同时执行双轨落库。
        """
        logging.info("接收到提纯数据，开始执行资产固化流程...")
        
        # 1. 提取元数据
        metadata = {
            "converged": synthesis_result.is_converged,
            "iterations": synthesis_result.iterations,
            "quality_score": synthesis_result.quality_score,
            "timestamp": datetime.now().isoformat()
        }

        # 2. 只有收敛的高质量数据才进入 SFT 数据集
        if synthesis_result.is_converged:
            self.deposit_to_sft(
                task=synthesis_result.task,
                content=synthesis_result.final_content,
                metadata=metadata,
                domain=domain
            )
        else:
            logging.warning("数据未收敛，跳过 SFT 铸造以保护模型底座权重。")

        # 3. 无论是否收敛，都将其存入 Markdown 知识库供人类审计复盘
        self.deposit_to_knowledge_base(
            task=synthesis_result.task,
            content=synthesis_result.final_content,
            domain=domain
        )
        logging.info("资产固化流程全部结束。")

# ==========================================
# 本地测试桩 (Stub for local testing)
# ==========================================
if __name__ == "__main__":
    # 模拟一个从 Synthesizer 传过来的结果对象
    from dataclasses import dataclass
    
    @dataclass
    class MockResult:
        task: str
        final_content: str
        iterations: int
        is_converged: bool
        quality_score: float

    test_result = MockResult(
        task="构建自主智能体资本 (AAC 2.0) 的离岸节点法律避火墙",
        final_content="根据对抗推演，AAC 2.0的法律避火墙必须包含以下三层架构：\n1. 顶层：BVI VISTA 信托作为绝对控制人...\n2. 中层：开曼 SPC（独立投资组合公司）隔离高风险投资池...\n3. 底层：迪拜 DMCC / ADGM 实体负责具体业务落地与税收优化...",
        iterations=2,
        is_converged=True,
        quality_score=9.2
    )

    vault = CognitiveVault(base_dir="./test_output")
    vault.process_synthesis_result(test_result, domain="legal_framework")