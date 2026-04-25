"""
🌌 CQA-Godhead V4.0 — 统一配置中心 (Unified Configuration Center)

从 .env 文件和环境变量加载全局配置。
所有模块通过 `from core.config import settings` 获取配置。

V4.0: 增加 Hermes Agent Runner / 多平台通信 / 自主意识深化 配置。

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import os
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List

# 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ========================================================================
# .env 自动加载 (无第三方依赖)
# ========================================================================

def _load_dotenv(force: bool = False):
    """从项目根目录加载 .env 文件到 os.environ。"""
    env_path = PROJECT_ROOT / ".env"
    if not env_path.exists():
        return
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key, value = key.strip(), value.strip()
                # 去除引号
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                    value = value[1:-1]
                if key and (force or key not in os.environ):
                    os.environ[key] = value
    except Exception:
        pass

_load_dotenv()

# 确保项目根目录在 Python 搜索路径
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ========================================================================
# 全局设置数据类
# ========================================================================

@dataclass
class GodheadSettings:
    """CQA-Godhead 全局配置"""

    # --- API Keys ---
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    groq_api_key: str = ""
    together_api_key: str = ""
    deepseek_api_key: str = ""
    moonshot_api_key: str = ""

    # --- 模型配置 ---
    default_critic_model: str = "gpt-4o"
    default_generator_model: str = "llama-3-70b-instruct"
    openai_base_url: Optional[str] = None

    # --- 经济学约束 ---
    max_budget_usd: float = 10.0
    max_synthesis_iterations: int = 5
    passing_quality_score: float = 8.5

    # --- 进化引擎 ---
    evolution_enabled: bool = True
    max_evolution_depth: int = 10
    evolution_cooldown_seconds: int = 60

    # --- 存储路径 ---
    vault_storage_path: str = "./output"
    skill_storage_path: str = "./skills/evolved"

    # --- 网关 ---
    gateway_host: str = "0.0.0.0"
    gateway_port: int = 8000

    # --- 日志 ---
    log_level: str = "INFO"

    # --- 多智能体 ---
    max_concurrent_agents: int = 8
    default_consensus: str = "best_score"

    # --- 分布式训练 ---
    trainer_budget_usd: float = 5.0
    default_training_mode: str = "data_parallel"

    # --- 通信工具 ---
    telegram_bot_token: str = ""
    discord_bot_token: str = ""
    web_chat_port: int = 8080

    # --- 🧠 自主意识 (V4.0) ---
    consciousness_enabled: bool = True
    consciousness_wake_interval: int = 3600       # 自主唤醒间隔(秒)
    autonomous_learning_enabled: bool = True      # 允许自主学习
    autonomous_evolution_enabled: bool = True     # 允许自主进化
    max_daily_evolution_budget_usd: float = 2.0   # 每日自主进化预算

    # --- 工具生态 (V4.0) ---
    toolset_mode: str = "full"                    # 工具集模式 (full/safe/minimal)
    skill_hub_enabled: bool = True                # 技能市场
    github_skill_taps: str = ""                   # GitHub 技能源(逗号分隔)

    # --- 会话管理 (V4.0) ---
    session_db_path: str = "./data/state.db"      # 会话数据库路径
    session_fts_enabled: bool = True              # 全文检索

    # --- V4.0: Hermes Agent Runner ---
    hermes_agent_path: str = ""                   # hermes-agent 目录路径(空=自动检测)
    hermes_home_path: str = "./data/hermes_home"  # Hermes runtime state inside the repo
    agent_max_iterations: int = 30               # Agent 最大迭代数
    agent_default_model: str = ""                 # Agent 默认模型(空=自动选择)
    agent_default_provider: str = ""              # Agent 默认 Provider
    autonomy_mode: str = "governed"               # governed / experimental

    # --- V4.0: 多平台通信 ---
    whatsapp_bridge_url: str = ""
    slack_bot_token: str = ""
    slack_app_token: str = ""
    signal_cli_path: str = ""
    imap_server: str = ""
    dingtalk_app_key: str = ""
    feishu_app_id: str = ""
    wecom_corp_id: str = ""
    matrix_homeserver: str = ""
    mattermost_url: str = ""
    webhook_enabled: bool = True
    webhook_port: int = 8644
    webhook_route_name: str = "cqa"
    webhook_secret: str = ""

    def __post_init__(self):
        """从环境变量覆盖默认值"""
        self.openai_api_key = os.getenv("OPENAI_API_KEY", self.openai_api_key)
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY", self.anthropic_api_key)
        self.groq_api_key = os.getenv("GROQ_API_KEY", self.groq_api_key)
        self.together_api_key = os.getenv("TOGETHER_API_KEY", self.together_api_key)
        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY", self.deepseek_api_key)
        self.moonshot_api_key = os.getenv("MOONSHOT_API_KEY", self.moonshot_api_key)

        self.default_critic_model = os.getenv("GODHEAD_CRITIC_MODEL", self.default_critic_model)
        self.default_generator_model = os.getenv("GODHEAD_GENERATOR_MODEL", self.default_generator_model)
        self.openai_base_url = os.getenv("OPENAI_BASE_URL", self.openai_base_url)

        self.max_budget_usd = float(os.getenv("GODHEAD_MAX_BUDGET_USD", self.max_budget_usd))
        self.max_synthesis_iterations = int(os.getenv("GODHEAD_MAX_ITERATIONS", self.max_synthesis_iterations))
        self.passing_quality_score = float(os.getenv("GODHEAD_PASSING_SCORE", self.passing_quality_score))

        self.evolution_enabled = os.getenv("GODHEAD_EVOLUTION_ENABLED", "true").lower() == "true"
        self.max_evolution_depth = int(os.getenv("GODHEAD_MAX_EVOLUTION_DEPTH", self.max_evolution_depth))

        self.vault_storage_path = os.getenv("VAULT_STORAGE_PATH", self.vault_storage_path)
        self.skill_storage_path = os.getenv("SKILL_STORAGE_PATH", self.skill_storage_path)

        self.gateway_host = os.getenv("GODHEAD_GATEWAY_HOST", self.gateway_host)
        self.gateway_port = int(os.getenv("GODHEAD_GATEWAY_PORT", self.gateway_port))

        self.log_level = os.getenv("GODHEAD_LOG_LEVEL", self.log_level)

        self.max_concurrent_agents = int(os.getenv("GODHEAD_MAX_AGENTS", self.max_concurrent_agents))
        self.default_consensus = os.getenv("GODHEAD_DEFAULT_CONSENSUS", self.default_consensus)
        self.trainer_budget_usd = float(os.getenv("GODHEAD_TRAINER_BUDGET", self.trainer_budget_usd))
        self.default_training_mode = os.getenv("GODHEAD_TRAINING_MODE", self.default_training_mode)

        self.telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", self.telegram_bot_token)
        self.discord_bot_token = os.getenv("DISCORD_BOT_TOKEN", self.discord_bot_token)
        self.web_chat_port = int(os.getenv("GODHEAD_WEB_PORT", self.web_chat_port))

        # V4.0 自主意识
        self.consciousness_enabled = os.getenv("GODHEAD_CONSCIOUSNESS", "true").lower() == "true"
        self.consciousness_wake_interval = int(os.getenv("GODHEAD_WAKE_INTERVAL", self.consciousness_wake_interval))
        self.autonomous_learning_enabled = os.getenv("GODHEAD_AUTO_LEARN", "true").lower() == "true"
        self.autonomous_evolution_enabled = os.getenv("GODHEAD_AUTO_EVOLVE", "true").lower() == "true"
        self.max_daily_evolution_budget_usd = float(os.getenv("GODHEAD_DAILY_BUDGET", self.max_daily_evolution_budget_usd))

        # V4.0 工具生态
        self.toolset_mode = os.getenv("GODHEAD_TOOLSET_MODE", self.toolset_mode)
        self.skill_hub_enabled = os.getenv("GODHEAD_SKILL_HUB", "true").lower() == "true"
        self.github_skill_taps = os.getenv("GODHEAD_GITHUB_TAPS", self.github_skill_taps)

        # V4.0 会话管理
        self.session_db_path = os.getenv("GODHEAD_SESSION_DB", self.session_db_path)
        self.session_fts_enabled = os.getenv("GODHEAD_SESSION_FTS", "true").lower() == "true"

        # V4.0 Hermes Agent Runner
        self.hermes_agent_path = os.getenv("HERMES_AGENT_PATH", self.hermes_agent_path)
        self.hermes_home_path = os.getenv("HERMES_HOME", self.hermes_home_path)
        self.agent_max_iterations = int(os.getenv("GODHEAD_AGENT_MAX_ITER", self.agent_max_iterations))
        self.agent_default_model = os.getenv("GODHEAD_AGENT_MODEL", self.agent_default_model)
        self.agent_default_provider = os.getenv("GODHEAD_AGENT_PROVIDER", self.agent_default_provider)
        self.autonomy_mode = os.getenv("GODHEAD_AUTONOMY_MODE", self.autonomy_mode)

        # V4.0 多平台通信
        self.whatsapp_bridge_url = os.getenv("WHATSAPP_BRIDGE_URL", self.whatsapp_bridge_url)
        self.slack_bot_token = os.getenv("SLACK_BOT_TOKEN", self.slack_bot_token)
        self.slack_app_token = os.getenv("SLACK_APP_TOKEN", self.slack_app_token)
        self.signal_cli_path = os.getenv("SIGNAL_CLI_PATH", self.signal_cli_path)
        self.dingtalk_app_key = os.getenv("DINGTALK_APP_KEY", self.dingtalk_app_key)
        self.feishu_app_id = os.getenv("FEISHU_APP_ID", self.feishu_app_id)
        self.wecom_corp_id = os.getenv("WECOM_CORP_ID", self.wecom_corp_id)
        self.matrix_homeserver = os.getenv("MATRIX_HOMESERVER", self.matrix_homeserver)
        self.mattermost_url = os.getenv("MATTERMOST_URL", self.mattermost_url)
        self.webhook_enabled = os.getenv("WEBHOOK_ENABLED", "true" if self.webhook_enabled else "false").lower() == "true"
        self.webhook_port = int(os.getenv("WEBHOOK_PORT", self.webhook_port))
        self.webhook_route_name = os.getenv("WEBHOOK_ROUTE_NAME", self.webhook_route_name)
        self.webhook_secret = os.getenv("WEBHOOK_SECRET", self.webhook_secret)

    def reload_from_env(self):
        """重新从当前环境变量与 .env 刷新配置。"""
        _load_dotenv(force=True)
        refreshed = type(self)()
        self.__dict__.update(refreshed.__dict__)
        return self

    def has_any_api_key(self) -> bool:
        """检查是否配置了至少一个 API Key"""
        return any([self.openai_api_key, self.anthropic_api_key,
                     self.groq_api_key, self.together_api_key])

    def get_available_providers(self) -> list:
        """返回已配置 API Key 的提供商列表"""
        providers = []
        if self.openai_api_key:
            providers.append("openai")
        if self.anthropic_api_key:
            providers.append("anthropic")
        if self.groq_api_key:
            providers.append("groq")
        if self.together_api_key:
            providers.append("together")
        if self.deepseek_api_key:
            providers.append("deepseek")
        if self.moonshot_api_key:
            providers.append("moonshot")
        return providers

    def validate(self) -> List[str]:
        """验证配置合法性，返回警告列表"""
        warnings = []
        if self.max_budget_usd <= 0:
            warnings.append("预算必须大于 0")
        if not 0 <= self.passing_quality_score <= 10:
            warnings.append("合格线必须在 0-10 范围内")
        if not 1 <= self.gateway_port <= 65535:
            warnings.append("网关端口超出范围 (1-65535)")
        if self.max_synthesis_iterations < 1:
            warnings.append("最大迭代次数必须 >= 1")
        if self.max_evolution_depth < 1:
            warnings.append("进化深度必须 >= 1")
        return warnings

    def to_dict(self) -> dict:
        """导出为字典 (隐藏敏感信息)"""
        return {
            "api_keys_configured": self.get_available_providers(),
            "critic_model": self.default_critic_model,
            "generator_model": self.default_generator_model,
            "max_budget_usd": self.max_budget_usd,
            "max_iterations": self.max_synthesis_iterations,
            "passing_score": self.passing_quality_score,
            "evolution_enabled": self.evolution_enabled,
            "vault_path": self.vault_storage_path,
            "log_level": self.log_level,
            "max_concurrent_agents": self.max_concurrent_agents,
            "default_consensus": self.default_consensus,
            "trainer_budget_usd": self.trainer_budget_usd,
            "default_training_mode": self.default_training_mode,
            # V4.0
            "consciousness_enabled": self.consciousness_enabled,
            "consciousness_wake_interval": self.consciousness_wake_interval,
            "autonomous_learning": self.autonomous_learning_enabled,
            "autonomous_evolution": self.autonomous_evolution_enabled,
            "daily_evolution_budget": self.max_daily_evolution_budget_usd,
            "toolset_mode": self.toolset_mode,
            "skill_hub_enabled": self.skill_hub_enabled,
            "session_fts": self.session_fts_enabled,
            # V4.0
            "hermes_agent_path": self.hermes_agent_path or "(auto-detect)",
            "hermes_home_path": self.hermes_home_path,
            "agent_max_iterations": self.agent_max_iterations,
            "agent_default_model": self.agent_default_model or "(auto)",
            "autonomy_mode": self.autonomy_mode,
            "platforms": {
                "telegram": bool(self.telegram_bot_token),
                "discord": bool(self.discord_bot_token),
                "slack": bool(self.slack_bot_token and self.slack_app_token),
                "webhook": self.webhook_enabled,
            },
            "webhook_port": self.webhook_port,
            "webhook_route_name": self.webhook_route_name,
        }


# 全局单例
settings = GodheadSettings()
