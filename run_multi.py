"""
WebVoyager Multi-Agent - Main Entry Point
Supervisor-Worker 기반 멀티에이전트 실행
"""
import asyncio
import argparse
import os
import sys

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import OUTPUT_DIR
from src.multi.orchestrator import run_multi_agent_workflow


async def run_multi_agent(task: str):
    """
    멀티에이전트 실행
    
    Args:
        task: 복합 태스크 설명
    """
    print("=" * 60)
    print("WebVoyager Multi-Agent System")
    print("=" * 60)
    print(f"Task: {task}")
    print(f"Output Dir: {OUTPUT_DIR}")
    print("=" * 60)
    
    # output 디렉토리 생성
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    try:
        # 멀티에이전트 워크플로우 실행
        result = await run_multi_agent_workflow(task)
        
        print("\n" + "=" * 60)
        print("Multi-Agent Finished")
        print("=" * 60)
        
        # 결과 출력
        print("\n[Subtask Results]")
        print("-" * 40)
        for wr in result.get("worker_results", []):
            status = "✓" if wr.get("success") else "✗"
            print(f"{status} {wr.get('task', 'Unknown')}")
            print(f"   Result: {wr.get('result', 'N/A')[:100]}")
        
        print("\n" + "-" * 40)
        print("[Final Answer]")
        print("-" * 40)
        print(result.get("final_answer", "No answer"))
        print("-" * 40)
        
    except KeyboardInterrupt:
        print("\n[Multi-Agent interrupted by user]")
    except Exception as e:
        print(f"\n[Error] {e}")
        import traceback
        traceback.print_exc()
    
    print("\n[Done]")


def main():
    parser = argparse.ArgumentParser(
        description="WebVoyager Multi-Agent - Supervisor-Worker based parallel web agent"
    )
    parser.add_argument(
        "--task", "-t",
        type=str,
        required=True,
        help="Complex task description to complete"
    )
    
    args = parser.parse_args()
    
    # 비동기 실행
    asyncio.run(run_multi_agent(args.task))


if __name__ == "__main__":
    main()
