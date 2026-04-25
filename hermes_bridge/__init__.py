"""
Embedded Hermes runtime discovery for CQA-Godhead.
"""

from __future__ import annotations

import os
import sys
import logging
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger("CQA-Godhead.HermesBridge")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VENDORED_HERMES_ROOT = PROJECT_ROOT / "vendor" / "hermes-agent"

_HERMES_ROOT: Optional[Path] = None
_HERMES_SOURCE: str = "unresolved"
_HERMES_AVAILABLE = False


def _get_configured_paths() -> Tuple[Optional[str], Optional[str]]:
    try:
        from core.config import settings
        return settings.hermes_agent_path or None, settings.hermes_home_path or None
    except Exception:
        return None, None


def _validate_hermes_root(candidate: Path) -> bool:
    return candidate.is_dir() and (candidate / "run_agent.py").exists()


def _resolve_hermes_root() -> Tuple[Optional[Path], str]:
    configured_root, _ = _get_configured_paths()
    candidates = [
        ("configured", configured_root),
        ("env", os.getenv("HERMES_AGENT_PATH")),
        ("embedded", str(VENDORED_HERMES_ROOT)),
        ("sibling", str(PROJECT_ROOT.parent / "hermes-agent")),
        ("legacy", r"D:\GitHub\hermes-agent"),
    ]

    seen = set()
    for source, raw_candidate in candidates:
        if not raw_candidate:
            continue
        candidate = Path(raw_candidate).expanduser()
        try:
            resolved = str(candidate.resolve())
        except Exception:
            resolved = str(candidate)
        if resolved in seen:
            continue
        seen.add(resolved)
        if _validate_hermes_root(candidate):
            return candidate.resolve(), source

    return None, "missing"


def get_hermes_root() -> Optional[Path]:
    global _HERMES_ROOT, _HERMES_SOURCE
    if _HERMES_ROOT is None:
        _HERMES_ROOT, _HERMES_SOURCE = _resolve_hermes_root()
    return _HERMES_ROOT


def get_hermes_source() -> str:
    if _HERMES_ROOT is None:
        get_hermes_root()
    return _HERMES_SOURCE


def _resolve_hermes_home() -> Path:
    _, configured_home = _get_configured_paths()
    if configured_home:
        return Path(configured_home).expanduser().resolve()

    env_home = os.getenv("HERMES_HOME")
    if env_home:
        return Path(env_home).expanduser().resolve()

    return (PROJECT_ROOT / "data" / "hermes_home").resolve()


def get_hermes_home_path() -> Path:
    return _resolve_hermes_home()


def is_hermes_available() -> bool:
    global _HERMES_AVAILABLE
    if not _HERMES_AVAILABLE:
        _HERMES_AVAILABLE = get_hermes_root() is not None
    return _HERMES_AVAILABLE


def ensure_hermes_environment() -> bool:
    root = get_hermes_root()
    if not root:
        return False

    hermes_home = get_hermes_home_path()
    hermes_home.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("HERMES_HOME", str(hermes_home))

    optional_skills_dir = root / "optional-skills"
    if optional_skills_dir.is_dir():
        os.environ.setdefault("HERMES_OPTIONAL_SKILLS", str(optional_skills_dir))

    return True


def ensure_hermes_path() -> bool:
    root = get_hermes_root()
    if not root:
        logger.warning("Hermes runtime not found. Embedded agent features are unavailable.")
        return False

    ensure_hermes_environment()

    root_str = str(root)
    if root_str not in sys.path:
        insert_at = 1 if sys.path and sys.path[0] == str(PROJECT_ROOT) else 0
        sys.path.insert(insert_at, root_str)
        logger.info("Hermes path injected from %s: %s", get_hermes_source(), root_str)

    return True


def get_hermes_runtime_status() -> dict:
    root = get_hermes_root()
    home = get_hermes_home_path()
    return {
        "available": bool(root),
        "source": get_hermes_source(),
        "root": str(root) if root else "",
        "home": str(home),
        "optional_skills_dir": os.getenv("HERMES_OPTIONAL_SKILLS", ""),
        "embedded": bool(root and root == VENDORED_HERMES_ROOT.resolve()),
    }


_hermes_ready = ensure_hermes_path()
if _hermes_ready:
    logger.info("Hermes bridge ready: %s", get_hermes_runtime_status())


__all__ = [
    "ensure_hermes_environment",
    "ensure_hermes_path",
    "get_hermes_home_path",
    "get_hermes_root",
    "get_hermes_runtime_status",
    "get_hermes_source",
    "is_hermes_available",
]
