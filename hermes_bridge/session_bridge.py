"""
🌌 CQA-Godhead V4.0 — 会话桥接 (Session Bridge)

桥接 hermes-agent 的 SessionDB (WAL + FTS5) 到 Godhead 会话管理。
替代原有的简易 SQLite 实现，保持 Godhead API 接口不变。

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import time
from typing import Dict, List, Any, Optional
from pathlib import Path

logger = logging.getLogger("CQA-Godhead.SessionBridge")


class HermesSessionBridge:
    """
    桥接 hermes SessionDB 到 Godhead 会话管理

    如果 hermes 不可用，降级到本地简易存储。
    """

    def __init__(self, db_path: str = None):
        self._hermes_db = None
        self._available = False
        self._fallback_sessions: Dict[str, Dict] = {}
        self._fallback_messages: Dict[str, List] = {}

        self._init_hermes_db(db_path)

    def _init_hermes_db(self, db_path: str = None):
        """初始化 hermes SessionDB"""
        try:
            from hermes_bridge import is_hermes_available
            if not is_hermes_available():
                logger.info("Hermes 不可用, 会话桥接降级")
                return

            from hermes_state import SessionDB
            if db_path:
                self._hermes_db = SessionDB(db_path=Path(db_path))
            else:
                self._hermes_db = SessionDB()

            self._available = True
            logger.info("✅ 会话桥接初始化成功 (Hermes SessionDB)")

        except Exception as e:
            logger.warning(f"会话桥接初始化失败, 使用降级模式: {e}")

    def is_available(self) -> bool:
        return self._available

    # ─── 会话生命周期 ─────────────────────────────────

    def create_session(self, source: str, **kwargs) -> str:
        """创建会话"""
        import uuid
        session_id = str(uuid.uuid4())[:12]

        if self._hermes_db:
            try:
                self._hermes_db.create_session(
                    session_id=session_id,
                    source=source,
                    model=kwargs.get("model"),
                    user_id=kwargs.get("user_id"),
                )
                return session_id
            except Exception as e:
                logger.error(f"Hermes 创建会话失败: {e}")

        # 降级
        self._fallback_sessions[session_id] = {
            "id": session_id,
            "source": source,
            "started_at": time.time(),
            **kwargs,
        }
        self._fallback_messages[session_id] = []
        return session_id

    def end_session(self, session_id: str, reason: str = "completed"):
        """结束会话"""
        if self._hermes_db:
            try:
                self._hermes_db.end_session(session_id, reason)
                return
            except Exception:
                pass
        if session_id in self._fallback_sessions:
            self._fallback_sessions[session_id]["ended_at"] = time.time()
            self._fallback_sessions[session_id]["end_reason"] = reason

    def add_message(self, session_id: str, role: str, content: str):
        """添加消息"""
        if self._hermes_db:
            try:
                self._hermes_db.add_message(
                    session_id=session_id,
                    role=role,
                    content=content,
                    timestamp=time.time(),
                )
                return
            except Exception:
                pass
        if session_id not in self._fallback_messages:
            self._fallback_messages[session_id] = []
        self._fallback_messages[session_id].append({
            "role": role,
            "content": content,
            "timestamp": time.time(),
        })

    def get_messages(self, session_id: str) -> List[Dict]:
        """获取会话消息"""
        if self._hermes_db:
            try:
                messages = self._hermes_db.get_messages(session_id)
                return [dict(m) for m in messages] if messages else []
            except Exception:
                pass
        return self._fallback_messages.get(session_id, [])

    def search_messages(self, query: str, limit: int = 20) -> List[Dict]:
        """全文检索消息"""
        if self._hermes_db:
            try:
                results = self._hermes_db.search_messages(query, limit=limit)
                return [dict(r) for r in results] if results else []
            except Exception:
                pass

        # 降级: 简单文本匹配
        results = []
        query_lower = query.lower()
        for sid, msgs in self._fallback_messages.items():
            for msg in msgs:
                content = msg.get("content", "")
                if query_lower in content.lower():
                    results.append({**msg, "session_id": sid})
                    if len(results) >= limit:
                        return results
        return results

    def set_session_title(self, session_id: str, title: str):
        """设置会话标题"""
        if self._hermes_db:
            try:
                self._hermes_db.set_session_title(session_id, title)
                return
            except Exception:
                pass
        if session_id in self._fallback_sessions:
            self._fallback_sessions[session_id]["title"] = title

    def list_sessions(self, source: str = None, limit: int = 20) -> List[Dict]:
        """列出会话"""
        if self._hermes_db:
            try:
                sessions = self._hermes_db.list_sessions_rich(
                    source=source, limit=limit
                )
                return [dict(s) for s in sessions] if sessions else []
            except Exception:
                pass

        # 降级
        sessions = list(self._fallback_sessions.values())
        if source:
            sessions = [s for s in sessions if s.get("source") == source]
        return sessions[:limit]

    # ─── Godhead 特有接口 ─────────────────────────────

    def get_insights(self, days: int = 7) -> Dict[str, Any]:
        """会话洞察分析"""
        sessions = self.list_sessions(limit=100)
        cutoff = time.time() - (days * 86400)
        recent = [s for s in sessions if s.get("started_at", 0) > cutoff]

        return {
            "total_sessions": len(sessions),
            "recent_sessions": len(recent),
            "sources": list(set(s.get("source", "unknown") for s in recent)),
            "period_days": days,
        }

    def get_growth_history(self, limit: int = 20) -> List[Dict]:
        """获取成长历史 (从 consciousness 标签的会话中提取)"""
        sessions = self.list_sessions(source="consciousness", limit=limit)
        return sessions

    def log_growth(self, event_type: str, domain: str = "",
                   description: str = "", before_score: float = 0,
                   after_score: float = 0, metadata: dict = None):
        """记录成长事件"""
        growth_session_id = self.create_session(source="growth_log")
        self.add_message(growth_session_id, "system", json.dumps({
            "event_type": event_type,
            "domain": domain,
            "description": description,
            "before_score": before_score,
            "after_score": after_score,
            "metadata": metadata or {},
            "timestamp": time.time(),
        }, ensure_ascii=False))
        self.end_session(growth_session_id, "logged")

    def get_stats(self) -> dict:
        """获取统计"""
        sessions = self.list_sessions(limit=1000)
        return {
            "backend": "hermes_session_db" if self._available else "fallback",
            "total_sessions": len(sessions),
            "fts_available": self._available,
        }

    def close(self):
        """关闭连接"""
        if self._hermes_db:
            try:
                self._hermes_db.close()
            except Exception:
                pass


# 需要 json
import json
