# CQA-Godhead — 智能体接入指南 (Agent Integration)

## 通过 SDK 接入

```python
from interfaces.agent_sdk import GodheadSDK

godhead = GodheadSDK(budget_usd=10.0)

# 合成 (路由→博弈→入库)
result = godhead.synthesize("设计离岸信托架构")

# 执行技能
npv = godhead.execute_skill("calculate_npv", discount_rate=0.08, cash_flows=[-100000, 30000])

# 进化技能
godhead.evolve_skill("calculate_npv")

# 查看状态
print(godhead.get_status())
```

## 通过 REST API 接入

```bash
# 启动网关
python main.py --gateway

# 合成任务
curl -X POST http://localhost:8000/synth \
  -H "Content-Type: application/json" \
  -d '{"task": "设计离岸信托架构", "domain": "legal"}'

# 执行技能
curl -X POST http://localhost:8000/skills/execute \
  -H "Content-Type: application/json" \
  -d '{"skill_id": "calculate_npv", "kwargs": {"discount_rate": 0.08, "cash_flows": [-100000, 30000]}}'

# 系统状态
curl http://localhost:8000/status
```

## API 端点

| 方法 | 路径 | 描述 |
|---|---|---|
| GET | `/` | 引擎信息 |
| GET | `/health` | 健康检查 |
| GET | `/status` | 系统状态 |
| POST | `/synth` | 合成任务 |
| GET | `/skills` | 技能列表 |
| POST | `/skills/execute` | 执行技能 |
| POST | `/evolve` | 触发进化 |
| GET | `/vault` | 金库统计 |
