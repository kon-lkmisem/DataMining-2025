"""
Multi-Agent Orchestrator
LangGraph 기반 멀티에이전트 오케스트레이션
AsyncIO 기반 병렬 실행
"""
import asyncio
from typing import Dict, Any, List

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.multi.state import MultiAgentState, WorkerResult
from src.multi.supervisor import SupervisorAgent
from src.multi.worker import WorkerAgent


# 전역 인스턴스
supervisor = SupervisorAgent()


def decompose_task(state: MultiAgentState) -> Dict[str, Any]:
    """
    Supervisor: 태스크 분해
    """
    main_task = state["main_task"]
    
    print("\n" + "=" * 60)
    print("[Supervisor] Decomposing task...")
    print("=" * 60)
    
    subtasks = supervisor.decompose_task(main_task)
    
    return {
        "subtasks": subtasks,
        "worker_results": []
    }


async def run_workers_parallel(subtasks: List[Dict]) -> List[WorkerResult]:
    """
    모든 Worker를 병렬로 실행
    
    Args:
        subtasks: 서브태스크 리스트
        
    Returns:
        모든 Worker 결과 리스트
    """
    print(f"\n[Orchestrator] Starting {len(subtasks)} workers in parallel...")
    
    # 각 서브태스크에 대해 Worker 생성 및 비동기 실행
    async def run_single_worker(subtask: Dict, worker_id: int) -> WorkerResult:
        worker = WorkerAgent(worker_id)
        return await worker.run(subtask)
    
    # asyncio.gather로 병렬 실행
    tasks = [
        run_single_worker(subtask, i) 
        for i, subtask in enumerate(subtasks)
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # 예외 처리
    processed_results = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            processed_results.append({
                "subtask_id": i,
                "task": subtasks[i].get("task", ""),
                "success": False,
                "result": f"Error: {str(result)}",
                "screenshots": []
            })
        else:
            processed_results.append(result)
    
    return processed_results


def synthesize_results(main_task: str, worker_results: List[WorkerResult]) -> str:
    """
    Supervisor: 결과 종합
    """
    print("\n" + "=" * 60)
    print("[Supervisor] Synthesizing results...")
    print("=" * 60)
    
    final_answer = supervisor.synthesize_results(main_task, worker_results)
    
    return final_answer


async def run_multi_agent_workflow(main_task: str) -> Dict[str, Any]:
    """
    멀티에이전트 워크플로우 실행
    
    Flow:
    1. Supervisor가 태스크 분해
    2. Worker들이 병렬로 서브태스크 실행
    3. Supervisor가 결과 종합
    
    Args:
        main_task: 복합 태스크 설명
        
    Returns:
        최종 결과 딕셔너리
    """
    # 1. 태스크 분해
    initial_state = {
        "main_task": main_task,
        "subtasks": [],
        "worker_results": [],
        "final_answer": "",
        "is_complete": False,
        "error": None
    }
    
    decompose_result = decompose_task(initial_state)
    subtasks = decompose_result["subtasks"]
    
    if not subtasks:
        return {
            "main_task": main_task,
            "final_answer": "Failed to decompose task into subtasks",
            "is_complete": False,
            "error": "No subtasks generated"
        }
    
    # 2. Worker 병렬 실행
    worker_results = await run_workers_parallel(subtasks)
    
    # 3. 결과 종합
    final_answer = synthesize_results(main_task, worker_results)
    
    return {
        "main_task": main_task,
        "subtasks": subtasks,
        "worker_results": worker_results,
        "final_answer": final_answer,
        "is_complete": True,
        "error": None
    }
