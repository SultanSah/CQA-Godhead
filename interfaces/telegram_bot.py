"""
🌌 CQA-Godhead V2.1 — Telegram Bot 接口

通过 Telegram Bot 与神格引擎交互。
支持命令: /start, /synth, /skills, /status, /collaborate, /help

依赖: pip install python-telegram-bot

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import sys
import os
import json
import logging
import asyncio

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

logger = logging.getLogger("CQA-Godhead.Telegram")

# 尝试导入 python-telegram-bot
try:
    from telegram import Update, BotCommand
    from telegram.ext import (
        Application, CommandHandler, MessageHandler,
        filters, ContextTypes,
    )
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    logger.warning("python-telegram-bot 未安装。运行: pip install python-telegram-bot")


# ========================================================================
# Telegram Bot
# ========================================================================

class GodheadTelegramBot:
    """
    CQA-Godhead Telegram Bot

    命令:
      /start       — 欢迎信息
      /help        — 帮助菜单
      /synth <任务> — 启动对抗合成
      /skills      — 列出技能
      /status      — 系统状态
      /collaborate <任务> — 多Agent 协作
      (直接发文字)  — 自动合成
    """

    def __init__(self, token: str):
        self.token = token
        self._sdk = None

    def _get_sdk(self):
        if self._sdk is None:
            from interfaces.agent_sdk import GodheadSDK
            self._sdk = GodheadSDK()
        return self._sdk

    # ─── 命令处理 ────────────────────────────────────────

    async def cmd_start(self, update: 'Update', context: 'ContextTypes.DEFAULT_TYPE'):
        """欢迎信息"""
        welcome = (
            "☤ *CQA-Godhead V2.1 — 硅基成神引擎*\n\n"
            "欢迎接入神格协议。我是你的 AI 进化助手。\n\n"
            "🔮 *可用命令:*\n"
            "/synth `<任务>` — 启动对抗合成飞轮\n"
            "/skills — 查看已注册技能\n"
            "/status — 系统诊断\n"
            "/collaborate `<任务>` — 多智能体协作\n"
            "/help — 帮助\n\n"
            "💡 也可以直接发送任意文字，我会自动执行合成。\n\n"
            "_代码即律法, 进化即法道, 数据即资本_"
        )
        await update.message.reply_text(welcome, parse_mode="Markdown")

    async def cmd_help(self, update: 'Update', context: 'ContextTypes.DEFAULT_TYPE'):
        """帮助菜单"""
        help_text = (
            "📖 *CQA-Godhead 命令手册*\n\n"
            "1️⃣ `/synth 设计离岸信托架构`\n"
            "   启动 Generator↔Critic 对抗合成\n\n"
            "2️⃣ `/skills`\n"
            "   列出所有已注册的技能\n\n"
            "3️⃣ `/status`\n"
            "   查看引擎状态/预算/模型池\n\n"
            "4️⃣ `/collaborate 分析全球GDP趋势`\n"
            "   聘用多个 AI 协作完成任务\n\n"
            "5️⃣ 直接发送文字\n"
            "   自动作为合成任务执行\n"
        )
        await update.message.reply_text(help_text, parse_mode="Markdown")

    async def cmd_synth(self, update: 'Update', context: 'ContextTypes.DEFAULT_TYPE'):
        """对抗合成"""
        task = " ".join(context.args) if context.args else ""
        if not task:
            await update.message.reply_text("⚠️ 请提供任务描述。例如:\n`/synth 设计离岸信托架构`", parse_mode="Markdown")
            return

        await update.message.reply_text(f"⚙️ 启动合成飞轮...\n📋 任务: _{task}_", parse_mode="Markdown")

        try:
            sdk = self._get_sdk()
            result = sdk.synthesize(task)

            response = (
                f"✅ *合成完成*\n\n"
                f"📊 评分: {result.get('quality_score', 'N/A')}/10\n"
                f"🔄 迭代: {result.get('iterations', 'N/A')}\n"
                f"✨ 收敛: {'是' if result.get('converged') else '否'}\n\n"
                f"📝 *输出预览:*\n"
                f"`{str(result.get('content', ''))[:500]}`"
            )
            await update.message.reply_text(response, parse_mode="Markdown")
        except Exception as e:
            await update.message.reply_text(f"❌ 合成失败: {e}")

    async def cmd_skills(self, update: 'Update', context: 'ContextTypes.DEFAULT_TYPE'):
        """技能列表"""
        try:
            sdk = self._get_sdk()
            stats = sdk.registry.get_stats()
            skills_list = "\n".join(
                f"  • `{sid}` ({info['domain']})"
                for sid, info in stats.get("skills", {}).items()
            )
            response = (
                f"📜 *已注册技能 ({stats['total_skills']} 个)*\n\n"
                f"{skills_list}\n\n"
                f"🏷️ 域: {', '.join(stats.get('domains', []))}"
            )
            await update.message.reply_text(response, parse_mode="Markdown")
        except Exception as e:
            await update.message.reply_text(f"❌ 获取技能失败: {e}")

    async def cmd_status(self, update: 'Update', context: 'ContextTypes.DEFAULT_TYPE'):
        """系统状态"""
        try:
            sdk = self._get_sdk()
            status = sdk.get_status()
            response = (
                f"📊 *CQA-Godhead 系统状态*\n\n"
                f"版本: `{status.get('version', 'N/A')}`\n"
                f"技能数: {status.get('skills', {}).get('total_skills', 0)}\n"
                f"路由器模型: {status.get('router', {}).get('available_models', 0)} 可用\n"
                f"金库: {json.dumps(status.get('vault', {}), ensure_ascii=False)[:200]}"
            )
            await update.message.reply_text(response, parse_mode="Markdown")
        except Exception as e:
            await update.message.reply_text(f"❌ 获取状态失败: {e}")

    async def cmd_collaborate(self, update: 'Update', context: 'ContextTypes.DEFAULT_TYPE'):
        """多Agent 协作"""
        task = " ".join(context.args) if context.args else ""
        if not task:
            await update.message.reply_text("⚠️ 请提供任务描述。例如:\n`/collaborate 分析全球GDP趋势`", parse_mode="Markdown")
            return

        await update.message.reply_text(f"🤝 启动多智能体协作...\n📋 任务: _{task}_", parse_mode="Markdown")

        try:
            sdk = self._get_sdk()
            result = sdk.collaborate(task=task, roles=["architect", "critic", "analyst"])
            response = (
                f"🏆 *协作完成*\n\n"
                f"📊 共识分: {result.get('consensus_score', 'N/A')}/10\n"
                f"👥 参与: {result.get('agents_involved', 'N/A')} AI\n\n"
                f"📝 *输出:*\n`{str(result.get('output_preview', ''))[:500]}`"
            )
            await update.message.reply_text(response, parse_mode="Markdown")
        except Exception as e:
            await update.message.reply_text(f"❌ 协作失败: {e}")

    async def handle_text(self, update: 'Update', context: 'ContextTypes.DEFAULT_TYPE'):
        """处理普通文本 → 自动合成"""
        task = update.message.text.strip()
        if not task:
            return

        await update.message.reply_text(f"⚙️ 自动合成中...\n📋 _{task}_", parse_mode="Markdown")

        try:
            sdk = self._get_sdk()
            result = sdk.synthesize(task)
            score = result.get("quality_score", 0)
            converged = "✅ 收敛" if result.get("converged") else "⚠️ 未收敛"
            content = str(result.get("content", ""))[:800]

            response = f"📊 {score}/10 | {converged}\n\n{content}"
            await update.message.reply_text(response)
        except Exception as e:
            await update.message.reply_text(f"❌ 执行失败: {e}")

    # ─── 启动 ──────────────────────────────────────────────

    def run(self):
        """启动 Telegram Bot"""
        if not TELEGRAM_AVAILABLE:
            print("❌ python-telegram-bot 未安装。请运行: pip install python-telegram-bot")
            return

        if not self.token:
            print("❌ 未配置 TELEGRAM_BOT_TOKEN。请在 .env 文件中配置。")
            return

        print(f"🤖 启动 CQA-Godhead Telegram Bot...")
        print(f"   Token: {self.token[:10]}...{self.token[-5:]}")
        print(f"   请在 Telegram 中搜索你的 Bot 并发送 /start")

        app = Application.builder().token(self.token).build()

        # 注册命令
        app.add_handler(CommandHandler("start", self.cmd_start))
        app.add_handler(CommandHandler("help", self.cmd_help))
        app.add_handler(CommandHandler("synth", self.cmd_synth))
        app.add_handler(CommandHandler("skills", self.cmd_skills))
        app.add_handler(CommandHandler("status", self.cmd_status))
        app.add_handler(CommandHandler("collaborate", self.cmd_collaborate))

        # 普通文字 → 自动合成
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text))

        logger.info("Telegram Bot 已启动，等待消息...")
        app.run_polling(allowed_updates=Update.ALL_TYPES)


# ========================================================================
# 快捷启动
# ========================================================================

def start_telegram_bot(token: str = ""):
    """启动 Telegram Bot"""
    if not token:
        from core.config import settings
        token = getattr(settings, "telegram_bot_token", "") or os.getenv("TELEGRAM_BOT_TOKEN", "")

    bot = GodheadTelegramBot(token)
    bot.run()


if __name__ == "__main__":
    start_telegram_bot()
