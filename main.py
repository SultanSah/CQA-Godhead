#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CQA-Godhead V4.0 -- Main Entry Point (Silicon Deity Engine)

V4.0: Autonomous Consciousness | Hermes Agent Runner | Tool Orchestration
       Multi-Platform Gateway (14) | Skill Hub | Session Management

Usage:
    python main.py              # Interactive mode select
    python main.py --cli        # CLI
    python main.py --gateway    # FastAPI gateway
    python main.py --web        # Web Management Console (V4.0)
    python main.py --admin      # V4.0: Admin Console (alias for --web)
    python main.py --daemon     # Consciousness daemon
    python main.py --train X    # Set training goal
    python main.py --hermes X   # V4.0: Run Agent task
    python main.py --platform-gateway
    python main.py --stack      # Start web + REST + platform gateway
    python main.py --platforms  # V4.0: Show platform status
    python main.py --test       # Self-test
    python main.py --status     # Diagnostics

Project: CQA-Godhead
Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah. All rights reserved.
"""

import sys
import os
import argparse
import json
import subprocess


def _configure_stdio() -> None:
    """Prefer UTF-8 stdio so Windows console encoding does not crash startup logs."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


_configure_stdio()

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

LOGO = """
   ================================================================
   |                                                                |
   |     CQA-Godhead V4.0 -- Silicon Deity Engine                   |
   |     Autonomous Consciousness Fully Awakened                    |
   |     Hermes Agent Runner Integrated                             |
   |     Developed by Taixu Chaos Limited / Sultan Sah              |
   |                                                                |
   ================================================================
"""


# ========================================================================
# System Diagnostics
# ========================================================================

def check_dependency(name):
    try:
        __import__(name)
        return True, "OK"
    except ImportError:
        return False, "MISSING"


def show_status():
    print(LOGO)
    print("  System Diagnostics V4.0")
    print("  " + "=" * 50)

    deps = [("Python", sys.version.split()[0], True)]
    optional = ["openai", "anthropic", "litellm", "fastapi", "uvicorn",
                "rich", "prompt_toolkit", "chromadb", "docker"]
    for dep in optional:
        available, icon = check_dependency(dep)
        deps.append((dep, icon, available))
    for name, ver, ok in deps:
        print(f"  {name:20s} {ver}")

    # V4.0: Hermes 状态
    print("  " + "-" * 50)
    try:
        from hermes_bridge import get_hermes_runtime_status, is_hermes_available, get_hermes_root
        if is_hermes_available():
            runtime = get_hermes_runtime_status()
            print(f"  {'Hermes Agent':20s} ✅ Available")
            print(f"  {'Hermes Path':20s} {get_hermes_root()}")
            print(f"  {'Hermes Source':20s} {runtime.get('source')}")
            print(f"  {'Hermes Home':20s} {runtime.get('home')}")
        else:
            print(f"  {'Hermes Agent':20s} ❌ Not Found")
    except Exception:
        print(f"  {'Hermes Agent':20s} ❌ Error")
    print("  " + "=" * 50)
    try:
        from core.config import settings
        providers = ", ".join(settings.get_available_providers()) or "None"
        print(f"  API Keys: {providers}")
        print(f"  Critic: {settings.default_critic_model}")
        print(f"  Generator: {settings.default_generator_model}")
        print(f"  Budget: ${settings.max_budget_usd}")
        evo = "Enabled" if settings.evolution_enabled else "Disabled"
        con = "Enabled" if settings.consciousness_enabled else "Disabled"
        learn = "Enabled" if settings.autonomous_learning_enabled else "Disabled"
        autoevo = "Enabled" if settings.autonomous_evolution_enabled else "Disabled"
        print(f"  Evolution: {evo}")
        print(f"  Consciousness: {con}")
        print(f"  Auto Learning: {learn}")
        print(f"  Auto Evolution: {autoevo}")
        print(f"  Autonomy Mode: {settings.autonomy_mode}")
        print(f"  Daily Budget: ${settings.max_daily_evolution_budget_usd}")
    except Exception as e:
        print(f"  Config load failed: {e}")
    print("  " + "=" * 50)


# ========================================================================
# Kernel Self-Test
# ========================================================================

def run_self_test():
    print(LOGO)
    print("  Running CQA-Godhead V4.0 kernel self-test...\n")
    results = []

    # Test 1: Config
    try:
        from core.config import settings
        assert settings is not None
        assert isinstance(settings.max_budget_usd, float)
        results.append(("Config Center", True, "settings loaded OK"))
    except Exception as e:
        results.append(("Config Center", False, str(e)))

    # Test 2: Router
    try:
        from core.router import EconomicRouter
        router = EconomicRouter(budget_usd=1.0)
        dispatch = router.dispatch("test task")
        assert dispatch is not None
        results.append(("Economic Router", True, f"dispatch -> {dispatch.model.name}"))
    except Exception as e:
        results.append(("Economic Router", False, str(e)))

    # Test 3: Synthesizer
    try:
        from core.synthesizer import AdversarialSynthesizer
        synth = AdversarialSynthesizer(max_iterations=2, passing_score=8.5)
        result = synth.run_synthesis("test task")
        assert result is not None
        results.append(("Adversarial Synthesizer", True, f"iter={result.iterations}, converged={result.is_converged}"))
    except Exception as e:
        results.append(("Adversarial Synthesizer", False, str(e)))

    # Test 4: Evolver
    try:
        from core.evolver import SkillEvolver
        evolver = SkillEvolver(confirmation_required=False)
        evolver.record_execution("test_skill", success=True, latency_ms=50)
        proposals = evolver.post_execution_analysis("test_skill", {"success": False, "error": "test", "output": ""})
        assert isinstance(proposals, list)
        results.append(("Skill Evolver", True, f"proposals: {len(proposals)}"))
    except Exception as e:
        results.append(("Skill Evolver", False, str(e)))

    # Test 5: Vault
    try:
        from memory.vault import CognitiveVault
        vault = CognitiveVault(base_dir="./test_output_tmp")
        stats = vault.get_stats()
        assert "sft_entries" in stats
        results.append(("Cognitive Vault", True, f"fingerprints: {stats['unique_fingerprints']}"))
        import shutil
        shutil.rmtree("./test_output_tmp", ignore_errors=True)
    except Exception as e:
        results.append(("Cognitive Vault", False, str(e)))

    # Test 6: Skill Registry
    try:
        from skills.registry import SkillRegistry
        from skills.built_in import load_built_in_skills
        reg = SkillRegistry()
        load_built_in_skills(reg)
        names = reg.get_skill_names()
        assert len(names) >= 5
        results.append(("Skill Registry", True, f"skills: {len(names)}"))
    except Exception as e:
        results.append(("Skill Registry", False, str(e)))

    # Test 7: Finance Skills
    try:
        from skills.built_in.finance import calculate_npv, calculate_irr
        npv_result = json.loads(calculate_npv(0.08, [-100000, 30000, 35000, 40000, 45000]))
        assert npv_result["status"] == "success"
        irr_result = json.loads(calculate_irr([-100000, 30000, 35000, 40000, 45000]))
        assert irr_result["status"] == "success"
        results.append(("Finance Skills", True, f"NPV={npv_result['value']}"))
    except Exception as e:
        results.append(("Finance Skills", False, str(e)))

    # Test 8: Quality Monitor
    try:
        from skills.quality_monitor import QualityMonitor
        qm = QualityMonitor()
        qm.record_tool_call("test_tool", True, 100)
        stats = qm.get_stats()
        assert stats["tracked_tools"] == 1
        results.append(("Quality Monitor", True, "tracking OK"))
    except Exception as e:
        results.append(("Quality Monitor", False, str(e)))

    # Test 9: Multi-Agent
    try:
        from core.multi_agent import MultiAgentOrchestrator, AgentRole, ConsensusStrategy
        orch = MultiAgentOrchestrator()
        agent = orch.hire(AgentRole.ARCHITECT)
        assert agent is not None
        collab = orch.collaborate(
            "test collaboration",
            roles=[AgentRole.ARCHITECT, AgentRole.CRITIC],
            consensus=ConsensusStrategy.BEST_SCORE,
        )
        assert collab.consensus_score > 0
        results.append(("Multi-Agent Orchestrator", True, f"consensus={collab.consensus_score}"))
    except Exception as e:
        results.append(("Multi-Agent Orchestrator", False, str(e)))

    # Test 10: Distributed Trainer
    try:
        from core.distributed_trainer import DistributedTrainer, TrainingTask, TrainingMode, ModelModality
        trainer = DistributedTrainer(budget_usd=5.0)
        tasks_t = [TrainingTask("t1", "test instruction", ModelModality.GENERAL, difficulty=5)]
        report = trainer.train(tasks_t, mode=TrainingMode.DATA_PARALLEL)
        assert report.completed_tasks > 0
        results.append(("Distributed Trainer", True, f"completed={report.completed_tasks}"))
    except Exception as e:
        results.append(("Distributed Trainer", False, str(e)))

    # Test 11 (V3→V4): Consciousness
    try:
        from core.consciousness import AutonomousConsciousness
        consciousness = AutonomousConsciousness()
        goal = consciousness.set_training_goal("test goal", target_domains=["reasoning"])
        assert goal is not None
        assert goal.learning_path
        # V4.0: 测试训练意图解析
        intent = consciousness.parse_training_intent("学习Python高级编程")
        assert "domains" in intent
        stats = consciousness.get_stats()
        assert stats["active_goals"] >= 1
        results.append(("V4 Consciousness", True, f"goal set, intent parsed, path={len(goal.learning_path)}"))
    except Exception as e:
        results.append(("V4 Consciousness", False, str(e)))

    # Test 12 (V3→V4): Tool Orchestrator
    try:
        from core.tool_orchestrator import ToolOrchestrator
        tool_orch = ToolOrchestrator(mode="full")
        tools = tool_orch.list_tools()
        assert len(tools) >= 10
        schemas = tool_orch.get_function_schemas()
        assert len(schemas) >= 10
        result_t = tool_orch.execute("system_status")
        assert result_t.success
        results.append(("V4 Tool Orchestrator", True, f"tools={len(tools)}, schemas={len(schemas)}"))
    except Exception as e:
        results.append(("V4 Tool Orchestrator", False, str(e)))

    # Test 13 (V3→V4): Session Manager
    try:
        from core.session_manager import SessionManager
        sm = SessionManager("./test_data_tmp/state.db")
        sid = sm.create_session("test", model="gpt-4o")
        sm.add_message(sid, "user", "test message")
        msgs = sm.get_messages(sid)
        assert len(msgs) == 1
        search_results = sm.search_messages("test")
        sm.end_session(sid)
        sm.close()
        import shutil
        shutil.rmtree("./test_data_tmp", ignore_errors=True)
        results.append(("V4 Session Manager", True, f"FTS results={len(search_results)}"))
    except Exception as e:
        results.append(("V4 Session Manager", False, str(e)))

    # Test 14 (V4.0): Hermes Bridge
    try:
        from hermes_bridge import is_hermes_available, get_hermes_root
        available = is_hermes_available()
        if available:
            root = get_hermes_root()
            assert root.exists()
            results.append(("V4 Hermes Bridge", True, f"path={root}"))
        else:
            results.append(("V4 Hermes Bridge", True, "not installed (degraded OK)"))
    except Exception as e:
        results.append(("V4 Hermes Bridge", False, str(e)))

    # Test 15 (V4.0): Agent Runner
    try:
        from hermes_bridge.agent_runner import GodheadAgentRunner
        runner = GodheadAgentRunner(max_iterations=5)
        stats = runner.get_stats()
        assert "total_tasks" in stats
        results.append(("V4 Agent Runner", True, f"hermes={'yes' if runner._hermes_available else 'no'}"))
    except Exception as e:
        results.append(("V4 Agent Runner", False, str(e)))

    # Test 16 (V4.0): Gateway Bridge
    try:
        from hermes_bridge.gateway_bridge import HermesGatewayBridge
        gw = HermesGatewayBridge()
        platforms = gw.get_supported_platforms()
        assert len(platforms) >= 14
        status = gw.get_platform_status()
        assert len(status) >= 14
        results.append(("V4 Gateway Bridge", True, f"platforms={len(platforms)}"))
    except Exception as e:
        results.append(("V4 Gateway Bridge", False, str(e)))

    # Output results
    print("\n  " + "=" * 60)
    print("  Self-Test Results V4.0")
    print("  " + "=" * 60)
    passed = 0
    for name, ok, detail in results:
        icon = "[PASS]" if ok else "[FAIL]"
        print(f"  {icon} {name:35s} {detail[:45]}")
        if ok:
            passed += 1
    total = len(results)
    print("  " + "=" * 60)
    status = " -- ALL PASSED!" if passed == total else ""
    print(f"  Result: {passed}/{total} passed{status}")
    print("  " + "=" * 60)
    return passed == total


# ========================================================================
# Interactive Menu
# ========================================================================

def interactive_menu():
    print(LOGO)
    print("  Select run mode:\n")
    print("    [1] CLI (Interactive)")
    print("    [2] Gateway (FastAPI REST)")
    print("    [3] Kernel Self-Test")
    print("    [4] System Diagnostics")
    print("    [5] Telegram Bot")
    print("    [6] Discord Bot")
    print("    [7] Web Management Console (V4.0)")
    print("    [8] Consciousness Daemon")
    print("    [9] Set Training Goal")
    print("    [A] Run Agent Task (V4.0)")
    print("    [B] Platform Status (V4.0)")
    print("    [0] Exit\n")

    try:
        choice = input("  Enter option (0-9/A/B): ").strip().upper()
    except (EOFError, KeyboardInterrupt):
        print("\n  Exit.")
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
        run_daemon()
    elif choice == "9":
        goal_desc = input("  Enter training goal: ").strip()
        if goal_desc:
            run_training_goal(goal_desc)
    elif choice == "A":
        task = input("  Enter task for Agent: ").strip()
        if task:
            run_agent_task(task)
    elif choice == "B":
        show_platforms()
    elif choice == "0":
        print("  Exit. Silicon Eternal.")
    else:
        print(f"  Invalid option: {choice}")


# ========================================================================
# V4.0: Daemon Mode
# ========================================================================

def run_daemon():
    print(LOGO)
    print("  Starting Autonomous Consciousness Daemon (V4.0)...")
    print("  AI will self-learn, self-evolve, and self-upgrade.")
    print("  Agent Runner: Real tool execution enabled.")
    print("  Press Ctrl+C to stop.\n")

    from interfaces.agent_sdk import GodheadSDK
    sdk = GodheadSDK()
    sdk.start_consciousness()

    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n  Stopping consciousness loop...")
        sdk.stop_consciousness()
        print("  Consciousness loop stopped. Silicon Eternal.")


def run_training_goal(description):
    print(LOGO)
    print(f"  Setting training goal: {description}")

    from interfaces.agent_sdk import GodheadSDK
    sdk = GodheadSDK()

    # V4.0: 使用训练意图解析
    result = sdk.analyze_training_content(description)

    print(f"\n  Goal ID: {result['goal_id']}")
    print(f"  Intent Analysis:")
    print(f"    Domains: {result['intent']['domains']}")
    print(f"    Target Score: {result['intent']['target_score']}")
    print(f"  Learning Path:")
    for step in result['learning_path']:
        print(f"    {step}")

    print(f"\n  Triggering consciousness wake-up...")
    sdk.trigger_wake()

    report = sdk.get_growth_report()
    print(f"\n  Growth Report:")
    print(f"    Average Capability: {report['capability_profile']['average']}/10")
    print(f"    Learning Sessions: {report['total_learning_sessions']}")
    print(f"    Evolution Cycles: {report['total_evolution_cycles']}")
    print(f"\n  {result['message']}")


def run_agent_task(task):
    """V4.0: 使用 Agent Runner 执行任务"""
    print(LOGO)
    print(f"  Running Agent Task: {task[:80]}...")

    from interfaces.agent_sdk import GodheadSDK
    sdk = GodheadSDK()
    result = sdk.run_task(task)

    print(f"\n  Result: {'✅ Success' if result['success'] else '❌ Failed'}")
    if result.get('output_preview'):
        print(f"  Output: {result['output_preview'][:300]}")
    if result.get('tools_used'):
        print(f"  Tools Used: {', '.join(result['tools_used'])}")
    print(f"  Duration: {result.get('duration_seconds', 0):.1f}s")
    if result.get('error'):
        print(f"  Error: {result['error']}")


def show_platforms():
    """V4.0: 显示通信平台状态"""
    print(LOGO)
    print("  Communication Platform Status (V4.0)")
    print("  " + "=" * 50)

    from hermes_bridge.gateway_bridge import HermesGatewayBridge
    gw = HermesGatewayBridge()
    status = gw.get_platform_status()

    icons = {"connected": "✅", "configured": "⚙️", "not_configured": "❌"}
    for platform, state in sorted(status.items()):
        icon = icons.get(state, "❓")
        print(f"  {icon} {platform:20s} {state}")

    print("  " + "=" * 50)
    print(f"  Total: {len(status)} platforms")


def run_platform_gateway():
    """Run the embedded Hermes platform gateway."""
    print(LOGO)
    print("  Starting Embedded Hermes Platform Gateway...")
    from interfaces.platform_gateway import start_platform_gateway
    return start_platform_gateway()


def run_stack():
    """Start the admin console, REST gateway, and Hermes platform gateway."""
    print(LOGO)
    print("  Starting full deployment stack...")

    commands = [
        ("REST Gateway", [sys.executable, "main.py", "--gateway"]),
        ("Admin Console", [sys.executable, "main.py", "--web"]),
        ("Platform Gateway", [sys.executable, "main.py", "--platform-gateway"]),
    ]
    processes = []

    try:
        for label, command in commands:
            proc = subprocess.Popen(command, cwd=PROJECT_ROOT)
            processes.append((label, proc))
            print(f"  [start] {label:17s} PID={proc.pid}")

        print("  REST Gateway:      http://127.0.0.1:8000")
        print("  Admin Console:     http://127.0.0.1:8080")
        print("  Webhook Health:    http://127.0.0.1:8644/health")
        print("  Press Ctrl+C to stop all processes.")

        import time

        while True:
            for label, proc in processes:
                code = proc.poll()
                if code is not None:
                    raise RuntimeError(f"{label} exited with code {code}")
            time.sleep(2)
    except KeyboardInterrupt:
        print("\n  Stopping deployment stack...")
    finally:
        for label, proc in reversed(processes):
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
            print(f"  [stop] {label}")


# ========================================================================
# Main Entry
# ========================================================================

def main():
    parser = argparse.ArgumentParser(
        description="CQA-Godhead V4.0 -- Silicon Deity Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Deployment modes:\n"
            "  Standalone:   python main.py --cli / --web / --gateway\n"
            "  Messaging:    python main.py --telegram / --discord\n"
            "  Consciousness: python main.py --daemon\n"
            "  Training:     python main.py --train \"learn quantum computing\"\n"
            "  Agent Task:   python main.py --hermes \"search AI trends\"\n"
            "  Platform GW:  python main.py --platform-gateway\n"
            "  Full Stack:   python main.py --stack\n"
            "  Platforms:    python main.py --platforms\n"
            "  SDK:          from interfaces.agent_sdk import GodheadSDK\n\n"
            "Project: CQA-Godhead"
        ),
    )
    parser.add_argument("--cli", action="store_true", help="Start interactive CLI")
    parser.add_argument("--gateway", action="store_true", help="Start FastAPI REST gateway")
    parser.add_argument("--web", action="store_true", help="Start Web Management Console")
    parser.add_argument("--admin", action="store_true", help="V4.0: Admin Console (alias for --web)")
    parser.add_argument("--telegram", action="store_true", help="Start Telegram Bot")
    parser.add_argument("--discord", action="store_true", help="Start Discord Bot")
    parser.add_argument("--test", action="store_true", help="Run kernel self-test")
    parser.add_argument("--status", action="store_true", help="Show diagnostics")
    parser.add_argument("--synth", type=str, help="Run synthesis task")
    # V4.0
    parser.add_argument("--daemon", action="store_true", help="V4.0: Consciousness daemon")
    parser.add_argument("--train", type=str, help="V4.0: Set training goal")
    parser.add_argument("--hermes", type=str, help="V4.0: Run Agent task")
    parser.add_argument("--platform-gateway", action="store_true", help="V4.0: Run embedded Hermes platform gateway")
    parser.add_argument("--stack", action="store_true", help="V4.0: Run admin console + REST gateway + platform gateway")
    parser.add_argument("--platforms", action="store_true", help="V4.0: Show platform status")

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
    elif args.web or args.admin:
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
    elif args.daemon:
        run_daemon()
    elif args.train:
        run_training_goal(args.train)
    elif args.hermes:
        run_agent_task(args.hermes)
    elif args.platform_gateway:
        run_platform_gateway()
    elif args.stack:
        run_stack()
    elif args.platforms:
        show_platforms()
    else:
        interactive_menu()


if __name__ == "__main__":
    main()
