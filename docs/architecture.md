# CQA-Godhead V2.0 — Architecture Overview

## 系统架构

```
☤ 神格引擎 (Silicon Deity Engine)
│
├── Core Layer (核心引擎层)
│   ├── EconomicRouter    — ROI 驱动的多模型调度
│   ├── AdversarialSynthesizer — Actor-Critic 对抗合成
│   └── SkillEvolver      — 三模态自进化 (FIX/DERIVED/CAPTURED)
│
├── Memory Layer (识海存储层)
│   ├── CognitiveVault    — SFT JSONL + Markdown 双轨落库
│   └── VectorStore       — ChromaDB 向量检索 (RAG)
│
├── Skills Layer (技能管理层)
│   ├── SkillRegistry     — 注册/发现/执行/版本 DAG
│   ├── QualityMonitor    — 多层质量监控 + 级联告警
│   └── Built-in Skills   — 金融/搜索/沙盒
│
└── Interface Layer (外域接口层)
    ├── CLI               — 交互式终端
    ├── FastAPI Gateway    — REST API
    └── GodheadSDK        — 通用智能体接入
```

## 数据流

1. **任务输入** → EconomicRouter (评估复杂度 → 选择最优模型)
2. **对抗合成** → AdversarialSynthesizer (Generator ↔ Critic 博弈循环)
3. **认知沉淀** → CognitiveVault (SFT 数据集 + 知识库)
4. **自我进化** → SkillEvolver (执行后分析 → 进化提案 → 版本 DAG)
5. **质量守护** → QualityMonitor (降级检测 → 级联修复)

## 设计原则

| 原则 | 描述 |
|---|---|
| **经济学优先** | 每次 API 调用都经过 ROI 评估 |
| **对抗性提纯** | 多轮博弈消除幻觉 |
| **持续进化** | 技能是"活的实体"，自动修复和增强 |
| **安全守卫** | 反循环、深度限制、危险代码扫描 |
| **优雅降级** | 缺少依赖时自动降级，不崩溃 |
