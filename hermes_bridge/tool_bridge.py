"""
Bridge Hermes tools into the CQA-Godhead tool orchestrator.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List

logger = logging.getLogger("CQA-Godhead.ToolBridge")

_TOOL_CATEGORY_MAP = {
    "read_file": "file_system",
    "write_file": "file_system",
    "patch": "file_system",
    "search_files": "file_system",
    "terminal": "code_execution",
    "process": "code_execution",
    "execute_code": "code_execution",
    "web_search": "web_search",
    "web_extract": "web_search",
    "browser_navigate": "browser",
    "browser_snapshot": "browser",
    "browser_click": "browser",
    "browser_type": "browser",
    "browser_scroll": "browser",
    "browser_back": "browser",
    "browser_press": "browser",
    "browser_close": "browser",
    "browser_get_images": "browser",
    "browser_vision": "browser",
    "browser_console": "browser",
    "vision_analyze": "vision",
    "image_generate": "creative",
    "text_to_speech": "communication",
    "skills_list": "skill_hub",
    "skill_view": "skill_hub",
    "skill_manage": "skill_hub",
    "memory": "memory",
    "todo": "memory",
    "session_search": "memory",
    "mixture_of_agents": "evolution",
    "delegate_task": "delegation",
    "clarify": "communication",
    "cronjob": "system",
    "send_message": "communication",
    "ha_list_entities": "custom",
    "ha_get_state": "custom",
    "ha_list_services": "custom",
    "ha_call_service": "custom",
}

_TOOL_SAFETY_MAP = {
    "read_file": "safe",
    "search_files": "safe",
    "web_search": "safe",
    "web_extract": "safe",
    "vision_analyze": "safe",
    "skills_list": "safe",
    "skill_view": "safe",
    "session_search": "safe",
    "browser_snapshot": "safe",
    "memory": "moderate",
    "todo": "moderate",
    "write_file": "moderate",
    "patch": "moderate",
    "browser_navigate": "moderate",
    "browser_click": "moderate",
    "browser_type": "moderate",
    "browser_scroll": "moderate",
    "send_message": "moderate",
    "image_generate": "moderate",
    "text_to_speech": "moderate",
    "delegate_task": "moderate",
    "terminal": "dangerous",
    "process": "dangerous",
    "execute_code": "dangerous",
    "skill_manage": "dangerous",
    "cronjob": "dangerous",
    "ha_call_service": "dangerous",
}


class HermesToolBridge:
    def __init__(self):
        self._hermes_tools: Dict[str, Dict[str, Any]] = {}
        self._available = False
        self._init_error: str | None = None
        self._init()

    def _init(self):
        try:
            from hermes_bridge import is_hermes_available

            if not is_hermes_available():
                logger.info("Hermes tool bridge running in degraded mode: runtime missing.")
                return

            from model_tools import get_tool_definitions

            raw_tools = get_tool_definitions(quiet_mode=True)
            for tool_def in raw_tools:
                func = tool_def.get("function", {})
                name = func.get("name", "")
                if not name:
                    continue

                schema = func.get("parameters", {}) or {}
                properties = schema.get("properties", {}) if isinstance(schema, dict) else {}
                required = set(schema.get("required", [])) if isinstance(schema, dict) else set()
                normalized_parameters = {}
                for param_name, param_info in properties.items():
                    if isinstance(param_info, dict):
                        normalized = dict(param_info)
                    else:
                        normalized = {"type": "string"}
                    normalized["required"] = param_name in required
                    normalized_parameters[param_name] = normalized

                self._hermes_tools[name] = {
                    "raw": tool_def,
                    "description": func.get("description", ""),
                    "normalized_parameters": normalized_parameters,
                }

            self._available = bool(self._hermes_tools)
            logger.info("Hermes tool bridge loaded %s tools.", len(self._hermes_tools))
        except Exception as exc:
            self._init_error = str(exc)
            logger.warning("Hermes tool bridge initialization failed: %s", exc)

    def is_available(self) -> bool:
        return self._available

    def get_tool_names(self) -> List[str]:
        return list(self._hermes_tools.keys())

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        definitions = []
        for name, tool_meta in self._hermes_tools.items():
            definitions.append(
                {
                    "name": name,
                    "description": tool_meta.get("description", ""),
                    "category": _TOOL_CATEGORY_MAP.get(name, "custom"),
                    "safety_level": _TOOL_SAFETY_MAP.get(name, "moderate"),
                    "parameters": tool_meta.get("normalized_parameters", {}),
                    "source": "hermes",
                }
            )
        return definitions

    def get_function_schemas(self) -> List[Dict[str, Any]]:
        return [tool_meta["raw"] for tool_meta in self._hermes_tools.values()]

    def execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        if not self._available:
            return {
                "success": False,
                "output": None,
                "error": "Hermes tool bridge is unavailable.",
            }

        if tool_name not in self._hermes_tools:
            return {
                "success": False,
                "output": None,
                "error": f"Tool does not exist: {tool_name}",
            }

        try:
            from model_tools import handle_function_call

            result = handle_function_call(
                tool_name,
                kwargs,
                enabled_tools=[tool_name],
            )
            parsed: Any = result
            if isinstance(result, str):
                try:
                    parsed = json.loads(result)
                except json.JSONDecodeError:
                    parsed = result

            if isinstance(parsed, dict) and parsed.get("error"):
                return {
                    "success": False,
                    "output": parsed,
                    "error": parsed.get("error"),
                }

            return {
                "success": True,
                "output": parsed,
                "error": None,
            }
        except Exception as exc:
            logger.error("Hermes tool execution failed [%s]: %s", tool_name, exc)
            return {
                "success": False,
                "output": None,
                "error": str(exc),
            }

    def register_to_orchestrator(self, orchestrator) -> int:
        if not self._available:
            logger.info("Hermes runtime unavailable; skipping tool registration.")
            return 0

        from core.tool_orchestrator import SafetyLevel, ToolCategory

        category_map = {
            "file_system": ToolCategory.FILE_SYSTEM,
            "web_search": ToolCategory.WEB_SEARCH,
            "code_execution": ToolCategory.CODE_EXEC,
            "data_analysis": ToolCategory.DATA_ANALYSIS,
            "communication": ToolCategory.COMMUNICATION,
            "memory": ToolCategory.MEMORY,
            "evolution": ToolCategory.EVOLUTION,
            "training": ToolCategory.TRAINING,
            "skill_hub": ToolCategory.SKILL_HUB,
            "system": ToolCategory.SYSTEM,
            "browser": ToolCategory.BROWSER,
            "vision": ToolCategory.VISION,
            "creative": ToolCategory.CREATIVE,
            "delegation": ToolCategory.DELEGATION,
            "custom": ToolCategory.CUSTOM,
        }
        safety_map = {
            "safe": SafetyLevel.SAFE,
            "moderate": SafetyLevel.MODERATE,
            "dangerous": SafetyLevel.DANGEROUS,
            "critical": SafetyLevel.CRITICAL,
        }

        count = 0
        for tool_info in self.get_tool_definitions():
            name = tool_info["name"]
            category = category_map.get(tool_info["category"], ToolCategory.CUSTOM)
            safety = safety_map.get(tool_info["safety_level"], SafetyLevel.MODERATE)

            def _make_callable(tool_name: str):
                def _call(**kwargs):
                    result = self.execute_tool(tool_name, **kwargs)
                    if result["success"]:
                        return result["output"]
                    raise RuntimeError(result["error"])

                return _call

            orchestrator.register(
                name=name,
                description=tool_info["description"],
                category=category,
                safety_level=safety,
                callable_fn=_make_callable(name),
                parameters=tool_info.get("parameters", {}),
                source="hermes",
                tags=[tool_info["category"], "hermes"],
            )
            count += 1

        logger.info("Registered %s Hermes tools into the orchestrator.", count)
        return count

    def get_stats(self) -> dict:
        return {
            "available": self._available,
            "total_tools": len(self._hermes_tools),
            "init_error": self._init_error,
            "categories": dict(
                sorted(
                    {
                        category: sum(1 for tool_name in self._hermes_tools if _TOOL_CATEGORY_MAP.get(tool_name) == category)
                        for category in set(_TOOL_CATEGORY_MAP.values())
                    }.items()
                )
            ),
        }
