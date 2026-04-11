"""
🌌 CQA-Godhead V2.1 — Discord Bot 接口

通过 Discord Bot 与神格引擎交互。
支持命令: !synth, !skills, !status, !collaborate, !help

依赖: pip install discord.py

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import sys
import os
import json
import logging

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

logger = logging.getLogger("CQA-Godhead.Discord")

# 尝试导入 discord.py
try:
    import discord
    from discord.ext import commands
    DISCORD_AVAILABLE = True
except ImportError:
    DISCORD_AVAILABLE = False
    logger.warning("discord.py 未安装。运行: pip install discord.py")


# ========================================================================
# Discord Bot
# ========================================================================

class GodheadDiscordBot:
    """
    CQA-Godhead Discord Bot

    命令 (前缀 !):
      !help        — 帮助菜单
      !synth <任务> — 启动对抗合成
      !skills      — 列出技能
      !status      — 系统状态
      !collaborate <任务> — 多Agent 协作
    """

    def __init__(self, token: str):
        self.token = token
        self._sdk = None

    def _get_sdk(self):
        if self._sdk is None:
            from interfaces.agent_sdk import GodheadSDK
            self._sdk = GodheadSDK()
        return self._sdk

    def run(self):
        """启动 Discord Bot"""
        if not DISCORD_AVAILABLE:
            print("❌ discord.py 未安装。请运行: pip install discord.py")
            return

        if not self.token:
            print("❌ 未配置 DISCORD_BOT_TOKEN。请在 .env 文件中配置。")
            return

        intents = discord.Intents.default()
        intents.message_content = True

        bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)
        sdk_getter = self._get_sdk

        @bot.event
        async def on_ready():
            print(f"🤖 CQA-Godhead Discord Bot 已上线: {bot.user}")
            logger.info(f"Discord Bot 已连接: {bot.user}")

        @bot.command(name="help")
        async def help_cmd(ctx):
            """帮助菜单"""
            embed = discord.Embed(
                title="☤ CQA-Godhead V2.1 — 命令手册",
                description="硅基成神引擎 Discord 接口",
                color=0x9B59B6,
            )
            embed.add_field(name="!synth <任务>", value="启动 Generator↔Critic 对抗合成", inline=False)
            embed.add_field(name="!skills", value="列出所有已注册技能", inline=False)
            embed.add_field(name="!status", value="查看引擎状态/预算/模型池", inline=False)
            embed.add_field(name="!collaborate <任务>", value="聘用多个 AI 协作完成任务", inline=False)
            embed.set_footer(text="代码即律法, 进化即法道, 数据即资本")
            await ctx.send(embed=embed)

        @bot.command(name="synth")
        async def synth_cmd(ctx, *, task: str = ""):
            """对抗合成"""
            if not task:
                await ctx.send("⚠️ 请提供任务描述。例如: `!synth 设计离岸信托架构`")
                return

            msg = await ctx.send(f"⚙️ 启动合成飞轮...\n📋 任务: *{task}*")

            try:
                sdk = sdk_getter()
                result = sdk.synthesize(task)
                score = result.get("quality_score", "N/A")
                iterations = result.get("iterations", "N/A")
                converged = "✅ 收敛" if result.get("converged") else "⚠️ 未收敛"
                content = str(result.get("content", ""))[:1000]

                embed = discord.Embed(
                    title="✅ 合成完成",
                    color=0x2ECC71 if result.get("converged") else 0xE74C3C,
                )
                embed.add_field(name="评分", value=f"{score}/10", inline=True)
                embed.add_field(name="迭代", value=str(iterations), inline=True)
                embed.add_field(name="状态", value=converged, inline=True)
                embed.add_field(name="输出预览", value=f"```{content[:500]}```", inline=False)
                await msg.edit(content=None, embed=embed)
            except Exception as e:
                await msg.edit(content=f"❌ 合成失败: {e}")

        @bot.command(name="skills")
        async def skills_cmd(ctx):
            """技能列表"""
            try:
                sdk = sdk_getter()
                stats = sdk.registry.get_stats()
                skills_list = "\n".join(
                    f"• `{sid}` ({info['domain']})"
                    for sid, info in stats.get("skills", {}).items()
                )
                embed = discord.Embed(
                    title=f"📜 已注册技能 ({stats['total_skills']} 个)",
                    description=skills_list or "暂无技能",
                    color=0x3498DB,
                )
                await ctx.send(embed=embed)
            except Exception as e:
                await ctx.send(f"❌ 获取技能失败: {e}")

        @bot.command(name="status")
        async def status_cmd(ctx):
            """系统状态"""
            try:
                sdk = sdk_getter()
                status = sdk.get_status()
                embed = discord.Embed(
                    title="📊 CQA-Godhead 系统状态",
                    color=0x1ABC9C,
                )
                embed.add_field(name="版本", value=status.get("version", "N/A"), inline=True)
                embed.add_field(name="技能", value=str(status.get("skills", {}).get("total_skills", 0)), inline=True)
                embed.add_field(name="模型", value=str(status.get("router", {}).get("available_models", 0)), inline=True)
                await ctx.send(embed=embed)
            except Exception as e:
                await ctx.send(f"❌ 获取状态失败: {e}")

        @bot.command(name="collaborate")
        async def collaborate_cmd(ctx, *, task: str = ""):
            """多Agent 协作"""
            if not task:
                await ctx.send("⚠️ 请提供任务描述。例如: `!collaborate 分析全球GDP趋势`")
                return

            msg = await ctx.send(f"🤝 启动多智能体协作...\n📋 任务: *{task}*")

            try:
                sdk = sdk_getter()
                result = sdk.collaborate(task=task, roles=["architect", "critic", "analyst"])
                embed = discord.Embed(title="🏆 协作完成", color=0xF39C12)
                embed.add_field(name="共识分", value=f"{result.get('consensus_score', 'N/A')}/10", inline=True)
                embed.add_field(name="参与AI", value=str(result.get("agents_involved", "N/A")), inline=True)
                preview = str(result.get("output_preview", ""))[:500]
                embed.add_field(name="输出", value=f"```{preview}```", inline=False)
                await msg.edit(content=None, embed=embed)
            except Exception as e:
                await msg.edit(content=f"❌ 协作失败: {e}")

        print(f"🤖 启动 CQA-Godhead Discord Bot...")
        bot.run(self.token)


# ========================================================================
# 快捷启动
# ========================================================================

def start_discord_bot(token: str = ""):
    """启动 Discord Bot"""
    if not token:
        from core.config import settings
        token = getattr(settings, "discord_bot_token", "") or os.getenv("DISCORD_BOT_TOKEN", "")

    bot = GodheadDiscordBot(token)
    bot.run()


if __name__ == "__main__":
    start_discord_bot()
