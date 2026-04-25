"""
🌌 CQA-Godhead V4.0 — 工具编排引擎 (Tool Orchestrator)

融合 hermes-agent 的工具编排和 Toolsets 架构：
  - 统一工具注册表（接管 hermes 的 tools/ 设计）
  - 工具集动态组合（类似 hermes 的 toolsets.py）
  - 工具执行安全守卫
  - 自主工具发现与安装

V4.0: 通过 HermesToolBridge 接入 49 个生产级工具。

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import logging
import json
import time
import inspect
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable, Set
from enum import Enum
from datetime import datetime

logger = logging.getLogger("CQA-Godhead.ToolOrchestrator")


# ========================================================================
# 数据结构
# ========================================================================

class ToolCategory(Enum):
    """工具分类"""
    FILE_SYSTEM = "file_system"         # 文件操作
    WEB_SEARCH = "web_search"           # 网络搜索
    CODE_EXEC = "code_execution"        # 代码执行
    DATA_ANALYSIS = "data_analysis"      # 数据分析
    COMMUNICATION = "communication"      # 通信
    MEMORY = "memory"                    # 记忆管理
    EVOLUTION = "evolution"              # 自进化
    TRAINING = "training"               # 训练
    SKILL_HUB = "skill_hub"             # 技能市场
    SYSTEM = "system"                    # 系统管理
    CUSTOM = "custom"                    # 自定义
    # V4.0: 新增类别 (融合 hermes)
    BROWSER = "browser"                  # 浏览器自动化
    TERMINAL = "terminal"                # 终端操作
    VISION = "vision"                    # 视觉分析
    CREATIVE = "creative"                # 创意生成
    DELEGATION = "delegation"            # 代理/委派


class SafetyLevel(Enum):
    """安全等级"""
    SAFE = "safe"             # 无副作用
    MODERATE = "moderate"     # 轻微副作用（写文件、网络请求）
    DANGEROUS = "dangerous"   # 高危操作（删文件、执行代码、安装包）
    CRITICAL = "critical"     # 极高危（系统级修改）


@dataclass
class ToolDefinition:
    """工具定义"""
    name: str
    description: str
    category: ToolCategory
    safety_level: SafetyLevel
    callable_fn: Optional[Callable] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    version: str = "1.0"
    source: str = "builtin"         # builtin / hermes / skill_hub / custom
    enabled: bool = True
    # 运行时指标
    call_count: int = 0
    total_duration_ms: float = 0.0
    error_count: int = 0
    last_called: Optional[float] = None


@dataclass
class ToolResult:
    """工具执行结果"""
    tool_name: str
    success: bool
    output: Any = None
    error: Optional[str] = None
    duration_ms: float = 0.0
    tokens_used: int = 0


@dataclass
class ToolsetProfile:
    """工具集配置档案"""
    name: str
    description: str
    tool_names: List[str]
    auto_include: bool = False        # 是否自动包含
    condition: Optional[str] = None   # 条件表达式


# ========================================================================
# 工具编排引擎
# ========================================================================

class ToolOrchestrator:
    """
    统一工具编排引擎

    融合 hermes-agent 的工具管理模式，提供：
    1. 工具注册与发现
    2. 工具集（Toolsets）动态组合
    3. 安全守卫（根据 SafetyLevel 控制执行）
    4. 执行指标追踪
    5. OpenAI Function Calling Schema 导出

    使用方式:
        orchestrator = ToolOrchestrator(mode="full")
        orchestrator.register(name="search_web", ...)
        result = orchestrator.execute("search_web", query="...")
        schemas = orchestrator.get_function_schemas()
    """

    def __init__(self, mode: str = "full"):
        """
        Args:
            mode: 工具集模式
                  - "full": 所有工具可用
                  - "safe": 仅安全工具
                  - "minimal": 最小化工具集
        """
        self.mode = mode
        self._tools: Dict[str, ToolDefinition] = {}
        self._toolsets: Dict[str, ToolsetProfile] = {}
        self._active_toolset: Optional[str] = None
        self._safety_overrides: Set[str] = set()      # 被安全覆盖禁用的工具
        self._execution_history: List[Dict] = []

        # 注册内置工具
        self._register_builtin_tools()
        # 注册内置工具集
        self._register_builtin_toolsets()

        # V4.0: 桥接 hermes 真实工具
        self._hermes_tool_count = 0
        self._register_hermes_tools()

        logger.info(
            f"工具编排引擎 V4.0 启动 | 模式: {mode} | "
            f"内置工具: {len(self._tools) - self._hermes_tool_count} | "
            f"Hermes 工具: {self._hermes_tool_count} | 工具集: {len(self._toolsets)}"
        )

    # ─── 工具注册 ────────────────────────────────────────

    def register(self, name: str, description: str,
                 category: ToolCategory = ToolCategory.CUSTOM,
                 safety_level: SafetyLevel = SafetyLevel.SAFE,
                 callable_fn: Optional[Callable] = None,
                 parameters: dict = None,
                 tags: list = None,
                 source: str = "custom") -> ToolDefinition:
        """注册一个工具"""
        tool = ToolDefinition(
            name=name,
            description=description,
            category=category,
            safety_level=safety_level,
            callable_fn=callable_fn,
            parameters=parameters or {},
            tags=tags or [],
            source=source,
        )

        # 模式过滤
        if self.mode == "safe" and safety_level in (SafetyLevel.DANGEROUS, SafetyLevel.CRITICAL):
            tool.enabled = False
            logger.warning(f"安全模式: 工具 [{name}] 已禁用 (等级: {safety_level.value})")

        if self.mode == "minimal" and safety_level != SafetyLevel.SAFE:
            tool.enabled = False

        self._tools[name] = tool
        logger.debug(f"注册工具: {name} [{category.value}] ({safety_level.value})")
        return tool

    def unregister(self, name: str) -> bool:
        """注销工具"""
        if name in self._tools:
            del self._tools[name]
            logger.info(f"注销工具: {name}")
            return True
        return False

    def get_tool(self, name: str) -> Optional[ToolDefinition]:
        """获取工具定义"""
        return self._tools.get(name)

    def list_tools(self, category: ToolCategory = None,
                   enabled_only: bool = True) -> List[ToolDefinition]:
        """列出工具"""
        tools = list(self._tools.values())
        if category:
            tools = [t for t in tools if t.category == category]
        if enabled_only:
            tools = [t for t in tools if t.enabled]
        return tools

    def discover_tools(self, query: str) -> List[ToolDefinition]:
        """根据关键词搜索工具"""
        query_lower = query.lower()
        results = []
        for tool in self._tools.values():
            if not tool.enabled:
                continue
            searchable = f"{tool.name} {tool.description} {' '.join(tool.tags)}".lower()
            if query_lower in searchable:
                results.append(tool)
        return results

    # ─── 工具集 (Toolsets) ────────────────────────────────

    def register_toolset(self, name: str, description: str,
                         tool_names: List[str], auto_include: bool = False):
        """注册工具集"""
        self._toolsets[name] = ToolsetProfile(
            name=name,
            description=description,
            tool_names=tool_names,
            auto_include=auto_include,
        )
        logger.info(f"注册工具集: {name} ({len(tool_names)} 工具)")

    def activate_toolset(self, name: str):
        """激活一个工具集"""
        if name in self._toolsets:
            self._active_toolset = name
            logger.info(f"激活工具集: {name}")

    def get_active_tools(self) -> List[ToolDefinition]:
        """获取当前激活的工具列表"""
        if self._active_toolset and self._active_toolset in self._toolsets:
            toolset = self._toolsets[self._active_toolset]
            return [
                self._tools[name]
                for name in toolset.tool_names
                if name in self._tools and self._tools[name].enabled
            ]

        # 默认返回所有已启用工具
        return [t for t in self._tools.values() if t.enabled]

    # ─── 工具执行 ────────────────────────────────────────

    def execute(self, tool_name: str, **kwargs) -> ToolResult:
        """
        执行工具。

        安全守卫流程：
        1. 检查工具存在性
        2. 检查启用状态
        3. 检查安全等级（dangerous/critical 需要特殊模式）
        4. 执行并记录指标
        """
        tool = self._tools.get(tool_name)
        if not tool:
            return ToolResult(tool_name=tool_name, success=False,
                              error=f"工具不存在: {tool_name}")

        if not tool.enabled:
            return ToolResult(tool_name=tool_name, success=False,
                              error=f"工具已禁用: {tool_name}")

        # 安全守卫
        if tool.name in self._safety_overrides:
            return ToolResult(tool_name=tool_name, success=False,
                              error=f"安全覆盖: 工具 [{tool_name}] 被安全系统禁用")

        if tool.safety_level == SafetyLevel.CRITICAL and self.mode != "full":
            return ToolResult(tool_name=tool_name, success=False,
                              error=f"极高危工具需要 full 模式: {tool_name}")

        # 执行
        start = time.time()
        try:
            if tool.callable_fn:
                output = tool.callable_fn(**kwargs)
            else:
                output = self._mock_tool_call(tool_name, kwargs)

            duration = (time.time() - start) * 1000
            tool.call_count += 1
            tool.total_duration_ms += duration
            tool.last_called = time.time()

            result = ToolResult(
                tool_name=tool_name,
                success=True,
                output=output,
                duration_ms=round(duration, 2),
            )

        except Exception as e:
            duration = (time.time() - start) * 1000
            tool.call_count += 1
            tool.error_count += 1
            tool.total_duration_ms += duration
            tool.last_called = time.time()

            logger.error(f"工具执行失败 [{tool_name}]: {e}")
            result = ToolResult(
                tool_name=tool_name,
                success=False,
                error=str(e),
                duration_ms=round(duration, 2),
            )

        # 记录执行历史
        self._execution_history.append({
            "tool": tool_name,
            "success": result.success,
            "duration_ms": result.duration_ms,
            "timestamp": time.time(),
        })
        if len(self._execution_history) > 200:
            self._execution_history = self._execution_history[-200:]

        return result

    def _mock_tool_call(self, tool_name: str, params: dict) -> str:
        """Mock 工具调用（开发/演示用）"""
        return (
            f"[工具执行结果: {tool_name}]\n"
            f"参数: {json.dumps(params, ensure_ascii=False)[:200]}\n"
            f"状态: 模拟执行成功\n"
            f"（当前为 Mock 模式，实际工具需要注册可执行函数）"
        )

    # ─── Function Calling Schema ─────────────────────────

    def get_function_schemas(self, toolset: str = None) -> List[Dict]:
        """
        导出 OpenAI Function Calling 格式的工具 Schema。

        融合 hermes-agent 的 tool schema 生成逻辑。
        """
        if toolset and toolset in self._toolsets:
            tools = [
                self._tools[n]
                for n in self._toolsets[toolset].tool_names
                if n in self._tools and self._tools[n].enabled
            ]
        else:
            tools = self.get_active_tools()

        schemas = []
        for tool in tools:
            properties = {}
            required = []
            for pname, pinfo in tool.parameters.items():
                ptype = pinfo.get("type", "string") if isinstance(pinfo, dict) else "string"
                desc = pinfo.get("description", "") if isinstance(pinfo, dict) else ""

                type_map = {"str": "string", "int": "integer",
                            "float": "number", "bool": "boolean"}
                json_type = type_map.get(ptype, ptype)

                properties[pname] = {"type": json_type}
                if desc:
                    properties[pname]["description"] = desc

                if isinstance(pinfo, dict) and pinfo.get("required", False):
                    required.append(pname)

            schemas.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": {
                        "type": "object",
                        "properties": properties,
                        "required": required,
                    }
                }
            })

        return schemas

    # ─── 内置工具 ─────────────────────────────────────────

    def _register_builtin_tools(self):
        """注册内置工具"""
        builtins = [
            # 记忆管理
            ("memory_search", "搜索认知金库中的知识",
             ToolCategory.MEMORY, SafetyLevel.SAFE,
             {"query": {"type": "str", "required": True, "description": "搜索关键词"}}),
            ("memory_store", "存储知识到认知金库",
             ToolCategory.MEMORY, SafetyLevel.MODERATE,
             {"content": {"type": "str", "required": True}, "domain": {"type": "str"}}),
            # 自进化
            ("evolve_skill", "触发技能自进化",
             ToolCategory.EVOLUTION, SafetyLevel.MODERATE,
             {"skill_id": {"type": "str", "required": True}, "reason": {"type": "str"}}),
            ("analyze_growth", "分析自身成长轨迹",
             ToolCategory.EVOLUTION, SafetyLevel.SAFE,
             {"days": {"type": "int"}}),
            # 训练
            ("train_skill", "启动分布式训练任务",
             ToolCategory.TRAINING, SafetyLevel.MODERATE,
             {"tasks": {"type": "str", "required": True}, "mode": {"type": "str"}}),
            ("distill_knowledge", "知识蒸馏（强模型→弱模型）",
             ToolCategory.TRAINING, SafetyLevel.MODERATE,
             {"task": {"type": "str", "required": True}}),
            # 通信
            ("send_notification", "发送通知到用户平台",
             ToolCategory.COMMUNICATION, SafetyLevel.SAFE,
             {"message": {"type": "str", "required": True}, "platform": {"type": "str"}}),
            # 系统
            ("system_status", "获取系统全局状态",
             ToolCategory.SYSTEM, SafetyLevel.SAFE, {}),
            ("adjust_budget", "调整预算上限",
             ToolCategory.SYSTEM, SafetyLevel.DANGEROUS,
             {"amount": {"type": "float", "required": True}}),
            # 技能市场
            ("skill_search", "搜索技能市场",
             ToolCategory.SKILL_HUB, SafetyLevel.SAFE,
             {"query": {"type": "str", "required": True}}),
            ("skill_install", "安装技能",
             ToolCategory.SKILL_HUB, SafetyLevel.DANGEROUS,
             {"skill_id": {"type": "str", "required": True}}),
            # 数据分析
            ("analyze_data", "分析数据并生成洞察",
             ToolCategory.DATA_ANALYSIS, SafetyLevel.SAFE,
             {"data": {"type": "str", "required": True}, "analysis_type": {"type": "str"}}),
            # 网络搜索
            ("web_search", "搜索互联网获取信息",
             ToolCategory.WEB_SEARCH, SafetyLevel.SAFE,
             {"query": {"type": "str", "required": True}, "max_results": {"type": "int"}}),
        ]

        for name, desc, cat, safety, params in builtins:
            self.register(
                name=name, description=desc, category=cat,
                safety_level=safety, parameters=params,
                source="builtin", tags=[cat.value],
            )

    def _register_builtin_toolsets(self):
        """注册内置工具集"""
        self.register_toolset(
            "consciousness", "自主意识运行所需工具",
            ["memory_search", "memory_store", "evolve_skill",
             "analyze_growth", "train_skill", "system_status"],
            auto_include=True,
        )
        self.register_toolset(
            "learning", "自主学习工具集",
            ["web_search", "memory_search", "memory_store",
             "analyze_data", "train_skill", "distill_knowledge"],
        )
        self.register_toolset(
            "evolution", "自主进化工具集",
            ["evolve_skill", "skill_search", "skill_install",
             "analyze_growth", "train_skill"],
        )
        self.register_toolset(
            "communication", "多平台通信工具集",
            ["send_notification"],
        )

    # ─── 统计 ──────────────────────────────────────────

    def get_stats(self) -> dict:
        """获取编排器统计"""
        by_category = {}
        for t in self._tools.values():
            cat = t.category.value
            by_category[cat] = by_category.get(cat, 0) + 1

        total_calls = sum(t.call_count for t in self._tools.values())
        total_errors = sum(t.error_count for t in self._tools.values())
        top_tools = sorted(
            [(t.name, t.call_count) for t in self._tools.values() if t.call_count > 0],
            key=lambda x: x[1], reverse=True,
        )[:10]

        return {
            "total_tools": len(self._tools),
            "enabled_tools": sum(1 for t in self._tools.values() if t.enabled),
            "total_toolsets": len(self._toolsets),
            "mode": self.mode,
            "by_category": by_category,
            "total_calls": total_calls,
            "total_errors": total_errors,
            "error_rate": round(total_errors / total_calls, 3) if total_calls else 0,
            "top_tools": top_tools,
        }


    def _register_hermes_tools(self):
        """V4.0: 桥接 hermes-agent 的生产级工具"""
        try:
            from hermes_bridge.tool_bridge import HermesToolBridge
            bridge = HermesToolBridge()
            if bridge.is_available():
                self._hermes_tool_count = bridge.register_to_orchestrator(self)
                logger.info(f"✅ Hermes 工具桥接完成 | {self._hermes_tool_count} 个工具")
            else:
                logger.info("Hermes 不可用, 使用内置 Mock 工具")
        except Exception as e:
            logger.debug(f"Hermes 工具桥接跳过: {e}")


# ========================================================================
# 独立运行测试
# ========================================================================

if __name__ == "__main__":
    orch = ToolOrchestrator(mode="full")

    # 测试执行
    result = orch.execute("memory_search", query="量子计算")
    print(f"执行结果: {result}")

    # 测试 Schema 导出
    schemas = orch.get_function_schemas()
    print(f"\n工具 Schema ({len(schemas)} 个):")
    for s in schemas[:3]:
        print(f"  - {s['function']['name']}: {s['function']['description']}")

    print(f"\n统计: {json.dumps(orch.get_stats(), indent=2, ensure_ascii=False)}")
