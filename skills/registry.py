"""
🌌 CQA-Godhead — 技能注册表 (Skill Registry)

技能生命周期管理：注册、发现、执行、进化、版本追踪。
借鉴 hermes-agent 的 /skills 系统 + 太虚藏经阁的动态注册。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import logging
import inspect
import json
import os
from typing import Dict, Callable, Any, Optional, List
from datetime import datetime

from .skill_meta import SkillMeta

logger = logging.getLogger("CQA-Godhead.Registry")


class SkillRegistry:
    """
    技能注册表

    功能:
    - 动态注册 Python 函数为技能
    - 从目录批量加载技能
    - 技能发现 (关键词搜索)
    - 技能执行 (带指标追踪)
    - SKILL.md 导出
    """

    def __init__(self):
        self._skills: Dict[str, SkillMeta] = {}
        self._callables: Dict[str, Callable] = {}
        logger.info("技能注册表初始化完成。")

    # ─── 注册 ──────────────────────────────────────────────

    def register(self, func: Callable,
                 name: Optional[str] = None,
                 domain: str = "general",
                 tags: Optional[List[str]] = None) -> SkillMeta:
        """
        注册一个 Python 函数为技能。

        Args:
            func: 可调用的 Python 函数
            name: 技能名称 (默认使用函数名)
            domain: 所属域
            tags: 标签列表

        Returns:
            SkillMeta 元数据
        """
        skill_name = name or func.__name__
        skill_id = skill_name

        # 解析函数签名
        sig = inspect.signature(func)
        params = {}
        for pname, param in sig.parameters.items():
            ptype = "any"
            if param.annotation != inspect.Parameter.empty:
                ptype = getattr(param.annotation, "__name__", str(param.annotation))
            params[pname] = {
                "type": ptype,
                "default": str(param.default) if param.default != inspect.Parameter.empty else None,
            }

        # 解析 docstring
        description = inspect.getdoc(func) or f"技能: {skill_name}"

        meta = SkillMeta(
            skill_id=skill_id,
            name=skill_name,
            description=description,
            callable_name=func.__name__,
            parameters=params,
            domain=domain,
            tags=tags or [],
        )

        self._skills[skill_id] = meta
        self._callables[skill_id] = func

        logger.info(f"📜 注册技能: {skill_name}() → {description[:60]}...")
        return meta

    def unregister(self, skill_id: str) -> bool:
        """注销技能"""
        if skill_id in self._skills:
            del self._skills[skill_id]
            del self._callables[skill_id]
            logger.info(f"🗑️ 注销技能: {skill_id}")
            return True
        return False

    # ─── 发现 ──────────────────────────────────────────────

    def discover(self, query: str = "",
                 domain: Optional[str] = None,
                 tags: Optional[List[str]] = None) -> List[SkillMeta]:
        """
        搜索技能。

        Args:
            query: 关键词搜索
            domain: 过滤域
            tags: 过滤标签

        Returns:
            匹配的 SkillMeta 列表
        """
        results = []
        query_lower = query.lower()

        for sid, meta in self._skills.items():
            # 域过滤
            if domain and meta.domain != domain:
                continue
            # 标签过滤
            if tags and not any(t in meta.tags for t in tags):
                continue
            # 关键词搜索
            if query_lower:
                searchable = f"{meta.name} {meta.description} {' '.join(meta.tags)}".lower()
                if query_lower not in searchable:
                    continue
            results.append(meta)

        return results

    # ─── 执行 ──────────────────────────────────────────────

    def execute(self, skill_id: str, **kwargs) -> Any:
        """
        执行技能。

        Args:
            skill_id: 技能 ID
            **kwargs: 参数

        Returns:
            执行结果

        Raises:
            KeyError: 技能不存在
        """
        if skill_id not in self._callables:
            raise KeyError(f"技能不存在: {skill_id}")

        func = self._callables[skill_id]
        meta = self._skills[skill_id]

        logger.info(f"⚡ 执行技能: {skill_id}({kwargs})")
        meta.applied_count += 1
        meta.updated_at = datetime.now().isoformat()

        try:
            result = func(**kwargs)
            meta.success_rate = (
                (meta.success_rate * (meta.applied_count - 1) + 1.0)
                / meta.applied_count
            )
            logger.info(f"✅ 技能执行成功: {skill_id}")
            return result
        except Exception as e:
            meta.success_rate = (
                meta.success_rate * (meta.applied_count - 1)
            ) / meta.applied_count
            logger.error(f"❌ 技能执行失败: {skill_id} → {e}")
            raise

    # ─── 导出 ──────────────────────────────────────────────

    def export_skill_md(self, skill_id: str) -> str:
        """导出技能的 SKILL.md"""
        if skill_id not in self._skills:
            return ""
        return self._skills[skill_id].to_skill_md()

    def get_all_schemas(self) -> List[dict]:
        """获取所有技能的 OpenAI function calling schema"""
        schemas = []
        for sid, meta in self._skills.items():
            properties = {}
            required = []
            for pname, pinfo in meta.parameters.items():
                ptype = pinfo.get("type", "string") if isinstance(pinfo, dict) else "string"
                type_map = {"str": "string", "int": "integer", "float": "number", "bool": "boolean"}
                json_type = type_map.get(ptype, "string")
                properties[pname] = {"type": json_type}
                if isinstance(pinfo, dict) and pinfo.get("default") is None:
                    required.append(pname)

            schemas.append({
                "type": "function",
                "function": {
                    "name": meta.skill_id,
                    "description": meta.description,
                    "parameters": {
                        "type": "object",
                        "properties": properties,
                        "required": required,
                    }
                }
            })
        return schemas

    # ─── 统计 ──────────────────────────────────────────────

    def get_skill_names(self) -> List[str]:
        return list(self._skills.keys())

    def get_stats(self) -> dict:
        return {
            "total_skills": len(self._skills),
            "domains": list(set(m.domain for m in self._skills.values())),
            "skills": {
                sid: {
                    "name": m.name,
                    "domain": m.domain,
                    "applied": m.applied_count,
                    "success_rate": round(m.success_rate, 2),
                }
                for sid, m in self._skills.items()
            }
        }
