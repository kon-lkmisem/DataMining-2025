"""
Multi-Agent State
멀티에이전트 시스템 상태 정의
"""
import operator
from typing import TypedDict, List, Optional, Annotated


class SubTask(TypedDict):
    """서브태스크 정의"""
    id: int
    task: str
    url: str
    status: str  # pending, running, completed, failed
    result: Optional[str]


class WorkerResult(TypedDict):
    """Worker 실행 결과"""
    subtask_id: int
    task: str
    success: bool
    result: str
    screenshots: List[str]


class MultiAgentState(TypedDict):
    """멀티에이전트 전체 상태"""
    # 입력
    main_task: str
    
    # Supervisor 분해 결과
    subtasks: List[SubTask]
    
    # Worker 결과 (Annotated로 자동 병합)
    worker_results: Annotated[List[WorkerResult], operator.add]
    
    # 최종 결과
    final_answer: str
    
    # 제어
    is_complete: bool
    error: Optional[str]
