"""
🌌 CQA-Godhead — 自进化引擎 (Skill Evolver)

三模态自进化引擎，让技能成为"活的实体"：
  FIX     — 修复已损坏/过时的技能
  DERIVED — 基于父技能创建增强特化版本
  CAPTURED — 从成功执行中提取全新技能

灵感来源：
  - OpenSpace 的 Self-Evolution Engine
  - hermes-agent 的学习循环
  - 太虚框架的洗髓池 (从修剪记忆到进化记忆)

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import time
import hashlib
import json
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum

logger = logging.getLogger("CQA-Godhead.Evolver")


# ========================================================================
# 数据结构
# ========================================================================

class EvolutionMode(Enum):
    """进化模态"""
    FIX = "fix"            # 修复：修补损坏/过时的技能
    DERIVED = "derived"    # 衍生：基于父技能创建增强或特化版本
    CAPTURED = "captured"  # 捕获：从成功执行中提取全新技能


class EvolutionTrigger(Enum):
    """进化触发器"""
    POST_EXECUTION = "post_execution"    # 执行后分析
    QUALITY_CASCADE = "quality_cascade"  # 质量级联告警
    PERIODIC_SCAN = "periodic_scan"      # 周期扫描
    MANUAL = "manual"                    # 手动触发


@dataclass
class EvolutionProposal:
    """进化提案 — 描述一次建议的进化操作"""
    skill_id: str
    mode: EvolutionMode
    trigger: EvolutionTrigger
    reason: str
    evidence: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.0         # 进化信心 (0.0-1.0)
    parent_version: str = ""        # 父版本 ID (DERIVED 模式)
    proposed_diff: str = ""         # 建议的差异描述
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class SkillVersion:
    """技能版本节点 (版本 DAG 中的一个节点)"""
    version_id: str
    skill_id: str
    mode: EvolutionMode
    parent_id: Optional[str] = None
    content_hash: str = ""
    quality_score: float = 0.0
    success_rate: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SkillHealthMetrics:
    """技能健康指标"""
    skill_id: str
    applied_count: int = 0          # 被应用次数
    success_count: int = 0          # 成功次数
    failure_count: int = 0          # 失败次数
    avg_latency_ms: float = 0.0     # 平均延迟
    last_used: str = ""
    last_evolved: str = ""

    @property
    def success_rate(self) -> float:
        total = self.applied_count
        return self.success_count / total if total > 0 else 0.0

    @property
    def failure_rate(self) -> float:
        total = self.applied_count
        return self.failure_count / total if total > 0 else 0.0

    @property
    def health_status(self) -> str:
        rate = self.success_rate
        if rate >= 0.9:
            return "healthy"
        elif rate >= 0.7:
            return "degraded"
        elif rate >= 0.5:
            return "warning"
        else:
            return "critical"


# ========================================================================
# 安全守卫
# ========================================================================

class EvolutionSafetyGuard:
    """进化安全守卫 — 防止失控进化"""

    # 危险模式关键词
    DANGEROUS_PATTERNS = [
        "os.system", "subprocess", "eval(", "exec(",
        "import os", "import subprocess",
        "__import__", "setattr(", "getattr(",
        "api_key", "password", "secret", "token",
        "rm -rf", "format c:", "del /f",
    ]

    def __init__(self, max_depth: int = 10, cooldown_seconds: int = 60):
        self.max_depth = max_depth
        self.cooldown_seconds = cooldown_seconds
        self._evolution_history: Dict[str, List[float]] = {}  # skill_id → timestamps
        self._depth_counter: Dict[str, int] = {}              # skill_id → evolution depth

    def check_safety(self, proposal: EvolutionProposal) -> tuple:
        """
        安全检查三关：
        1. 反循环守卫 (防失控进化)
        2. 深度限制 (防无限衍生)
        3. 危险模式扫描

        Returns:
            (is_safe: bool, reason: str)
        """
        # 关 1: 冷却时间检查 (防同一技能短时间内反复进化)
        history = self._evolution_history.get(proposal.skill_id, [])
        recent = [t for t in history if time.time() - t < self.cooldown_seconds]
        if len(recent) >= 3:
            return False, f"反循环守卫：技能 [{proposal.skill_id}] 在 {self.cooldown_seconds}s 内已进化 {len(recent)} 次"

        # 关 2: 深度限制 (防止无限 DERIVED 链)
        depth = self._depth_counter.get(proposal.skill_id, 0)
        if depth >= self.max_depth:
            return False, f"深度限制：技能 [{proposal.skill_id}] 进化深度已达上限 ({depth}/{self.max_depth})"

        # 关 3: 危险模式扫描
        diff_content = proposal.proposed_diff.lower()
        for pattern in self.DANGEROUS_PATTERNS:
            if pattern.lower() in diff_content:
                return False, f"危险模式：检测到可疑代码模式 [{pattern}]，进化已拦截"

        return True, "安全检查通过"

    def record_evolution(self, skill_id: str):
        """记录一次进化事件"""
        if skill_id not in self._evolution_history:
            self._evolution_history[skill_id] = []
        self._evolution_history[skill_id].append(time.time())

        self._depth_counter[skill_id] = self._depth_counter.get(skill_id, 0) + 1


# ========================================================================
# 自进化引擎
# ========================================================================

class SkillEvolver:
    """
    三模态自进化引擎

    三个独立触发器:
    1. post_execution_analysis — 每次任务完成后检测进化机会
    2. quality_cascade_check  — 工具降级时级联修复依赖技能
    3. periodic_health_scan   — 定期扫描技能健康度

    安全守卫:
    - 确认门控 (confirmation_required)
    - 反循环守卫 (cooldown + max frequency)
    - 深度限制 (max_depth)
    - 危险代码扫描
    """

    def __init__(self,
                 max_depth: int = 10,
                 cooldown_seconds: int = 60,
                 confirmation_required: bool = True):
        """
        Args:
            max_depth: 进化深度上限
            cooldown_seconds: 同一技能进化冷却时间
            confirmation_required: 是否需要确认门控
        """
        self.confirmation_required = confirmation_required
        self.safety_guard = EvolutionSafetyGuard(max_depth, cooldown_seconds)
        self.metrics: Dict[str, SkillHealthMetrics] = {}
        self.version_dag: Dict[str, List[SkillVersion]] = {}  # skill_id → versions
        self._evolution_log: List[Dict] = []

        logger.info(
            f"自进化引擎启动 | 深度限制: {max_depth} | "
            f"冷却: {cooldown_seconds}s | 确认门控: {confirmation_required}"
        )

    # ─── 指标追踪 ─────────────────────────────────────────

    def record_execution(self, skill_id: str, success: bool,
                         latency_ms: float = 0.0):
        """记录一次技能执行的结果"""
        if skill_id not in self.metrics:
            self.metrics[skill_id] = SkillHealthMetrics(skill_id=skill_id)

        m = self.metrics[skill_id]
        m.applied_count += 1
        if success:
            m.success_count += 1
        else:
            m.failure_count += 1

        # 滑动平均延迟
        if m.avg_latency_ms == 0:
            m.avg_latency_ms = latency_ms
        else:
            m.avg_latency_ms = m.avg_latency_ms * 0.8 + latency_ms * 0.2

        m.last_used = datetime.now().isoformat()

    # ─── 触发器 1: 执行后分析 ─────────────────────────────

    def post_execution_analysis(self, skill_id: str,
                                execution_result: Dict[str, Any]) -> List[EvolutionProposal]:
        """
        执行后分析：检测 FIX / DERIVED / CAPTURED 进化机会。

        Args:
            skill_id: 被执行的技能 ID
            execution_result: 执行结果 {"success": bool, "output": str, "error": str}

        Returns:
            进化提案列表
        """
        proposals = []
        success = execution_result.get("success", False)
        error = execution_result.get("error", "")
        output = execution_result.get("output", "")

        # FIX: 执行失败时建议修复
        if not success and error:
            proposals.append(EvolutionProposal(
                skill_id=skill_id,
                mode=EvolutionMode.FIX,
                trigger=EvolutionTrigger.POST_EXECUTION,
                reason=f"执行失败: {error[:100]}",
                evidence={"error": error, "output": output},
                confidence=0.8,
                proposed_diff=f"修复执行错误: {error[:50]}",
            ))

        # DERIVED: 成功执行但可优化时建议衍生
        if success and len(output) > 500:
            proposals.append(EvolutionProposal(
                skill_id=skill_id,
                mode=EvolutionMode.DERIVED,
                trigger=EvolutionTrigger.POST_EXECUTION,
                reason="成功执行且输出复杂度高，可提取特化版本",
                evidence={"output_length": len(output)},
                confidence=0.5,
                parent_version=skill_id,
            ))

        # CAPTURED: 从成功执行中发现可复用的新模式
        if success and "workflow" in output.lower() or "pipeline" in output.lower():
            proposals.append(EvolutionProposal(
                skill_id=f"captured_{hashlib.md5(output.encode()).hexdigest()[:8]}",
                mode=EvolutionMode.CAPTURED,
                trigger=EvolutionTrigger.POST_EXECUTION,
                reason="检测到可复用的工作流模式",
                evidence={"source_skill": skill_id, "output_preview": output[:200]},
                confidence=0.6,
            ))

        if proposals:
            logger.info(f"执行后分析 [{skill_id}] → 发现 {len(proposals)} 个进化提案")

        return proposals

    # ─── 触发器 2: 质量级联 ──────────────────────────────

    def quality_cascade_check(self, degraded_tool: str,
                              dependent_skills: List[str]) -> List[EvolutionProposal]:
        """
        质量级联：当工具降级时，批量修复所有依赖该工具的技能。

        Args:
            degraded_tool: 降级的底层工具名
            dependent_skills: 依赖该工具的技能 ID 列表
        """
        proposals = []
        for skill_id in dependent_skills:
            proposals.append(EvolutionProposal(
                skill_id=skill_id,
                mode=EvolutionMode.FIX,
                trigger=EvolutionTrigger.QUALITY_CASCADE,
                reason=f"底层工具 [{degraded_tool}] 降级，级联修复",
                evidence={"degraded_tool": degraded_tool},
                confidence=0.9,
                proposed_diff=f"更新 {skill_id} 以适配 {degraded_tool} 的新版本",
            ))

        if proposals:
            logger.warning(
                f"质量级联 | 工具 [{degraded_tool}] 降级 → "
                f"触发 {len(proposals)} 个技能的级联修复"
            )

        return proposals

    # ─── 触发器 3: 周期健康扫描 ──────────────────────────

    def periodic_health_scan(self, 
                             failure_rate_threshold: float = 0.3) -> List[EvolutionProposal]:
        """
        周期健康扫描：检查所有技能的健康指标。

        Args:
            failure_rate_threshold: 失败率阈值 (超过则触发 FIX)
        """
        proposals = []

        for skill_id, m in self.metrics.items():
            if m.applied_count < 3:  # 数据量不足，跳过
                continue

            if m.failure_rate > failure_rate_threshold:
                proposals.append(EvolutionProposal(
                    skill_id=skill_id,
                    mode=EvolutionMode.FIX,
                    trigger=EvolutionTrigger.PERIODIC_SCAN,
                    reason=f"失败率 {m.failure_rate:.0%} 超过阈值 {failure_rate_threshold:.0%}",
                    evidence={
                        "success_rate": m.success_rate,
                        "failure_rate": m.failure_rate,
                        "applied_count": m.applied_count,
                        "health_status": m.health_status,
                    },
                    confidence=0.85,
                ))

        if proposals:
            logger.info(f"周期扫描 → 发现 {len(proposals)} 个需要修复的技能")

        return proposals

    # ─── 进化执行 ──────────────────────────────────────────

    def evolve_skill(self, proposal: EvolutionProposal,
                     confirm: bool = False) -> Optional[SkillVersion]:
        """
        执行一次技能进化。

        Args:
            proposal: 进化提案
            confirm: 是否已通过确认门控

        Returns:
            新的 SkillVersion 或 None (被拦截)
        """
        # 确认门控
        if self.confirmation_required and not confirm:
            logger.info(f"进化提案待确认 | {proposal.skill_id} | 模式: {proposal.mode.value}")
            return None

        # 安全检查
        is_safe, reason = self.safety_guard.check_safety(proposal)
        if not is_safe:
            logger.warning(f"进化被安全守卫拦截 | {reason}")
            return None

        # 生成版本 ID
        version_hash = hashlib.sha256(
            f"{proposal.skill_id}_{proposal.mode.value}_{time.time()}".encode()
        ).hexdigest()[:12]

        version_id = f"{proposal.skill_id}@{version_hash}"

        # 创建新版本
        new_version = SkillVersion(
            version_id=version_id,
            skill_id=proposal.skill_id,
            mode=proposal.mode,
            parent_id=proposal.parent_version or None,
            content_hash=version_hash,
            quality_score=proposal.confidence * 10,
            metadata={
                "trigger": proposal.trigger.value,
                "reason": proposal.reason,
                "evidence": proposal.evidence,
            }
        )

        # 添加到版本 DAG
        if proposal.skill_id not in self.version_dag:
            self.version_dag[proposal.skill_id] = []
        self.version_dag[proposal.skill_id].append(new_version)

        # 记录进化事件
        self.safety_guard.record_evolution(proposal.skill_id)
        self._evolution_log.append({
            "timestamp": datetime.now().isoformat(),
            "skill_id": proposal.skill_id,
            "mode": proposal.mode.value,
            "version_id": version_id,
            "reason": proposal.reason,
        })

        logger.info(
            f"✨ 进化完成 | [{proposal.skill_id}] → "
            f"版本: {version_id} | 模式: {proposal.mode.value}"
        )

        return new_version

    # ─── 统计与诊断 ─────────────────────────────────────

    def get_stats(self) -> dict:
        """获取进化引擎统计"""
        return {
            "tracked_skills": len(self.metrics),
            "total_versions": sum(len(v) for v in self.version_dag.values()),
            "total_evolutions": len(self._evolution_log),
            "health_summary": {
                skill_id: {
                    "status": m.health_status,
                    "success_rate": round(m.success_rate, 2),
                    "applied": m.applied_count,
                }
                for skill_id, m in self.metrics.items()
            },
            "recent_evolutions": self._evolution_log[-5:],
        }

    def get_version_dag(self, skill_id: str) -> List[dict]:
        """获取技能的版本 DAG"""
        versions = self.version_dag.get(skill_id, [])
        return [
            {
                "version_id": v.version_id,
                "mode": v.mode.value,
                "parent": v.parent_id,
                "quality": v.quality_score,
                "created": v.created_at,
            }
            for v in versions
        ]


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    evolver = SkillEvolver(max_depth=5, cooldown_seconds=10, confirmation_required=False)

    # 模拟执行记录
    evolver.record_execution("finance_calc", success=True, latency_ms=120)
    evolver.record_execution("finance_calc", success=True, latency_ms=95)
    evolver.record_execution("finance_calc", success=False, latency_ms=500)

    # 触发器 1: 执行后分析
    proposals = evolver.post_execution_analysis("finance_calc", {
        "success": False,
        "output": "",
        "error": "IRR 计算未收敛: 超过最大迭代次数",
    })
    print(f"执行后分析提案: {len(proposals)}")

    # 执行进化
    for p in proposals:
        version = evolver.evolve_skill(p, confirm=True)
        if version:
            print(f"  新版本: {version.version_id}")

    # 触发器 3: 健康扫描
    scan_proposals = evolver.periodic_health_scan()
    print(f"健康扫描提案: {len(scan_proposals)}")

    # 统计
    stats = evolver.get_stats()
    print(f"\n引擎统计: {json.dumps(stats, indent=2, ensure_ascii=False)}")
