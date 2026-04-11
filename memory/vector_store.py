"""
🌌 CQA-Godhead — 向量检索接口 (Vector Store)

预留 ChromaDB / FAISS 向量检索能力，用于 RAG 增强生成。
Beta 版本将完整实现，当前提供接口定义和 Mock 模式。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger("CQA-Godhead.VectorStore")


class VectorStore:
    """
    向量检索接口 (预留)

    Beta 版将接入:
    - ChromaDB (轻量级本地向量数据库)
    - FAISS (高性能向量检索)
    - Pinecone (云端向量服务)

    当前版本提供:
    - 接口定义 (embed / search / delete)
    - Mock 文本搜索 (关键词匹配)
    """

    def __init__(self, persist_dir: str = "./output/chroma_db"):
        self.persist_dir = persist_dir
        self._available = False
        self._mock_store: List[Dict[str, Any]] = []

        # 尝试加载 ChromaDB
        try:
            import chromadb
            self._client = chromadb.PersistentClient(path=persist_dir)
            self._collection = self._client.get_or_create_collection("godhead_knowledge")
            self._available = True
            logger.info(f"向量数据库已连接 | 路径: {persist_dir}")
        except ImportError:
            logger.info("ChromaDB 未安装，向量检索功能使用 Mock 模式。")
        except Exception as e:
            logger.warning(f"ChromaDB 初始化失败: {e}，使用 Mock 模式。")

    @property
    def available(self) -> bool:
        return self._available

    def embed_document(self, doc_id: str, content: str,
                       metadata: Optional[Dict] = None) -> bool:
        """存储文档向量"""
        if self._available:
            try:
                self._collection.upsert(
                    ids=[doc_id],
                    documents=[content],
                    metadatas=[metadata or {}],
                )
                return True
            except Exception as e:
                logger.error(f"向量存储失败: {e}")
                return False
        else:
            self._mock_store.append({
                "id": doc_id, "content": content,
                "metadata": metadata or {},
            })
            return True

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """语义搜索"""
        if self._available:
            try:
                results = self._collection.query(
                    query_texts=[query], n_results=top_k
                )
                return [
                    {"id": id_, "content": doc, "metadata": meta}
                    for id_, doc, meta in zip(
                        results["ids"][0],
                        results["documents"][0],
                        results["metadatas"][0],
                    )
                ]
            except Exception as e:
                logger.error(f"向量搜索失败: {e}")
                return []
        else:
            # Mock: 简单关键词匹配
            results = []
            query_lower = query.lower()
            for doc in self._mock_store:
                if query_lower in doc["content"].lower():
                    results.append(doc)
                if len(results) >= top_k:
                    break
            return results

    def get_stats(self) -> dict:
        """获取向量库统计"""
        if self._available:
            try:
                count = self._collection.count()
                return {"available": True, "documents": count}
            except Exception:
                return {"available": True, "documents": 0}
        return {"available": False, "documents": len(self._mock_store)}
