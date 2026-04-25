"""
🌌 CQA-Godhead V4.0 — 技能市场 Hub (Skill Hub)

融合 hermes-agent 的 Skills Hub 设计，提供：
  - 技能搜索与发现
  - 技能安装与管理
  - GitHub 技能源适配器
  - 安全扫描隔离
  - 技能来源追踪

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import json
import os
import time
import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger("CQA-Godhead.SkillHub")


# ========================================================================
# 数据结构
# ========================================================================

@dataclass
class SkillPackage:
    """技能包信息"""
    name: str
    description: str
    source: str                 # "official" / "github" / "community"
    identifier: str             # 唯一标识
    trust_level: str            # "builtin" / "trusted" / "community"
    version: str = "1.0"
    author: str = ""
    tags: List[str] = field(default_factory=list)
    installed: bool = False
    install_path: Optional[str] = None


@dataclass
class ScanResult:
    """安全扫描结果"""
    passed: bool
    risk_level: str             # "safe" / "low" / "medium" / "high" / "critical"
    warnings: List[str] = field(default_factory=list)
    blocked_patterns: List[str] = field(default_factory=list)


# ========================================================================
# 技能市场 Hub
# ========================================================================

class SkillHub:
    """
    技能市场 Hub

    融合 hermes-agent 的 Skills Hub 架构，提供：
    1. 技能搜索（本地 + GitHub + 社区仓库）
    2. 安全扫描隔离
    3. 技能安装/卸载/更新
    4. 来源追踪与锁文件

    使用方式:
        hub = SkillHub(skills_dir="./skills")
        results = hub.search("data analysis")
        hub.install("openai/skills/data-analyst")
    """

    # 危险模式关键词（安全扫描用）
    DANGEROUS_PATTERNS = [
        "os.system", "subprocess.run", "subprocess.Popen",
        "eval(", "exec(", "__import__",
        "api_key", "password", "secret", "token",
        "rm -rf", "format c:", "del /f",
        "requests.post", "urllib.request",
    ]

    def __init__(self, skills_dir: str = "./skills",
                 github_taps: str = ""):
        self.skills_dir = Path(skills_dir)
        self.hub_dir = self.skills_dir / ".hub"
        self.quarantine_dir = self.hub_dir / "quarantine"
        self.lock_file = self.hub_dir / "lock.json"
        self.installed_dir = self.skills_dir / "installed"

        # 创建目录
        self.hub_dir.mkdir(parents=True, exist_ok=True)
        self.quarantine_dir.mkdir(exist_ok=True)
        self.installed_dir.mkdir(exist_ok=True)

        # 加载已安装技能锁文件
        self._lock: Dict[str, Any] = self._load_lock()

        # GitHub 源
        self._github_taps = []
        if github_taps:
            for tap in github_taps.split(","):
                tap = tap.strip()
                if tap:
                    self._github_taps.append(tap)

        self._trusted_repos = self._load_trusted_repos()

        # 内置技能索引
        self._builtin_index = self._build_builtin_index()

        logger.info(
            f"技能市场 Hub 就绪 | 已安装: {len(self._lock)} | "
            f"GitHub 源: {len(self._github_taps)} | "
            f"受信源: {len(self._trusted_repos)} | 内置: {len(self._builtin_index)}"
        )

    # ─── 搜索 ────────────────────────────────────────────

    def search(self, query: str, limit: int = 20) -> List[SkillPackage]:
        """搜索技能（本地 + 社区）"""
        results = []
        query_lower = query.lower()

        # 搜索内置
        for pkg in self._builtin_index:
            searchable = f"{pkg.name} {pkg.description} {' '.join(pkg.tags)}".lower()
            if query_lower in searchable:
                results.append(pkg)

        # 搜索已安装
        for name, info in self._lock.items():
            searchable = f"{name} {info.get('description', '')}".lower()
            if query_lower in searchable:
                pkg = SkillPackage(
                    name=name,
                    description=info.get("description", ""),
                    source=info.get("source", "unknown"),
                    identifier=info.get("identifier", name),
                    trust_level=info.get("trust_level", "community"),
                    installed=True,
                    install_path=str(self.installed_dir / name),
                )
                results.append(pkg)

        return results[:limit]

    # ─── 安装 ────────────────────────────────────────────

    def install(self, identifier: str, force: bool = False) -> Dict[str, Any]:
        """
        安装技能。

        流程:
        1. 解析标识符
        2. 下载到隔离区
        3. 安全扫描
        4. 安装到技能目录
        5. 更新锁文件
        """
        name = identifier.split("/")[-1] if "/" in identifier else identifier

        # 检查是否已安装
        if name in self._lock and not force:
            return {
                "success": False,
                "error": f"技能 [{name}] 已安装。使用 force=True 覆盖安装。",
            }

        logger.info(f"开始安装技能: {identifier}")

        # 模拟下载（实际环境中会从 GitHub 下载）
        skill_content = self._mock_download(identifier)

        # 安全扫描
        scan = self._security_scan(identifier, skill_content)
        if not scan.passed:
            return {
                "success": False,
                "error": f"安全扫描未通过: {scan.warnings}",
                "risk_level": scan.risk_level,
            }

        # 安装
        install_path = self.installed_dir / name
        install_path.mkdir(parents=True, exist_ok=True)

        # 写入 SKILL.md
        skill_md = install_path / "SKILL.md"
        skill_md.write_text(
            f"---\nname: {name}\ndescription: Auto-installed skill\n"
            f"source: {identifier}\n---\n\n"
            f"# {name}\n\nInstalled from {identifier}",
            encoding="utf-8",
        )

        # 更新锁文件
        self._lock[name] = {
            "identifier": identifier,
            "source": "github" if "/" in identifier else "local",
            "trust_level": self._determine_trust(identifier),
            "installed_at": datetime.now().isoformat(),
            "description": f"Skill from {identifier}",
            "scan_result": scan.risk_level,
        }
        self._save_lock()

        logger.info(f"✅ 技能安装成功: {name} ← {identifier}")
        return {
            "success": True,
            "name": name,
            "identifier": identifier,
            "trust_level": self._lock[name]["trust_level"],
            "install_path": str(install_path),
        }

    def uninstall(self, name: str) -> bool:
        """卸载技能"""
        if name not in self._lock:
            logger.warning(f"技能未安装: {name}")
            return False

        import shutil
        install_path = self.installed_dir / name
        if install_path.exists():
            shutil.rmtree(install_path)

        del self._lock[name]
        self._save_lock()
        logger.info(f"🗑️ 技能已卸载: {name}")
        return True

    # ─── 安全扫描 ─────────────────────────────────────────

    def _security_scan(self, identifier: str, content: Dict[str, str]) -> ScanResult:
        """安全扫描技能内容"""
        warnings = []
        blocked = []
        trusted = self._repo_matches_trusted(identifier)

        for filename, file_content in content.items():
            if not isinstance(file_content, str):
                continue
            for pattern in self.DANGEROUS_PATTERNS:
                if pattern.lower() in file_content.lower():
                    if trusted:
                        warnings.append(f"[受信源] {filename}: 包含 {pattern}")
                    else:
                        blocked.append(f"{filename}: 包含危险模式 {pattern}")

        if blocked:
            return ScanResult(passed=False, risk_level="high",
                              warnings=warnings, blocked_patterns=blocked)
        elif warnings:
            return ScanResult(passed=True, risk_level="low", warnings=warnings)
        else:
            return ScanResult(passed=True, risk_level="safe")

    # ─── 辅助 ─────────────────────────────────────────────

    @staticmethod
    def _normalize_repo(value: str) -> str:
        return value.strip().strip("/")

    def _load_trusted_repos(self) -> set[str]:
        repos = set()
        raw = os.getenv("GODHEAD_TRUSTED_REPOS", "")
        for repo in raw.split(","):
            normalized = self._normalize_repo(repo)
            if normalized:
                repos.add(normalized)
        return repos

    def _repo_matches_trusted(self, identifier: str) -> bool:
        normalized_identifier = self._normalize_repo(identifier).lower()
        for repo in self._trusted_repos:
            normalized_repo = repo.lower()
            if (
                normalized_identifier == normalized_repo
                or normalized_identifier.startswith(normalized_repo + "/")
            ):
                return True
        return False

    def _determine_trust(self, identifier: str) -> str:
        """确定信任等级"""
        return "trusted" if self._repo_matches_trusted(identifier) else "community"

    def _mock_download(self, identifier: str) -> Dict[str, str]:
        """模拟下载技能内容"""
        return {
            "SKILL.md": f"# {identifier}\n\nSkill description...",
            "skill.py": f"# Auto-generated skill: {identifier}\n"
                        f"def run(**kwargs):\n    return 'Skill executed'\n",
        }

    def _build_builtin_index(self) -> List[SkillPackage]:
        """构建内置技能索引"""
        builtins = [
            SkillPackage("data-analyst", "数据分析与可视化",
                         "official", "godhead/skills/data-analyst", "builtin",
                         tags=["data", "analysis", "visualization"]),
            SkillPackage("code-reviewer", "代码审查与优化建议",
                         "official", "godhead/skills/code-reviewer", "builtin",
                         tags=["code", "review", "optimization"]),
            SkillPackage("research-assistant", "研究助手与文献综述",
                         "official", "godhead/skills/research-assistant", "builtin",
                         tags=["research", "papers", "summary"]),
            SkillPackage("strategy-planner", "战略规划与博弈分析",
                         "official", "godhead/skills/strategy-planner", "builtin",
                         tags=["strategy", "planning", "game-theory"]),
            SkillPackage("legal-analyzer", "法律合规分析",
                         "official", "godhead/skills/legal-analyzer", "builtin",
                         tags=["legal", "compliance", "regulation"]),
        ]
        return builtins

    def _load_lock(self) -> Dict[str, Any]:
        """加载锁文件"""
        if self.lock_file.exists():
            try:
                return json.loads(self.lock_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return {}

    def _save_lock(self):
        """保存锁文件"""
        try:
            self.lock_file.write_text(
                json.dumps(self._lock, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as e:
            logger.error(f"锁文件保存失败: {e}")

    # ─── 统计 ──────────────────────────────────────────

    def get_stats(self) -> dict:
        return {
            "installed_skills": len(self._lock),
            "builtin_skills": len(self._builtin_index),
            "github_taps": len(self._github_taps),
            "trusted_repos": len(self._trusted_repos),
            "skills": list(self._lock.keys()),
        }


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    hub = SkillHub(skills_dir="./test_skills")

    # 搜索
    results = hub.search("data")
    print(f"搜索结果 ({len(results)}):")
    for r in results:
        print(f"  - {r.name}: {r.description} [{r.trust_level}]")

    # 安装
    result = hub.install("community/example-skill")
    print(f"\n安装结果: {json.dumps(result, indent=2, ensure_ascii=False)}")

    print(f"\n统计: {json.dumps(hub.get_stats(), indent=2, ensure_ascii=False)}")

    # 清理
    import shutil
    shutil.rmtree("./test_skills", ignore_errors=True)
