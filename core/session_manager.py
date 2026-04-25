"""
🌌 CQA-Godhead V4.0 — 会话管理器 (Session Manager)

融合 hermes-agent 的 SQLite 会话存储架构：
  - WAL 模式并发存储
  - FTS5 全文检索
  - 会话生命周期管理
  - 消息历史追踪
  - 使用统计与洞察分析

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import json
import logging
import os
import sqlite3
import threading
import time
import random
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import Counter, defaultdict

logger = logging.getLogger("CQA-Godhead.SessionManager")


# ========================================================================
# Schema
# ========================================================================

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    source TEXT NOT NULL,
    user_id TEXT,
    model TEXT,
    system_prompt TEXT,
    parent_session_id TEXT,
    started_at REAL NOT NULL,
    ended_at REAL,
    end_reason TEXT,
    message_count INTEGER DEFAULT 0,
    tool_call_count INTEGER DEFAULT 0,
    input_tokens INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    estimated_cost_usd REAL DEFAULT 0,
    title TEXT,
    training_goal TEXT,
    consciousness_cycle INTEGER DEFAULT 0,
    FOREIGN KEY (parent_session_id) REFERENCES sessions(id)
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL REFERENCES sessions(id),
    role TEXT NOT NULL,
    content TEXT,
    tool_name TEXT,
    tool_calls TEXT,
    timestamp REAL NOT NULL,
    token_count INTEGER,
    metadata TEXT
);

CREATE TABLE IF NOT EXISTS growth_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    event_type TEXT NOT NULL,
    domain TEXT,
    description TEXT,
    before_score REAL,
    after_score REAL,
    metadata TEXT
);

CREATE INDEX IF NOT EXISTS idx_sessions_source ON sessions(source);
CREATE INDEX IF NOT EXISTS idx_sessions_started ON sessions(started_at DESC);
CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_growth_log_type ON growth_log(event_type, timestamp);
"""

FTS_SQL = """
CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(
    content,
    content=messages,
    content_rowid=id
);

CREATE TRIGGER IF NOT EXISTS messages_fts_insert AFTER INSERT ON messages BEGIN
    INSERT INTO messages_fts(rowid, content) VALUES (new.id, new.content);
END;

CREATE TRIGGER IF NOT EXISTS messages_fts_delete AFTER DELETE ON messages BEGIN
    INSERT INTO messages_fts(messages_fts, rowid, content) VALUES('delete', old.id, old.content);
END;
"""


# ========================================================================
# Session Manager
# ========================================================================

class SessionManager:
    """
    SQLite 会话管理器

    融合 hermes-agent 的 SessionDB 设计：
    - WAL 模式并发安全
    - FTS5 全文检索
    - 应用层重试 + 随机抖动（防写入竞争）
    - 成长日志追踪

    使用方式:
        manager = SessionManager("./data/state.db")
        sid = manager.create_session("cli", model="gpt-4o")
        manager.add_message(sid, "user", "你好")
        results = manager.search_messages("你好")
    """

    _WRITE_MAX_RETRIES = 10
    _WRITE_RETRY_MIN_S = 0.020
    _WRITE_RETRY_MAX_S = 0.150

    def __init__(self, db_path: str = "./data/state.db", fts_enabled: bool = True):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.fts_enabled = fts_enabled

        self._lock = threading.Lock()
        self._conn = sqlite3.connect(
            str(self.db_path),
            check_same_thread=False,
            timeout=1.0,
            isolation_level=None,
        )
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")

        self._init_schema()
        logger.info(f"会话管理器就绪 | 路径: {self.db_path} | FTS: {fts_enabled}")

    # ── Write helper ──

    def _execute_write(self, fn):
        """带抖动重试的写入事务"""
        last_err = None
        for attempt in range(self._WRITE_MAX_RETRIES):
            try:
                with self._lock:
                    self._conn.execute("BEGIN IMMEDIATE")
                    try:
                        result = fn(self._conn)
                        self._conn.commit()
                        return result
                    except BaseException:
                        try:
                            self._conn.rollback()
                        except Exception:
                            pass
                        raise
            except sqlite3.OperationalError as exc:
                err_msg = str(exc).lower()
                if "locked" in err_msg or "busy" in err_msg:
                    last_err = exc
                    if attempt < self._WRITE_MAX_RETRIES - 1:
                        time.sleep(random.uniform(self._WRITE_RETRY_MIN_S, self._WRITE_RETRY_MAX_S))
                        continue
                raise
        raise last_err or sqlite3.OperationalError("database locked after max retries")

    def _init_schema(self):
        """创建表和 FTS"""
        cursor = self._conn.cursor()
        cursor.executescript(SCHEMA_SQL)

        cursor.execute("SELECT version FROM schema_version LIMIT 1")
        row = cursor.fetchone()
        if row is None:
            cursor.execute("INSERT INTO schema_version (version) VALUES (?)", (1,))

        if self.fts_enabled:
            try:
                cursor.execute("SELECT * FROM messages_fts LIMIT 0")
            except sqlite3.OperationalError:
                cursor.executescript(FTS_SQL)

        self._conn.commit()

    def close(self):
        """关闭连接"""
        with self._lock:
            if self._conn:
                try:
                    self._conn.execute("PRAGMA wal_checkpoint(PASSIVE)")
                except Exception:
                    pass
                self._conn.close()
                self._conn = None

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    # ── Session lifecycle ──

    def create_session(self, source: str, model: str = None,
                       user_id: str = None, training_goal: str = None) -> str:
        """创建新会话"""
        import hashlib
        session_id = hashlib.sha256(
            f"{source}_{time.time()}_{random.random()}".encode()
        ).hexdigest()[:16]

        def _do(conn):
            conn.execute(
                """INSERT INTO sessions (id, source, user_id, model, started_at, training_goal)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (session_id, source, user_id, model, time.time(), training_goal),
            )
        self._execute_write(_do)
        logger.info(f"创建会话 | {session_id[:8]}... | 来源: {source}")
        return session_id

    def end_session(self, session_id: str, reason: str = "completed"):
        """结束会话"""
        def _do(conn):
            conn.execute(
                "UPDATE sessions SET ended_at = ?, end_reason = ? WHERE id = ?",
                (time.time(), reason, session_id),
            )
        self._execute_write(_do)

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """获取会话详情"""
        with self._lock:
            cursor = self._conn.execute(
                "SELECT * FROM sessions WHERE id = ?", (session_id,)
            )
            row = cursor.fetchone()
        return dict(row) if row else None

    def list_sessions(self, source: str = None, limit: int = 20,
                      offset: int = 0) -> List[Dict[str, Any]]:
        """列出会话"""
        with self._lock:
            if source:
                cursor = self._conn.execute(
                    """SELECT id, source, model, title, started_at, ended_at,
                       message_count, training_goal, consciousness_cycle
                       FROM sessions WHERE source = ?
                       ORDER BY started_at DESC LIMIT ? OFFSET ?""",
                    (source, limit, offset),
                )
            else:
                cursor = self._conn.execute(
                    """SELECT id, source, model, title, started_at, ended_at,
                       message_count, training_goal, consciousness_cycle
                       FROM sessions ORDER BY started_at DESC LIMIT ? OFFSET ?""",
                    (limit, offset),
                )
            return [dict(row) for row in cursor.fetchall()]

    def set_session_title(self, session_id: str, title: str):
        """设置会话标题"""
        def _do(conn):
            conn.execute(
                "UPDATE sessions SET title = ? WHERE id = ?",
                (title, session_id),
            )
        self._execute_write(_do)

    # ── Messages ──

    def add_message(self, session_id: str, role: str, content: str,
                    tool_name: str = None, tool_calls: str = None,
                    token_count: int = None, metadata: dict = None):
        """添加消息"""
        def _do(conn):
            conn.execute(
                """INSERT INTO messages (session_id, role, content, tool_name,
                   tool_calls, timestamp, token_count, metadata)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (session_id, role, content, tool_name, tool_calls,
                 time.time(), token_count,
                 json.dumps(metadata, ensure_ascii=False) if metadata else None),
            )
            conn.execute(
                "UPDATE sessions SET message_count = message_count + 1 WHERE id = ?",
                (session_id,),
            )
        self._execute_write(_do)

    def get_messages(self, session_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """获取会话消息"""
        with self._lock:
            cursor = self._conn.execute(
                """SELECT role, content, tool_name, timestamp, token_count
                   FROM messages WHERE session_id = ?
                   ORDER BY timestamp ASC LIMIT ?""",
                (session_id, limit),
            )
            return [dict(row) for row in cursor.fetchall()]

    # ── Search ──

    def search_messages(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """全文检索消息"""
        if not self.fts_enabled:
            return []
        with self._lock:
            try:
                cursor = self._conn.execute(
                    """SELECT m.session_id, m.role, m.content, m.timestamp,
                       snippet(messages_fts, 0, '>>>', '<<<', '...', 32) as snippet
                       FROM messages_fts
                       JOIN messages m ON messages_fts.rowid = m.id
                       WHERE messages_fts MATCH ?
                       ORDER BY rank LIMIT ?""",
                    (query, limit),
                )
                return [dict(row) for row in cursor.fetchall()]
            except sqlite3.OperationalError:
                return []

    # ── Growth Log ──

    def log_growth(self, event_type: str, domain: str = "",
                   description: str = "", before_score: float = 0,
                   after_score: float = 0, metadata: dict = None):
        """记录成长事件"""
        def _do(conn):
            conn.execute(
                """INSERT INTO growth_log (timestamp, event_type, domain,
                   description, before_score, after_score, metadata)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (time.time(), event_type, domain, description,
                 before_score, after_score,
                 json.dumps(metadata, ensure_ascii=False) if metadata else None),
            )
        self._execute_write(_do)
        logger.info(f"成长记录 | {event_type} | {domain} | {before_score:.1f} → {after_score:.1f}")

    def get_growth_history(self, event_type: str = None,
                           limit: int = 50) -> List[Dict[str, Any]]:
        """获取成长历史"""
        with self._lock:
            if event_type:
                cursor = self._conn.execute(
                    """SELECT * FROM growth_log WHERE event_type = ?
                       ORDER BY timestamp DESC LIMIT ?""",
                    (event_type, limit),
                )
            else:
                cursor = self._conn.execute(
                    "SELECT * FROM growth_log ORDER BY timestamp DESC LIMIT ?",
                    (limit,),
                )
            return [dict(row) for row in cursor.fetchall()]

    # ── Insights ──

    def get_insights(self, days: int = 30) -> Dict[str, Any]:
        """生成使用洞察报告"""
        cutoff = time.time() - (days * 86400)

        with self._lock:
            # 会话统计
            cursor = self._conn.execute(
                "SELECT COUNT(*) as total, SUM(message_count) as msgs, "
                "SUM(input_tokens) as inp, SUM(output_tokens) as out, "
                "SUM(estimated_cost_usd) as cost "
                "FROM sessions WHERE started_at >= ?",
                (cutoff,),
            )
            overview = dict(cursor.fetchone())

            # 来源分布
            cursor = self._conn.execute(
                "SELECT source, COUNT(*) as count FROM sessions "
                "WHERE started_at >= ? GROUP BY source ORDER BY count DESC",
                (cutoff,),
            )
            sources = [dict(row) for row in cursor.fetchall()]

            # 成长统计
            cursor = self._conn.execute(
                "SELECT event_type, COUNT(*) as count FROM growth_log "
                "WHERE timestamp >= ? GROUP BY event_type ORDER BY count DESC",
                (cutoff,),
            )
            growth = [dict(row) for row in cursor.fetchall()]

        return {
            "days": days,
            "overview": {
                "total_sessions": overview.get("total") or 0,
                "total_messages": overview.get("msgs") or 0,
                "total_input_tokens": overview.get("inp") or 0,
                "total_output_tokens": overview.get("out") or 0,
                "estimated_cost": overview.get("cost") or 0,
            },
            "sources": sources,
            "growth_events": growth,
        }

    def get_stats(self) -> dict:
        """获取管理器统计"""
        with self._lock:
            cursor = self._conn.execute("SELECT COUNT(*) as total FROM sessions")
            total = cursor.fetchone()["total"]
            cursor = self._conn.execute("SELECT COUNT(*) as total FROM messages")
            msg_total = cursor.fetchone()["total"]
            cursor = self._conn.execute("SELECT COUNT(*) as total FROM growth_log")
            growth_total = cursor.fetchone()["total"]
        return {
            "total_sessions": total,
            "total_messages": msg_total,
            "total_growth_events": growth_total,
            "db_path": str(self.db_path),
            "fts_enabled": self.fts_enabled,
        }


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    manager = SessionManager("./test_data/state.db")

    sid = manager.create_session("cli", model="gpt-4o", training_goal="掌握量子计算")
    manager.add_message(sid, "user", "什么是量子纠缠?")
    manager.add_message(sid, "assistant", "量子纠缠是量子力学中的一种现象...")
    manager.log_growth("learning", "quantum", "学习量子纠缠概念", 0, 3.5)
    manager.end_session(sid)

    print(f"会话: {manager.get_session(sid)}")
    print(f"消息: {manager.get_messages(sid)}")
    print(f"搜索: {manager.search_messages('量子')}")
    print(f"统计: {json.dumps(manager.get_stats(), indent=2, ensure_ascii=False)}")

    manager.close()
    import shutil
    shutil.rmtree("./test_data", ignore_errors=True)
