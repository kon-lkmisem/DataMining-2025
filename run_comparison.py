"""
단일 에이전트 vs 멀티 에이전트 비교 테스트
"""
import asyncio
import argparse
import json
import time
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import OUTPUT_DIR
from src.graph.builder import build_agent_graph, get_initial_state
from src.graph.nodes import init_components
from src.multi.orchestrator import run_multi_agent_workflow


async def run_single_agent_test(task: str, url: str) -> dict:
    """단일 에이전트 테스트"""
    print("\n" + "=" * 50)
    print("[SINGLE AGENT TEST]")
    print("=" * 50)
    
    start_time = time.time()
    
    browser = init_components()
    graph = build_agent_graph()
    initial_state = get_initial_state(task, url, max_iterations=10)
    
    result = ""
    success = False
    iterations = 0
    
    try:
        await browser.launch()
        await browser.navigate(url)
        
        async for state in graph.astream(initial_state):
            for node_name, node_output in state.items():
                if node_name == "execute":
                    iterations = node_output.get("iteration", 0)
                    if node_output.get("is_complete"):
                        result = node_output.get("result", "")
                        success = True
                        
    except Exception as e:
        result = f"Error: {str(e)}"
    finally:
        try:
            await browser.close()
        except:
            pass
    
    elapsed_time = time.time() - start_time
    
    return {
        "success": success,
        "result": result,
        "iterations": iterations,
        "time_seconds": round(elapsed_time, 2)
    }


async def run_multi_agent_test(task: str) -> dict:
    """멀티 에이전트 테스트"""
    print("\n" + "=" * 50)
    print("[MULTI AGENT TEST]")
    print("=" * 50)
    
    start_time = time.time()
    
    try:
        result = await run_multi_agent_workflow(task)
        success = result.get("is_complete", False)
        final_answer = result.get("final_answer", "")
        subtask_count = len(result.get("subtasks", []))
        success_count = sum(1 for r in result.get("worker_results", []) if r.get("success"))
    except Exception as e:
        success = False
        final_answer = f"Error: {str(e)}"
        subtask_count = 0
        success_count = 0
    
    elapsed_time = time.time() - start_time
    
    return {
        "success": success,
        "result": final_answer[:500],  # 길이 제한
        "subtasks": subtask_count,
        "successful_subtasks": success_count,
        "time_seconds": round(elapsed_time, 2)
    }


async def run_comparison_test(scenario: dict):
    """비교 테스트 실행"""
    print("\n" + "=" * 60)
    print(f"테스트 #{scenario['id']}: {scenario['name']}")
    print(f"설명: {scenario['description']}")
    print("=" * 60)
    
    # 단일 에이전트 테스트
    single_result = await run_single_agent_test(
        scenario['single_agent']['task'],
        scenario['single_agent']['url']
    )
    
    # 멀티 에이전트 테스트
    multi_result = await run_multi_agent_test(
        scenario['multi_agent']['task']
    )
    
    # 결과 비교
    print("\n" + "-" * 60)
    print("비교 결과")
    print("-" * 60)
    print(f"{'항목':<20} {'단일 에이전트':<20} {'멀티 에이전트':<20}")
    print("-" * 60)
    print(f"{'성공 여부':<20} {str(single_result['success']):<20} {str(multi_result['success']):<20}")
    print(f"{'소요 시간':<20} {str(single_result['time_seconds'])+'초':<20} {str(multi_result['time_seconds'])+'초':<20}")
    print(f"{'반복/서브태스크':<20} {str(single_result['iterations'])+'회':<20} {str(multi_result.get('subtasks', 0))+'개':<20}")
    print("-" * 60)
    print(f"예상: {scenario['expected']}")
    
    return {
        "scenario": scenario['name'],
        "single": single_result,
        "multi": multi_result
    }


def main():
    parser = argparse.ArgumentParser(description="단일 vs 멀티 에이전트 비교 테스트")
    parser.add_argument("--scenario", "-s", type=int, help="특정 시나리오 번호 (1-6)")
    parser.add_argument("--all", "-a", action="store_true", help="모든 시나리오 테스트")
    args = parser.parse_args()
    
    # 시나리오 로드
    scenario_file = os.path.join(os.path.dirname(__file__), "data", "comparison_scenarios.json")
    with open(scenario_file, "r", encoding="utf-8") as f:
        scenarios = json.load(f)
    
    if args.all:
        for scenario in scenarios:
            asyncio.run(run_comparison_test(scenario))
    elif args.scenario:
        scenario = next((s for s in scenarios if s['id'] == args.scenario), None)
        if scenario:
            asyncio.run(run_comparison_test(scenario))
        else:
            print(f"시나리오 {args.scenario}를 찾을 수 없습니다.")
    else:
        print("사용법:")
        print("  python run_comparison.py -s 1    # 시나리오 1 실행")
        print("  python run_comparison.py -a      # 모든 시나리오 실행")
        print("\n사용 가능한 시나리오:")
        for s in scenarios:
            print(f"  {s['id']}. {s['name']}: {s['description']}")


if __name__ == "__main__":
    main()
