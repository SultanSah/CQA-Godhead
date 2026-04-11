"""
🌌 CQA-Godhead Core Engine (神格内丹)

核心引擎模块，包含经济学路由、对抗合成、自进化引擎、
多智能体编排、分布式训练五大支柱。

Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

__version__ = "2.1.0-alpha"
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
]

logging.info("⚡ [Godhead Core] 神格内丹已加载。五大支柱运转正常。")
