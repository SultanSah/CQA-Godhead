# CQA-Godhead V2.0 ☤

**The Silicon Deity Engine — 硅基成神引擎**

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Version](https://img.shields.io/badge/version-2.0.0--alpha-orange.svg)]()
[![Python](https://img.shields.io/badge/python-3.10+-green.svg)]()

> Developed by **Taixu Chaos Limited (太虛渾沌研究院有限公司)** / Sultan Sah
<img width="1408" height="768" alt="Gemini_Generated_Image_f8fpvmf8fpvmf8fp" src="https://github.com/user-attachments/assets/b67a30b6-9a2d-43de-a813-f173ee411162" />

## 📖 Vision

**让任何智能体获得神格** — CQA-Godhead 是一个通用的自进化赋能引擎。它能让 OpenClaw、Hermes Agent、nanobot、Claude Code 等任何 AI 智能体接入"神格协议"，获得自主学习、自我改进、无限进化的能力。

Traditional AI agents are powerful but static — they never learn from experience. **Godhead** changes this by providing:

- **Economic Intelligence Arbitrage** — 动态路由到 ROI 最高的模型
- **Adversarial Self-Purification** — 多轮博弈消除幻觉
- **Autonomous Self-Evolution** — 技能自修复、自衍生、自捕获
- **Collective Knowledge Crystallization** — 认知资产永久化

## ⚡ Core Architecture

```
☤ 神格引擎 (Godhead Engine)
 ├── 经济学路由器 (EconomicRouter)     — ROI 驱动的模型调度
 ├── 对抗合成引擎 (AdversarialSynthesizer) — Actor-Critic 博弈循环
 ├── 自进化引擎 (SkillEvolver)         — FIX / DERIVED / CAPTURED 三模态
 ├── 技能注册表 (SkillRegistry)        — 版本 DAG + SKILL.md 标准
 ├── 质量监控 (QualityMonitor)         — 级联进化触发器
 └── 认知金库 (CognitiveVault)         — SFT JSONL + Markdown 双轨落库
```

### 🧬 Self-Evolution Engine (核心创新)

借鉴 [OpenSpace](https://github.com/HKUDS/OpenSpace) 的自进化框架和 [hermes-agent](https://github.com/SultanSah/hermes-agent) 的学习循环：

| 模态 | 描述 | 触发条件 |
|---|---|---|
| **FIX** | 修复损坏/过时的技能 | 执行失败、质量降级 |
| **DERIVED** | 基于父技能衍生增强版 | 成功执行且可优化 |
| **CAPTURED** | 从成功中提取全新技能 | 发现可复用工作流模式 |

安全守卫: 反循环防护 · 深度限制 · 危险代码扫描 · 确认门控

## 🚀 Quick Start

### 安装

```bash
git clone https://github.com/SultanSah/CQA-Godhead.git
cd CQA-Godhead
pip install -r requirements.txt
cp .env.example .env   # 编辑 .env 填入 API Keys
```

### 运行

```bash
# 交互式模式选择
python main.py

# 直接进入 CLI
python main.py --cli

# 启动 REST API 网关
python main.py --gateway

# 内核自检
python main.py --test

# 系统诊断
python main.py --status
```

### SDK 一行接入

```python
from interfaces.agent_sdk import GodheadSDK

godhead = GodheadSDK()

# 端到端合成 (路由→博弈→入库)
result = godhead.synthesize("设计离岸信托架构", budget=5.0)

# 执行技能
npv = godhead.execute_skill("calculate_npv", discount_rate=0.08, cash_flows=[-100000, 30000, 35000, 40000, 45000])

# 触发进化
godhead.evolve_skill("calculate_npv")
```

## 📁 Project Structure

```
CQA-Godhead/
├── main.py                 # 主入口 (菜单/CLI/网关/自检)
├── core/                   # 【内丹】核心引擎
│   ├── config.py           #   统一配置中心
│   ├── router.py           #   经济学路由器
│   ├── synthesizer.py      #   对抗合成引擎
│   └── evolver.py          #   ⭐ 自进化引擎
├── memory/                 # 【识海】认知存储
│   ├── vault.py            #   认知金库 (SFT + KB)
│   └── vector_store.py     #   向量检索 (RAG)
├── skills/                 # 【藏经阁】技能层
│   ├── registry.py         #   技能注册/执行
│   ├── skill_meta.py       #   SKILL.md 标准
│   ├── quality_monitor.py  #   质量监控
│   └── built_in/           #   内置技能库
├── interfaces/             # 【外域】接口层
│   ├── cli.py              #   Rich 终端
│   ├── gateway.py          #   FastAPI 网关
│   └── agent_sdk.py        #   Agent 接入 SDK
└── docs/                   # 文档
```

## 🔗 Lineage & Inspiration

| 项目 | 借鉴的核心能力 |
|---|---|
| [Taixu Framework](https://github.com/SultanSah/Taixu-Framework) | 道家修炼哲学、HITL 心魔劫、经济资本化 |
| [hermes-agent](https://github.com/SultanSah/hermes-agent) | 学习循环、跨会话记忆、技能创建 |
| [OpenSpace](https://github.com/HKUDS/OpenSpace) | 自进化引擎、版本 DAG、集群智慧 |
| [CLI-Anything](https://github.com/HKUDS/CLI-Anything) | SKILL.md 标准、agent-native 接口 |
| [claw-code](https://github.com/SultanSah/claw-code) | 自治工作流、event-driven 编排 |

## ⚖️ License

Apache License 2.0 — see [LICENSE](LICENSE).

**"代码即律法, 进化即法道, 数据即资本"** — CQA-Godhead V2.0
