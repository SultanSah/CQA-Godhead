"""
🌌 CQA-Godhead — FastAPI REST 网关 (Gateway)

提供 HTTP API 接口供外部系统/智能体对接。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import sys
import os
import json
import logging

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

logger = logging.getLogger("CQA-Godhead.Gateway")

# 尝试导入 FastAPI
try:
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel
    from typing import Optional, Dict, Any
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    logger.warning("FastAPI 未安装。网关功能不可用。请运行: pip install fastapi uvicorn")


if FASTAPI_AVAILABLE:

    # ── Pydantic 数据模型 ──────────────────────────────

    class SynthesisRequest(BaseModel):
        task: str
        domain: str = "general"
        budget: Optional[float] = None

    class SkillExecuteRequest(BaseModel):
        skill_id: str
        kwargs: Dict[str, Any] = {}

    class EvolveRequest(BaseModel):
        skill_id: str

    class CollaborateRequest(BaseModel):
        task: str
        roles: list = ["architect", "critic"]
        consensus: str = "best_score"

    class TrainRequest(BaseModel):
        tasks: list
        mode: str = "data_parallel"
        modality: str = "general"
        budget: float = 5.0

    # ── FastAPI 应用 ──────────────────────────────────

    app = FastAPI(
        title="CQA-Godhead V2.1 — 神格协议网关",
        description="Silicon Deity Engine REST API。提供合成/多智能体协作/分布式训练/技能管理全功能 HTTP 接口。",
        version="2.1.0-alpha",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 延迟初始化 SDK
    _sdk = None

    def _get_sdk():
        global _sdk
        if _sdk is None:
            from interfaces.agent_sdk import GodheadSDK
            _sdk = GodheadSDK()
        return _sdk

    # ── 端点 ──────────────────────────────────────────

    @app.get("/")
    async def root():
        return {
            "engine": "CQA-Godhead",
            "version": "2.1.0-alpha",
            "motto": "硅基成神 — Silicon Deity",
            "endpoints": ["/health", "/status", "/synth", "/skills",
                          "/collaborate", "/train", "/models", "/vault"],
        }

    @app.get("/health")
    async def health():
        return {"status": "alive", "engine": "CQA-Godhead V2.0"}

    @app.get("/status")
    async def status():
        sdk = _get_sdk()
        return sdk.get_status()

    @app.post("/synth")
    async def synthesize(req: SynthesisRequest):
        sdk = _get_sdk()
        result = sdk.synthesize(req.task, domain=req.domain, budget=req.budget)
        return result

    @app.get("/skills")
    async def list_skills():
        sdk = _get_sdk()
        return {"skills": sdk.registry.get_stats()}

    @app.post("/skills/execute")
    async def execute_skill(req: SkillExecuteRequest):
        sdk = _get_sdk()
        try:
            result = sdk.execute_skill(req.skill_id, **req.kwargs)
            return {"status": "success", "result": result}
        except KeyError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/evolve")
    async def evolve_skill(req: EvolveRequest):
        sdk = _get_sdk()
        version = sdk.evolve_skill(req.skill_id)
        if version:
            return {"status": "evolved", "version_id": version.version_id}
        return {"status": "blocked", "message": "进化被安全守卫拦截或冷却中"}

    @app.get("/vault")
    async def vault_stats():
        sdk = _get_sdk()
        return sdk.vault.get_stats()

    @app.post("/collaborate")
    async def collaborate(req: CollaborateRequest):
        """多智能体协作"""
        sdk = _get_sdk()
        try:
            result = sdk.collaborate(
                task=req.task, roles=req.roles, consensus=req.consensus
            )
            return result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/train")
    async def train_distributed(req: TrainRequest):
        """分布式训练"""
        sdk = _get_sdk()
        try:
            result = sdk.train_distributed(
                tasks=req.tasks, mode=req.mode,
                modality=req.modality, budget=req.budget,
            )
            return result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/models")
    async def model_registry():
        """查看算力池模型列表"""
        sdk = _get_sdk()
        return sdk.router.get_registry_stats()

    @app.get("/synth-stats")
    async def synth_stats():
        """合成引擎统计"""
        sdk = _get_sdk()
        return sdk.synthesizer.get_stats()


def start_gateway(host: str = "0.0.0.0", port: int = 8000):
    """启动 FastAPI 网关"""
    if not FASTAPI_AVAILABLE:
        print("❌ FastAPI 未安装。请运行: pip install fastapi uvicorn")
        return

    import uvicorn
    print(f"🌐 启动神格协议网关 → http://{host}:{port}")
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    start_gateway()
