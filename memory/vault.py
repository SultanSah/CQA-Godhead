"""
🌌 CQA-Godhead V4.0 — 认知沉淀金库 V4.0 (Cognitive Vault)

将对抗合成引擎提纯后的高价值数据转化为永久性数字资产。
V4.0: 融合 hermes-agent 的 MemoryManager 模式 + 学习记忆 + 进化记忆。

四轨输出:
  1. SFT 微调数据集 (JSONL)
  2. 结构化知识库 (Markdown)
  3. 学习记忆 (JSON) — 自主学习的知识沉淀
  4. 进化记忆 (JSON) — 自主进化的决策与结果

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import os
import json
import hashlib
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List

logger = logging.getLogger("CQA-Godhead.Vault")


class CognitiveVault:
    """
    认知沉淀金库 V4.0

    四轨输出:
    1. SFT 微调数据集 (JSONL) — 可直接喂给开源模型进行权重固化
    2. 结构化知识库 (Markdown) — 适合人类审计与 RAG 检索
    3. 学习记忆 (JSON) — 自主学习过程中沉淀的知识节点
    4. 进化记忆 (JSON) — 每次进化的决策、结果、能力变化

    V4.0 升级:
    - SHA-256 去重检测
    - 统计面板
    - 学习记忆轨道
    - 进化记忆轨道
    - 融合 hermes-agent MemoryManager 的多提供者架构
    """

    def __init__(self, base_dir: str = "./output"):
        self.base_dir = base_dir
        self.sft_dir = os.path.join(base_dir, "sft_datasets")
        self.knowledge_dir = os.path.join(base_dir, "knowledge_base")
        self.evolution_dir = os.path.join(base_dir, "skill_versions")
        self.learning_dir = os.path.join(base_dir, "learning_memory")
        self.evolution_memory_dir = os.path.join(base_dir, "evolution_memory")

        self._hash_registry: set = set()  # 去重指纹集合
        self._stats = {
            "total_sft_entries": 0,
            "total_knowledge_entries": 0,
            "total_rejected": 0,
            "total_duplicates": 0,
            "total_learning_entries": 0,
            "total_evolution_entries": 0,
            "domains": {},
        }

        self._initialize_vault()

    def _initialize_vault(self):
        """初始化物理存储结构"""
        for d in [self.sft_dir, self.knowledge_dir, self.evolution_dir,
                  self.learning_dir, self.evolution_memory_dir]:
            os.makedirs(d, exist_ok=True)

        # 加载已有的指纹 (防重启后重复)
        self._load_existing_hashes()
        logger.info(f"认知金库就绪 | 路径: {os.path.abspath(self.base_dir)} | 已有指纹: {len(self._hash_registry)}")

    def _load_existing_hashes(self):
        """从已有 JSONL 文件中加载指纹"""
        for fname in os.listdir(self.sft_dir):
            if fname.endswith(".jsonl"):
                fpath = os.path.join(self.sft_dir, fname)
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        for line in f:
                            try:
                                data = json.loads(line.strip())
                                if "id" in data:
                                    self._hash_registry.add(data["id"])
                            except json.JSONDecodeError:
                                continue
                except Exception:
                    continue

    def _generate_hash(self, task: str, content: str) -> str:
        """生成内容指纹 (SHA-256 前 16 位)"""
        payload = f"{task}||{content}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()[:16]

    def _is_duplicate(self, data_hash: str) -> bool:
        """检查是否为重复数据"""
        entry_id = f"cqa_godhead_{data_hash}"
        return entry_id in self._hash_registry

    # ─── 轨道一: SFT 数据集 ─────────────────────────────

    def deposit_to_sft(self, task: str, content: str,
                       metadata: Dict[str, Any],
                       domain: str = "general") -> str:
        """
        将提纯内容追加到 JSONL 文件。

        Args:
            task: 原始任务指令
            content: 提纯后的内容
            metadata: 合成元数据 (converged, iterations, score...)
            domain: 所属域

        Returns:
            文件路径 (空字符串表示被拒绝)
        """
        # 质量门控: 未收敛的数据不入库
        if not metadata.get("converged", False):
            logger.warning("拒绝入库：数据未通过审查官收敛判定，属劣质资产。")
            self._stats["total_rejected"] += 1
            return ""

        # 去重检测
        data_hash = self._generate_hash(task, content)
        if self._is_duplicate(data_hash):
            logger.info(f"去重拦截：相同指纹 [{data_hash}] 已存在。")
            self._stats["total_duplicates"] += 1
            return ""

        file_path = os.path.join(self.sft_dir, f"{domain}_sft_dataset.jsonl")
        entry_id = f"cqa_godhead_{data_hash}"

        sft_payload = {
            "id": entry_id,
            "messages": [
                {"role": "system", "content": "You are a top-tier expert AI trained by the CQA Godhead Framework."},
                {"role": "user", "content": task},
                {"role": "assistant", "content": content},
            ],
            "metadata": {
                **metadata,
                "domain": domain,
                "timestamp": datetime.now().isoformat(),
                "engine_version": "CQA-Godhead V4.0",
            }
        }

        with open(file_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(sft_payload, ensure_ascii=False) + "\n")

        self._hash_registry.add(entry_id)
        self._stats["total_sft_entries"] += 1
        self._stats["domains"][domain] = self._stats["domains"].get(domain, 0) + 1

        logger.info(f"SFT 铸造完成 → {file_path} [Hash: {data_hash}]")
        return file_path

    # ─── 轨道二: 知识库 ─────────────────────────────────

    def deposit_to_knowledge_base(self, task: str, content: str,
                                  domain: str = "general",
                                  extra_metadata: Optional[Dict] = None) -> str:
        """
        生成 Markdown 知识节点。

        Args:
            task: 原始任务
            content: 内容
            domain: 域
            extra_metadata: 附加元数据

        Returns:
            文件路径
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(c if c.isalnum() else "_" for c in task[:30])
        file_name = f"{timestamp}_{domain}_{safe_name}.md"
        file_path = os.path.join(self.knowledge_dir, file_name)

        md = f"# 认知节点：{task}\n\n"
        md += f"> **生成时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        md += f"> **所属域**：{domain}\n"
        md += f"> **引擎版本**：CQA-Godhead V4.0\n\n"
        if extra_metadata:
            md += f"> **元数据**：`{json.dumps(extra_metadata, ensure_ascii=False)}`\n\n"
        md += f"---\n\n## 提纯内容\n\n{content}\n"

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(md)

        self._stats["total_knowledge_entries"] += 1
        logger.info(f"知识落库完成 → {file_path}")
        return file_path

    # ─── 中央调度 ──────────────────────────────────────

    def process_synthesis_result(self, result, domain: str = "general"):
        """
        接收合成引擎的输出结果，执行双轨落库。

        Args:
            result: SynthesisResult 对象
            domain: 所属域
        """
        logger.info("接收到提纯数据，开始资产固化...")

        metadata = {
            "converged": result.is_converged,
            "iterations": result.iterations,
            "quality_score": result.quality_score,
            "generator": getattr(result, "generator_model", ""),
            "critic": getattr(result, "critic_model", ""),
            "elapsed_seconds": getattr(result, "elapsed_seconds", 0),
        }

        # SFT 轨道 (仅收敛数据)
        if result.is_converged:
            self.deposit_to_sft(result.task, result.final_content, metadata, domain)
        else:
            logger.warning("数据未收敛，跳过 SFT 铸造。")

        # 知识库轨道 (所有数据)
        self.deposit_to_knowledge_base(
            result.task, result.final_content, domain,
            extra_metadata=metadata,
        )

        logger.info("资产固化完成。")

    # ─── V4.0 轨道三: 学习记忆 ─────────────────────────

    def deposit_learning_memory(self, domain: str, content: str,
                                score_before: float, score_after: float,
                                metadata: Dict[str, Any] = None) -> str:
        """
        存储自主学习记忆。

        Args:
            domain: 学习领域
            content: 学习内容摘要
            score_before: 学习前能力分
            score_after: 学习后能力分
            metadata: 附加元数据
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = os.path.join(self.learning_dir, f"{domain}_learning.jsonl")

        entry = {
            "timestamp": datetime.now().isoformat(),
            "domain": domain,
            "content": content,
            "score_before": score_before,
            "score_after": score_after,
            "improvement": round(score_after - score_before, 2),
            "metadata": metadata or {},
            "engine_version": "CQA-Godhead V4.0",
        }

        with open(file_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

        self._stats["total_learning_entries"] += 1
        logger.info(f"📚 学习记忆入库 → {domain} | {score_before:.1f} → {score_after:.1f}")
        return file_path

    # ─── V4.0 轨道四: 进化记忆 ─────────────────────────

    def deposit_evolution_memory(self, domain: str, action: str,
                                 decision: Dict[str, Any],
                                 result: Dict[str, Any],
                                 score_before: float,
                                 score_after: float) -> str:
        """
        存储自主进化记忆。

        Args:
            domain: 进化领域
            action: 进化动作
            decision: 进化决策详情
            result: 执行结果
            score_before: 进化前能力分
            score_after: 进化后能力分
        """
        file_path = os.path.join(self.evolution_memory_dir, f"{domain}_evolution.jsonl")

        entry = {
            "timestamp": datetime.now().isoformat(),
            "domain": domain,
            "action": action,
            "decision": decision,
            "result": result,
            "score_before": score_before,
            "score_after": score_after,
            "improvement": round(score_after - score_before, 2),
            "engine_version": "CQA-Godhead V4.0",
        }

        with open(file_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

        self._stats["total_evolution_entries"] += 1
        logger.info(f"🧬 进化记忆入库 → {domain} | {action} | {score_before:.1f} → {score_after:.1f}")
        return file_path

    # ─── 统计面板 ──────────────────────────────────────

    def get_stats(self) -> dict:
        """获取金库统计"""
        return {
            "sft_entries": self._stats["total_sft_entries"],
            "knowledge_entries": self._stats["total_knowledge_entries"],
            "learning_entries": self._stats.get("total_learning_entries", 0),
            "evolution_entries": self._stats.get("total_evolution_entries", 0),
            "rejected": self._stats["total_rejected"],
            "duplicates_blocked": self._stats["total_duplicates"],
            "unique_fingerprints": len(self._hash_registry),
            "domain_distribution": self._stats["domains"],
            "storage_path": os.path.abspath(self.base_dir),
            "version": "4.0",
        }


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    from dataclasses import dataclass

    @dataclass
    class MockResult:
        task: str
        final_content: str
        iterations: int
        is_converged: bool
        quality_score: float

    vault = CognitiveVault(base_dir="./test_output")

    result = MockResult(
        task="构建自主智能体资本 (AAC 2.0) 的离岸节点法律架构",
        final_content="根据对抗推演，AAC 2.0 需要三层架构: BVI + Cayman + DMCC...",
        iterations=2,
        is_converged=True,
        quality_score=9.2,
    )

    vault.process_synthesis_result(result, domain="legal_framework")

    # 测试去重
    vault.process_synthesis_result(result, domain="legal_framework")

    stats = vault.get_stats()
    print(f"\n金库统计: {json.dumps(stats, indent=2, ensure_ascii=False)}")
