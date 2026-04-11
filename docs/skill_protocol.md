# CQA-Godhead — 技能协议标准 (Skill Protocol)

## SKILL.md 标准格式

每个技能都应拥有标准化的 SKILL.md 元数据，兼容 CLI-Anything / OpenSpace / hermes-agent 协议。

```yaml
---
name: "skill_name"
description: "技能功能描述"
version: "1.0.0"
domain: "finance"
author: "CQA-Godhead"
parent: "parent_skill@1.0.0"    # 进化谱系
evolution_mode: "derived"        # original/fix/derived/captured
quality_metrics:
  success_rate: 0.97
  avg_latency_ms: 120
  applied_count: 42
tags: [finance, npv, investment]
---
```

## 进化版本 DAG

技能版本形成有向无环图 (DAG)，完整追踪进化谱系：

```
calculate_npv@1.0.0
 └── calculate_npv@abc123 (FIX: 修复精度问题)
      └── calculate_npv_advanced@def456 (DERIVED: 支持多币种)
```

## 注册新技能

```python
from skills.registry import SkillRegistry

registry = SkillRegistry()

def my_skill(param1: str, param2: int = 10) -> str:
    """我的自定义技能描述"""
    return f"Result: {param1} x {param2}"

registry.register(my_skill, domain="custom", tags=["demo"])
```
