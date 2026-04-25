# CQA-Godhead

CQA-Godhead 是一个本地优先的自治智能体运行时。当前版本已经将原始 CQA-Godhead 编排模型与内嵌的 `hermes-agent` 执行和通信栈融合为统一项目。

[English README](README.md)

## 项目特点

- `vendor/hermes-agent` 内嵌 Hermes 运行时
- 统一的 Web 管理台、REST 网关和平台网关
- 受治理约束的高自治运行模式
- 通过 Web 管理台完成最后部署激活
- 自动生成本地 Hermes Home 与 Webhook 路由基线

## 快速开始

```powershell
cd CQA-Godhead
pip install -r requirements.txt
# 可选：安装消息平台扩展依赖
pip install -r requirements-comm.txt
python main.py --stack
```

默认访问地址：

- Web 管理台：[http://127.0.0.1:8080/](http://127.0.0.1:8080/)
- REST 网关：[http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- 平台网关健康检查：[http://127.0.0.1:8644/health](http://127.0.0.1:8644/health)

## 主要目录

```text
core/            核心运行时与自治控制
hermes_bridge/   Hermes 融合桥接层
interfaces/      Web / REST / CLI / Bot / SDK 入口
memory/          知识沉淀与存储
skills/          技能系统
tests/           测试
docs/            文档
vendor/          内嵌第三方代码
data/            本地运行状态目录
output/          本地输出目录
scripts/         开发辅助脚本
```

## 文档

- [文档索引](docs/README.md)
- [Hermes 集成说明](docs/hermes_integration.md)
- [架构总览](docs/architecture.md)
- [项目白皮书](CQA-Godhead项目白皮书.txt)
- [仓库结构说明](仓库结构说明.txt)
- [使用说明书](使用说明书.txt)

## 开源仓库说明

- 本地秘密配置放在 `.env` 或 `.env.local`，不得提交到仓库。
- 运行时状态放在 `data/`，生成产物放在 `output/`。
- 内嵌第三方代码保留其上游许可与版权声明。

参见：

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
