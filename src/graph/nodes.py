"""
WebVoyager LangGraph Nodes
에이전트 워크플로우 노드 정의
"""
import os
from typing import Dict, Any

from src.graph.state import AgentState
from src.browser.controller import BrowserController
from src.browser.annotator import ScreenshotAnnotator
from src.llm.vision import VisionModel
from src.actions.executor import ActionExecutor

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import OUTPUT_DIR


# 전역 인스턴스 (그래프 실행 중 공유)
browser: BrowserController = None
annotator: ScreenshotAnnotator = None
vision_model: VisionModel = None
executor: ActionExecutor = None


def init_components():
    """컴포넌트 초기화"""
    global browser, annotator, vision_model, executor
    browser = BrowserController()
    annotator = ScreenshotAnnotator()
    vision_model = VisionModel()
    executor = ActionExecutor(browser)
    return browser


def get_browser():
    """browser 인스턴스 반환"""
    return browser


async def capture_state(state: AgentState) -> Dict[str, Any]:
    """
    현재 브라우저 상태 캡처
    - 스크린샷 촬영
    - 인터랙티브 요소 추출
    - 어노테이션 생성
    """
    global browser, annotator
    
    iteration = state.get("iteration", 0)
    
    # 스크린샷 촬영
    screenshot_filename = f"screenshot_{iteration}.png"
    screenshot_path = await browser.screenshot(screenshot_filename)
    
    # 인터랙티브 요소 추출
    elements = await browser.get_interactive_elements()
    
    # 어노테이션 스크린샷 생성
    annotated_filename = f"annotated_{iteration}.png"
    annotated_path = os.path.join(OUTPUT_DIR, annotated_filename)
    annotator.annotate(screenshot_path, elements, annotated_path)
    
    # 현재 URL
    current_url = await browser.get_current_url()
    
    return {
        "screenshot_path": screenshot_path,
        "annotated_screenshot_path": annotated_path,
        "elements": elements,
        "current_url": current_url
    }


async def analyze_and_decide(state: AgentState) -> Dict[str, Any]:
    """
    LLM으로 현재 상태 분석 및 다음 액션 결정
    """
    global vision_model, annotator
    
    task = state.get("task", "")
    annotated_path = state.get("annotated_screenshot_path", "")
    elements = state.get("elements", [])
    action_history = state.get("action_history", [])
    current_url = state.get("current_url", "")
    
    # 요소 설명 생성
    elements_description = annotator.create_element_description(elements)
    
    # LLM 호출
    action = vision_model.analyze_and_decide(
        task=task,
        screenshot_path=annotated_path,
        elements_description=elements_description,
        action_history=action_history,
        current_url=current_url
    )
    
    print(f"\n[Action Decision] {action}")
    
    return {
        "current_action": action
    }


async def execute_action(state: AgentState) -> Dict[str, Any]:
    """
    결정된 액션 실행
    """
    global executor
    
    action = state.get("current_action", {})
    elements = state.get("elements", [])
    action_history = state.get("action_history", [])
    iteration = state.get("iteration", 0)
    
    # 액션 실행
    result = await executor.execute(action, elements)
    
    print(f"[Execution Result] {result['message']}")
    
    # 히스토리 업데이트
    new_history = action_history + [action]
    
    # Finish 액션 체크
    is_complete = action.get("action_type") == "Finish"
    final_result = action.get("value") if is_complete else None
    
    return {
        "action_history": new_history,
        "current_url": result.get("new_url", state.get("current_url", "")),
        "iteration": iteration + 1,
        "is_complete": is_complete,
        "result": final_result,
        "error": None if result["success"] else result["message"]
    }


def should_continue(state: AgentState) -> str:
    """
    워크플로우 계속 여부 결정
    
    Returns:
        "continue": 계속 진행
        "end": 종료
    """
    is_complete = state.get("is_complete", False)
    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 15)
    
    if is_complete:
        print(f"\n[Agent] Task completed!")
        return "end"
    
    if iteration >= max_iterations:
        print(f"\n[Agent] Max iterations ({max_iterations}) reached")
        return "end"
    
    return "continue"
