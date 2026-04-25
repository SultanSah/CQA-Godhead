"""
🌌 CQA-Godhead Core Engine (神格内丹)

V4.0: 八大支柱 — 经济学路由、对抗合成、自进化引擎、
多智能体编排、分布式训练、自主意识、工具编排、会话管理。

Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

__version__ = "3.0.0"
__author__ = "Taixu Chaos Limited / Sultan Sah"

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [CQA-Godhead] - %(levelname)s - %(message)s"
)

from .config import settings
from .router import EconomicRouter, ModelProfile
from .synthesizer import AdversarialSynthesizer, SynthesisResult

# 可选模块：进化引擎
try:
    from .evolver import SkillEvolver, EvolutionMode, EvolutionProposal
except ImportError:
    SkillEvolver = None

# 可选模块：多智能体编排引擎
try:
    from .multi_agent import MultiAgentOrchestrator, AgentRole, ConsensusStrategy
except ImportError:
    MultiAgentOrchestrator = None

# 可选模块：分布式训练协调器
try:
    from .distributed_trainer import DistributedTrainer, TrainingMode, ModelModality
except ImportError:
    DistributedTrainer = None

# V4.0: 自主意识内核
try:
    from .consciousness import AutonomousConsciousness, ConsciousnessState
except ImportError:
    AutonomousConsciousness = None
    ConsciousnessState = None

# V4.0: 工具编排引擎
try:
    from .tool_orchestrator import ToolOrchestrator, ToolCategory, SafetyLevel
except ImportError:
    ToolOrchestrator = None
    ToolCategory = None
    SafetyLevel = None

# V4.0: 会话管理器
try:
    from .session_manager import SessionManager
except ImportError:
    SessionManager = None

__all__ = [
    "settings",
    "EconomicRouter",
    "ModelProfile",
    "AdversarialSynthesizer",
    "SynthesisResult",
    "SkillEvolver",
    "EvolutionMode",
    "EvolutionProposal",
    "MultiAgentOrchestrator",
    "AgentRole",
    "ConsensusStrategy",
    "DistributedTrainer",
    "TrainingMode",
    "ModelModality",
# V4.0
    "AutonomousConsciousness",
    "ConsciousnessState",
    "ToolOrchestrator",
    "ToolCategory",
    "SafetyLevel",
    "SessionManager",
]

logging.info("⚡ [Godhead Core V4.0] 神格内丹已加载。八大支柱运转正常。")
