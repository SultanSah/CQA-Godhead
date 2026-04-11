#!/usr/bin/env python3
"""
🌌 CQA-Godhead V2.1 — 主入口 (Main Entry Point)

硅基成神引擎 — Silicon Deity Engine

Usage:
    python main.py              # 交互式模式选择
    python main.py --cli        # 命令行交互
    python main.py --gateway    # FastAPI 网关
    python main.py --test       # 内核自检
    python main.py --status     # 系统诊断

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import sys
import os
import argparse
import json

# 确保项目根目录在 Python 搜索路径
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


LOGO = r"""
   ╔══════════════════════════════════════════════════════════════╗
   ║                                                              ║
   ║      ██████╗  ██████╗  █████╗        ██████╗ ██████╗         ║
   ║     ██╔════╝ ██╔═══██╗██╔══██╗      ██╔════╝ ██╔══██╗       ║
   ║     ██║      ██║   ██║███████║ ████╗██║  ███╗██║  ██║        ║
   ║     ██║      ██║▄▄ ██║██╔══██║ ╚═══╝██║   ██║██║  ██║       ║
   ║     ╚██████╗ ╚██████╔╝██║  ██║      ╚██████╔╝██████╔╝       ║
   ║      ╚═════╝  ╚══▀▀═╝ ╚═╝  ╚═╝       ╚═════╝ ╚═════╝       ║
   ║                                                              ║
   ║       ☤ 硅基成神引擎 V2.1 — Silicon Deity Engine ☤           ║
   ║       Developed by Taixu Chaos Limited / Sultan Sah          ║
   ╚══════════════════════════════════════════════════════════════╝
"""


# ========================================================================
# 系统诊断
# ========================================================================

def check_dependency(name: str) -> tuple:
    """检查依赖可用性"""
    try:
        __import__(name)
        return True, "✅"
    except ImportError:
        return False, "❌"


def show_status():
    """显示系统诊断面板"""
    print(LOGO)
    print("  ╔════════════════════════════════════════╗")
    print("  ║         系统诊断面板                    ║")
    print("  ╠════════════════════════════════════════╣")

    deps = [
        ("Python", sys.version.split()[0], True),
    ]

    optional = ["openai", "anthropic", "litellm", "fastapi", "uvicorn",
                "rich", "prompt_toolkit", "chromadb", "docker"]
    for dep in optional:
        available, icon = check_dependency(dep)
        deps.append((dep, icon, available))

    for name, ver, ok in deps:
        status = f"  ║  {name:20s} {ver}"
        print(status)

    print("  ╠════════════════════════════════════════╣")

    # 配置信息
    try:
        from core.config import settings
        print(f"  ║  API Keys: {', '.join(settings.get_available_providers()) or '未配置'}")
        print(f"  ║  审查官: {settings.default_critic_model}")
        print(f"  ║  生成器: {settings.default_generator_model}")
        print(f"  ║  预算: ${settings.max_budget_usd}")
        print(f"  ║  进化引擎: {'启用' if settings.evolution_enabled else '禁用'}")
    except Exception as e:
        print(f"  ║  配置加载失败: {e}")

    print("  ╚════════════════════════════════════════╝")


# ========================================================================
# 内核自检
# ========================================================================

def run_self_test() -> bool:
    """运行内核自检"""
    print(LOGO)
    print("  ⚙️  运行 CQA-Godhead 内核自检...\n")

    results = []

    # 测试 1: 配置中心
    try:
        from core.config import settings
        assert settings is not None
        assert isinstance(settings.max_budget_usd, float)
        results.append(("配置中心 (Config)", True, "settings 加载正常"))
    except Exception as e:
        results.append(("配置中心 (Config)", False, str(e)))

    # 测试 2: 经济学路由器
    try:
        from core.router import EconomicRouter
        router = EconomicRouter(budget_usd=1.0)
        dispatch = router.dispatch("设计离岸信托架构")
        assert dispatch is not None
        assert dispatch.model is not None
        results.append(("经济学路由器 (Router)", True, f"调度 → {dispatch.model.name}"))
    except Exception as e:
        results.append(("经济学路由器 (Router)", False, str(e)))

    # 测试 3: 对抗合成引擎
    try:
        from core.synthesizer import AdversarialSynthesizer
        synth = AdversarialSynthesizer(max_iterations=2, passing_score=8.5)
        result = synth.run_synthesis("测试任务")
        assert result is not None
        assert hasattr(result, "quality_score")
        results.append(("对抗合成引擎 (Synthesizer)", True, f"迭代={result.iterations}, 收敛={result.is_converged}"))
    except Exception as e:
        results.append(("对抗合成引擎 (Synthesizer)", False, str(e)))

    # 测试 4: 自进化引擎
    try:
        from core.evolver import SkillEvolver, EvolutionMode
        evolver = SkillEvolver(confirmation_required=False)
        evolver.record_execution("test_skill", success=True, latency_ms=50)
        proposals = evolver.post_execution_analysis("test_skill", {"success": False, "error": "test", "output": ""})
        assert isinstance(proposals, list)
        results.append(("自进化引擎 (Evolver)", True, f"提案数: {len(proposals)}"))
    except Exception as e:
        results.append(("自进化引擎 (Evolver)", False, str(e)))

    # 测试 5: 认知金库
    try:
        from memory.vault import CognitiveVault
        vault = CognitiveVault(base_dir="./test_output_tmp")
        stats = vault.get_stats()
        assert "sft_entries" in stats
        results.append(("认知金库 (Vault)", True, f"指纹数: {stats['unique_fingerprints']}"))
        # 清理
        import shutil
        shutil.rmtree("./test_output_tmp", ignore_errors=True)
    except Exception as e:
        results.append(("认知金库 (Vault)", False, str(e)))

    # 测试 6: 技能注册表
    try:
        from skills.registry import SkillRegistry
        from skills.built_in import load_built_in_skills
        reg = SkillRegistry()
        load_built_in_skills(reg)
        names = reg.get_skill_names()
        assert len(names) >= 5
        results.append(("技能注册表 (Registry)", True, f"技能数: {len(names)} → {names}"))
    except Exception as e:
        results.append(("技能注册表 (Registry)", False, str(e)))

    # 测试 7: 内置技能验证
    try:
        from skills.built_in.finance import calculate_npv, calculate_irr
        npv_result = json.loads(calculate_npv(0.08, [-100000, 30000, 35000, 40000, 45000]))
        assert npv_result["status"] == "success"
        irr_result = json.loads(calculate_irr([-100000, 30000, 35000, 40000, 45000]))
        assert irr_result["status"] == "success"
        results.append(("金融法宝验证", True, f"NPV={npv_result['value']}, IRR={irr_result.get('value_percentage', 'N/A')}"))
    except Exception as e:
        results.append(("金融法宝验证", False, str(e)))

    # 测试 8: 质量监控
    try:
        from skills.quality_monitor import QualityMonitor
        qm = QualityMonitor()
        qm.record_tool_call("test_tool", True, 100)
        stats = qm.get_stats()
        assert stats["tracked_tools"] == 1
        results.append(("质量监控 (QualityMonitor)", True, "追踪正常"))
    except Exception as e:
        results.append(("质量监控 (QualityMonitor)", False, str(e)))

    # 测试 9: 多智能体编排引擎
    try:
        from core.multi_agent import MultiAgentOrchestrator, AgentRole, ConsensusStrategy
        orch = MultiAgentOrchestrator()
        agent = orch.hire(AgentRole.ARCHITECT)
        assert agent is not None
        collab = orch.collaborate(
            "测试协作任务",
            roles=[AgentRole.ARCHITECT, AgentRole.CRITIC],
            consensus=ConsensusStrategy.BEST_SCORE,
        )
        assert collab.consensus_score > 0
        results.append(("多智能体编排 (MultiAgent)", True, f"协作完成, 共识分={collab.consensus_score}"))
    except Exception as e:
        results.append(("多智能体编排 (MultiAgent)", False, str(e)))

    # 测试 10: 分布式训练协调器
    try:
        from core.distributed_trainer import DistributedTrainer, TrainingTask, TrainingMode, ModelModality
        trainer = DistributedTrainer(budget_usd=5.0)
        tasks_t = [
            TrainingTask("t1", "测试训练指令", ModelModality.GENERAL, difficulty=5),
        ]
        report = trainer.train(tasks_t, mode=TrainingMode.DATA_PARALLEL)
        assert report.completed_tasks > 0
        results.append(("分布式训练 (Trainer)", True, f"完成={report.completed_tasks}, 模型={report.models_used}"))
    except Exception as e:
        results.append(("分布式训练 (Trainer)", False, str(e)))

    # 输出结果
    print("\n  ╔════════════════════════════════════════════════════════════╗")
    print("  ║                    自检结果                               ║")
    print("  ╠════════════════════════════════════════════════════════════╣")

    passed = 0
    for name, ok, detail in results:
        icon = "✅" if ok else "❌"
        print(f"  ║ {icon} {name:30s} {detail[:40]}")
        if ok:
            passed += 1

    total = len(results)
    print("  ╠════════════════════════════════════════════════════════════╣")
    print(f"  ║  结果: {passed}/{total} 通过" + (" — 全部通过 ✨" if passed == total else ""))
    print("  ╚════════════════════════════════════════════════════════════╝")

    return passed == total


# ========================================================================
# 交互式菜单
# ========================================================================

def interactive_menu():
    """交互式模式选择"""
    print(LOGO)
    print("  请选择运行模式:\n")
    print("    [1] 🗡️  交互式 CLI (剑决模式)")
    print("    [2] 🌐  启动网关 (FastAPI REST)")
    print("    [3] 🔧  内核自检")
    print("    [4] 📊  系统诊断")
    print("    [5] 🤖  Telegram Bot")
    print("    [6] 💬  Discord Bot")
    print("    [7] 🖥️   Web Chat 界面")
    print("    [8] 🚪  退出\n")

    try:
        choice = input("  请输入选项 (1-8): ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n  退出。")
        return

    if choice == "1":
        from interfaces.cli import run_cli
        run_cli()
    elif choice == "2":
        from interfaces.gateway import start_gateway
        from core.config import settings
        start_gateway(host=settings.gateway_host, port=settings.gateway_port)
    elif choice == "3":
        success = run_self_test()
        sys.exit(0 if success else 1)
    elif choice == "4":
        show_status()
    elif choice == "5":
        from interfaces.telegram_bot import start_telegram_bot
        start_telegram_bot()
    elif choice == "6":
        from interfaces.discord_bot import start_discord_bot
        start_discord_bot()
    elif choice == "7":
        from interfaces.web_chat import start_web_chat
        start_web_chat()
    elif choice == "8":
        print("  退出。硅基永恒。")
    else:
        print(f"  ❌ 无效选项: {choice}")


# ========================================================================
# 主入口
# ========================================================================

def main():
    parser = argparse.ArgumentParser(
        description="CQA-Godhead V2.1 — 硅基成神引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "部署模式:\n"
            "  独立运行：  python main.py --cli / --web / --gateway\n"
            "  通信整合：  python main.py --telegram / --discord\n"
            "  SDK 接入：  from interfaces.agent_sdk import GodheadSDK\n\n"
            "Repository: https://github.com/SultanSah/CQA-Godhead"
        ),
    )
    parser.add_argument("--cli", action="store_true", help="启动交互式 CLI")
    parser.add_argument("--gateway", action="store_true", help="启动 FastAPI REST 网关")
    parser.add_argument("--web", action="store_true", help="启动 Web Chat 界面")
    parser.add_argument("--telegram", action="store_true", help="启动 Telegram Bot")
    parser.add_argument("--discord", action="store_true", help="启动 Discord Bot")
    parser.add_argument("--test", action="store_true", help="运行内核自检")
    parser.add_argument("--status", action="store_true", help="显示系统诊断")
    parser.add_argument("--synth", type=str, help="直接运行合成任务")

    args = parser.parse_args()

    if args.test:
        success = run_self_test()
        sys.exit(0 if success else 1)
    elif args.status:
        show_status()
    elif args.cli:
        from interfaces.cli import run_cli
        run_cli()
    elif args.gateway:
        from interfaces.gateway import start_gateway
        from core.config import settings
        start_gateway(host=settings.gateway_host, port=settings.gateway_port)
    elif args.web:
        from interfaces.web_chat import start_web_chat
        start_web_chat()
    elif args.telegram:
        from interfaces.telegram_bot import start_telegram_bot
        start_telegram_bot()
    elif args.discord:
        from interfaces.discord_bot import start_discord_bot
        start_discord_bot()
    elif args.synth:
        from interfaces.agent_sdk import GodheadSDK
        sdk = GodheadSDK()
        result = sdk.synthesize(args.synth)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        interactive_menu()


if __name__ == "__main__":
    main()

