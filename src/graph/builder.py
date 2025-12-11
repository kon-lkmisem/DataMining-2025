"""
WebVoyager LangGraph Builder
에이전트 워크플로우 그래프 구성
"""
from langgraph.graph import StateGraph, END

from src.graph.state import AgentState
from src.graph.nodes import (
    capture_state,
    analyze_and_decide,
    execute_action,
    should_continue
)


def build_agent_graph() -> StateGraph:
    """
    WebVoyager 에이전트 그래프 구성
    
    워크플로우:
    1. capture_state: 브라우저 상태 캡처
    2. analyze_and_decide: LLM으로 다음 액션 결정
    3. execute_action: 액션 실행
    4. should_continue: 계속/종료 결정
    
    Returns:
        컴파일된 StateGraph
    """
    # 그래프 생성
    graph = StateGraph(AgentState)
    
    # 노드 추가
    graph.add_node("capture", capture_state)
    graph.add_node("analyze", analyze_and_decide)
    graph.add_node("execute", execute_action)
    
    # 엣지 추가
    graph.add_edge("capture", "analyze")
    graph.add_edge("analyze", "execute")
    
    # 조건부 엣지 (계속 또는 종료)
    graph.add_conditional_edges(
        "execute",
        should_continue,
        {
            "continue": "capture",
            "end": END
        }
    )
    
    # 시작점 설정
    graph.set_entry_point("capture")
    
    # 그래프 컴파일
    return graph.compile()


def get_initial_state(task: str, start_url: str, max_iterations: int = 15) -> AgentState:
    """
    초기 에이전트 상태 생성
    
    Args:
        task: 수행할 태스크
        start_url: 시작 URL
        max_iterations: 최대 반복 횟수
        
    Returns:
        초기 AgentState
    """
    return {
        "task": task,
        "start_url": start_url,
        "current_url": "",
        "screenshot_path": "",
        "annotated_screenshot_path": "",
        "elements": [],
        "action_history": [],
        "current_action": None,
        "iteration": 0,
        "max_iterations": max_iterations,
        "is_complete": False,
        "error": None,
        "result": None
    }
