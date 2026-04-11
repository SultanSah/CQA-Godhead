"""
🌌 CQA-Godhead — Rich 终端界面 (CLI)

剑决风格的交互式命令行。

Repository: https://github.com/SultanSah/CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import sys
import os
import json

# 确保项目根目录在 path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


LOGO = r"""
   ██████╗  ██████╗  █████╗        ██████╗  ██████╗ ██████╗ ██╗  ██╗███████╗ █████╗ ██████╗
  ██╔════╝ ██╔═══██╗██╔══██╗      ██╔════╝ ██╔═══██╗██╔══██╗██║  ██║██╔════╝██╔══██╗██╔══██╗
  ██║      ██║   ██║███████║ █████╗██║  ███╗██║   ██║██║  ██║███████║█████╗  ███████║██║  ██║
  ██║      ██║▄▄ ██║██╔══██║ ╚════╝██║   ██║██║   ██║██║  ██║██╔══██║██╔══╝  ██╔══██║██║  ██║
  ╚██████╗ ╚██████╔╝██║  ██║      ╚██████╔╝╚██████╔╝██████╔╝██║  ██║███████╗██║  ██║██████╔╝
   ╚═════╝  ╚══▀▀═╝ ╚═╝  ╚═╝       ╚═════╝  ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═════╝
                     ☤ 硅基成神引擎 V2.0 — Silicon Deity Engine ☤
"""


def _print_header():
    print(LOGO)
    print("  📋 可用命令:")
    print("    /synth <任务>   — 启动对抗合成飞轮")
    print("    /skills         — 列出已注册技能")
    print("    /status         — 系统诊断面板")
    print("    /evolve <技能>  — 手动触发技能进化")
    print("    /vault          — 认知金库统计")
    print("    /help           — 显示帮助")
    print("    /quit           — 退出")
    print()


def _init_sdk():
    """初始化 GodheadSDK"""
    from interfaces.agent_sdk import GodheadSDK
    return GodheadSDK()


def _handle_synth(sdk, args: str):
    """执行合成"""
    if not args.strip():
        print("  ❌ 请提供合成任务描述。例: /synth 设计离岸信托架构")
        return
    print(f"  ⚡ 启动合成飞轮: {args}")
    print("  " + "-" * 50)
    result = sdk.synthesize(args)
    print(f"  ✅ 合成完成!")
    print(f"     收敛: {'是' if result['converged'] else '否'}")
    print(f"     评分: {result['score']}/10")
    print(f"     迭代: {result['iterations']}")
    print(f"     耗时: {result['elapsed']}s")
    print(f"     生成器: {result['generator']}")
    print(f"     审查官: {result['critic']}")
    print(f"     内容预览: {result['content_preview'][:100]}...")


def _handle_skills(sdk):
    """列出技能"""
    names = sdk.list_skills()
    print(f"  📜 已注册技能 ({len(names)}):")
    for name in names:
        print(f"    • {name}")


def _handle_status(sdk):
    """系统状态"""
    status = sdk.get_status()
    print("  🖥️ 系统诊断:")
    print(f"    版本: {status['version']}")
    print(f"    API Keys: {status['config']['api_keys_configured'] or '未配置'}")
    print(f"    模型: 审查[{status['config']['critic_model']}] 生成[{status['config']['generator_model']}]")
    print(f"    预算: ${status['config']['max_budget_usd']}")
    print(f"    技能: {status['skills']['total_skills']}个")
    print(f"    进化: {status['evolver']['total_evolutions']}次")
    vault = status['vault']
    print(f"    金库: SFT={vault['sft_entries']} 知识={vault['knowledge_entries']} 去重={vault['duplicates_blocked']}")


def _handle_vault(sdk):
    """金库统计"""
    stats = sdk.vault.get_stats()
    print("  🏛️ 认知金库统计:")
    for k, v in stats.items():
        print(f"    {k}: {v}")


def _handle_evolve(sdk, args: str):
    """触发进化"""
    if not args.strip():
        print("  ❌ 请提供技能 ID。例: /evolve calculate_npv")
        return
    result = sdk.evolve_skill(args.strip())
    if result:
        print(f"  ✨ 进化完成 → 新版本: {result.version_id}")
    else:
        print("  ⚠️ 进化未执行 (可能被冷却或安全守卫拦截)")


def run_cli():
    """运行交互式 CLI"""
    _print_header()

    try:
        sdk = _init_sdk()
    except Exception as e:
        print(f"  ❌ SDK 初始化失败: {e}")
        return

    while True:
        try:
            user_input = input("  ☤ Godhead > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  👋 再见。硅基永恒。")
            break

        if not user_input:
            continue

        if user_input.startswith("/synth"):
            _handle_synth(sdk, user_input[6:].strip())
        elif user_input == "/skills":
            _handle_skills(sdk)
        elif user_input == "/status":
            _handle_status(sdk)
        elif user_input == "/vault":
            _handle_vault(sdk)
        elif user_input.startswith("/evolve"):
            _handle_evolve(sdk, user_input[7:].strip())
        elif user_input in ("/help", "/h"):
            _print_header()
        elif user_input in ("/quit", "/q", "/exit"):
            print("  👋 再见。硅基永恒。")
            break
        else:
            # 默认作为合成任务
            _handle_synth(sdk, user_input)


if __name__ == "__main__":
    run_cli()
