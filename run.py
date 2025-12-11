"""
WebVoyager Agent - Main Entry Point
LangGraph 기반 멀티모달 웹 에이전트 실행
"""
import asyncio
import argparse
import os
import sys

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import MAX_ITERATIONS, OUTPUT_DIR
from src.graph.builder import build_agent_graph, get_initial_state
from src.graph.nodes import init_components


async def run_agent(task: str, url: str, max_iter: int = None):
    """
    WebVoyager 에이전트 실행
    
    Args:
        task: 수행할 태스크
        url: 시작 URL
        max_iter: 최대 반복 횟수
    """
    max_iterations = max_iter or MAX_ITERATIONS
    
    print("=" * 60)
    print("WebVoyager Agent with LangGraph")
    print("=" * 60)
    print(f"Task: {task}")
    print(f"Start URL: {url}")
    print(f"Max Iterations: {max_iterations}")
    print(f"Output Dir: {OUTPUT_DIR}")
    print("=" * 60)
    
    # output 디렉토리 생성
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 컴포넌트 초기화 - browser 인스턴스 반환받음
    browser = init_components()
    
    # 그래프 빌드
    graph = build_agent_graph()
    
    # 초기 상태
    initial_state = get_initial_state(task, url, max_iterations)
    
    try:
        # 브라우저 시작
        print("\n[Starting browser...]")
        await browser.launch()
        
        # 시작 URL로 이동
        print(f"[Navigating to {url}...]")
        await browser.navigate(url)
        
        # 에이전트 실행
        print("\n[Running agent...]")
        final_state = None
        
        async for state in graph.astream(initial_state):
            # 각 노드의 출력 처리
            for node_name, node_output in state.items():
                if node_name == "execute":
                    iteration = node_output.get("iteration", 0)
                    is_complete = node_output.get("is_complete", False)
                    
                    print(f"\n--- Iteration {iteration} ---")
                    
                    if is_complete:
                        final_state = node_output
                        
        print("\n" + "=" * 60)
        print("Agent Finished")
        print("=" * 60)
        
        if final_state:
            print(f"Result: {final_state.get('result', 'No result')}")
            print(f"Total Iterations: {final_state.get('iteration', 0)}")
        
    except KeyboardInterrupt:
        print("\n[Agent interrupted by user]")
    except Exception as e:
        print(f"\n[Error] {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 브라우저 종료
        print("\n[Closing browser...]")
        await browser.close()
        print("[Done]")


def main():
    parser = argparse.ArgumentParser(
        description="WebVoyager Agent - LangGraph based multimodal web agent"
    )
    parser.add_argument(
        "--task", "-t",
        type=str,
        required=True,
        help="Task description to complete"
    )
    parser.add_argument(
        "--url", "-u",
        type=str,
        required=True,
        help="Starting URL"
    )
    parser.add_argument(
        "--max-iter", "-m",
        type=int,
        default=None,
        help=f"Maximum iterations (default: {MAX_ITERATIONS})"
    )
    
    args = parser.parse_args()
    
    # 비동기 실행
    asyncio.run(run_agent(args.task, args.url, args.max_iter))


if __name__ == "__main__":
    main()
