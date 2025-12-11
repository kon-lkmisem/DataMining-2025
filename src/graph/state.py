"""
WebVoyager Agent State
LangGraph 에이전트 상태 정의
"""
from typing import TypedDict, List, Optional, Any
from dataclasses import dataclass


class ElementInfo(TypedDict):
    """인터랙티브 요소 정보"""
    id: int
    tag: str
    text: str
    bbox: dict  # x, y, width, height
    selector: str
    attributes: dict


class ActionInfo(TypedDict):
    """액션 정보"""
    action_type: str  # Click, Type, Scroll, Navigate, Finish
    target: Optional[int]  # element id
    value: Optional[str]  # text to type or url to navigate
    reasoning: str  # LLM의 추론


class AgentState(TypedDict):
    """WebVoyager 에이전트 상태"""
    # 태스크 정보
    task: str
    start_url: str
    
    # 현재 상태
    current_url: str
    screenshot_path: str
    annotated_screenshot_path: str
    elements: List[ElementInfo]
    
    # 액션 관련
    action_history: List[ActionInfo]
    current_action: Optional[ActionInfo]
    
    # 제어 정보
    iteration: int
    max_iterations: int
    is_complete: bool
    error: Optional[str]
    
    # 결과
    result: Optional[str]
