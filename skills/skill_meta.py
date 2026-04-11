"""
🌌 CQA-Godhead — 技能元数据 (Skill Meta)

定义技能的标准元数据格式，兼容 SKILL.md 标准 (CLI-Anything 协议)。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from datetime import datetime


@dataclass
class SkillMeta:
    """
    技能元数据

    每个技能拥有标准化的元信息，可序列化为 SKILL.md。
    兼容 CLI-Anything / OpenSpace / hermes-agent 的技能协议。
    """
    skill_id: str                      # 唯一标识
    name: str                          # 人类可读名称
    description: str                   # 功能描述
    version: str = "1.0.0"             # 语义版本
    author: str = "CQA-Godhead"        # 作者/来源
    domain: str = "general"            # 所属域

    # 函数注册
    callable_name: str = ""            # Python 可调用函数名
    parameters: Dict[str, Any] = field(default_factory=dict)  # 参数 schema
    return_type: str = "str"           # 返回类型

    # 进化谱系
    parent_id: Optional[str] = None    # 父技能 ID
    evolution_mode: str = "original"   # original/fix/derived/captured
    evolution_depth: int = 0           # 进化深度

    # 质量指标
    quality_score: float = 0.0         # 质量评分 (0-10)
    success_rate: float = 0.0          # 成功率
    applied_count: int = 0             # 使用次数
    avg_latency_ms: float = 0.0        # 平均延迟

    # 时间戳
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    # 标签
    tags: List[str] = field(default_factory=list)

    def to_skill_md(self) -> str:
        """
        序列化为 SKILL.md 格式 (兼容 CLI-Anything / OpenSpace)

        Returns:
            SKILL.md 内容字符串
        """
        md = f"---\n"
        md += f"name: \"{self.name}\"\n"
        md += f"description: \"{self.description}\"\n"
        md += f"version: \"{self.version}\"\n"
        md += f"domain: \"{self.domain}\"\n"
        md += f"author: \"{self.author}\"\n"
        if self.parent_id:
            md += f"parent: \"{self.parent_id}\"\n"
        md += f"evolution_mode: \"{self.evolution_mode}\"\n"
        md += f"quality_metrics:\n"
        md += f"  success_rate: {self.success_rate}\n"
        md += f"  avg_latency_ms: {self.avg_latency_ms}\n"
        md += f"  applied_count: {self.applied_count}\n"
        if self.tags:
            md += f"tags: [{', '.join(self.tags)}]\n"
        md += f"---\n\n"
        md += f"# {self.name}\n\n"
        md += f"{self.description}\n\n"

        if self.parameters:
            md += "## Parameters\n\n"
            for pname, pinfo in self.parameters.items():
                ptype = pinfo.get("type", "any") if isinstance(pinfo, dict) else str(pinfo)
                pdesc = pinfo.get("description", "") if isinstance(pinfo, dict) else ""
                md += f"- `{pname}` ({ptype}): {pdesc}\n"
            md += "\n"

        md += f"## Usage\n\n"
        md += f"```python\nfrom skills.registry import SkillRegistry\n"
        md += f"registry = SkillRegistry()\n"
        md += f"result = registry.execute(\"{self.skill_id}\", ...)\n```\n"

        return md

    def to_dict(self) -> dict:
        """序列化为字典"""
        return {
            "skill_id": self.skill_id,
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "domain": self.domain,
            "callable": self.callable_name,
            "parent": self.parent_id,
            "evolution_mode": self.evolution_mode,
            "evolution_depth": self.evolution_depth,
            "quality_score": self.quality_score,
            "success_rate": self.success_rate,
            "applied_count": self.applied_count,
            "tags": self.tags,
        }
