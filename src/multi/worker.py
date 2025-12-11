"""
Worker Agent
단일 서브태스크를 실행하는 WebVoyager 인스턴스 래퍼
"""
import asyncio
import os
from typing import Dict, Any

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import MAX_ITERATIONS, OUTPUT_DIR

from src.browser.controller import BrowserController
from src.browser.annotator import ScreenshotAnnotator
from src.llm.vision import VisionModel
from src.actions.executor import ActionExecutor
from src.multi.state import WorkerResult


class WorkerAgent:
    """Worker 에이전트 - 단일 서브태스크 실행"""
    
    def __init__(self, worker_id: int):
        self.worker_id = worker_id
        self.browser = BrowserController()
        self.annotator = ScreenshotAnnotator()
        self.vision_model = VisionModel()
        self.executor = None
        
        # Worker별 출력 디렉토리
        self.output_dir = os.path.join(OUTPUT_DIR, f"worker_{worker_id}")
        os.makedirs(self.output_dir, exist_ok=True)
    
    async def run(self, subtask: Dict) -> WorkerResult:
        """
        서브태스크 실행
        
        Args:
            subtask: 서브태스크 정보 (id, task, url)
            
        Returns:
            실행 결과
        """
        task = subtask.get("task", "")
        url = subtask.get("url", "https://www.google.com")
        subtask_id = subtask.get("id", 0)
        
        print(f"\n[Worker {self.worker_id}] Starting: {task}")
        print(f"[Worker {self.worker_id}] URL: {url}")
        
        screenshots = []
        result = ""
        success = False
        
        try:
            # 브라우저 시작
            await self.browser.launch()
            self.executor = ActionExecutor(self.browser)
            
            # URL 이동
            await self.browser.navigate(url)
            
            # 반복 실행
            for iteration in range(MAX_ITERATIONS):
                # 스크린샷 캡처
                screenshot_file = f"subtask_{subtask_id}_iter_{iteration}.png"
                screenshot_path = os.path.join(self.output_dir, screenshot_file)
                await self.browser.page.screenshot(path=screenshot_path)
                screenshots.append(screenshot_path)
                
                # 요소 추출
                elements = await self.browser.get_interactive_elements()
                
                # 어노테이션
                annotated_file = f"subtask_{subtask_id}_iter_{iteration}_annotated.png"
                annotated_path = os.path.join(self.output_dir, annotated_file)
                self.annotator.annotate(screenshot_path, elements, annotated_path)
                
                # 요소 설명 생성
                elements_description = self.annotator.create_element_description(elements)
                
                # LLM 분석
                current_url = await self.browser.get_current_url()
                action = self.vision_model.analyze_and_decide(
                    task=task,
                    screenshot_path=annotated_path,
                    elements_description=elements_description,
                    action_history=[],
                    current_url=current_url
                )
                
                print(f"[Worker {self.worker_id}] Iter {iteration}: {action.get('action_type')}")
                
                # Finish 체크
                if action.get("action_type") == "Finish":
                    result = action.get("value", "Task completed")
                    success = True
                    break
                
                # 액션 실행
                await self.executor.execute(action, elements)
                await asyncio.sleep(0.5)
            
            if not success:
                result = "Max iterations reached without completion"
                
        except Exception as e:
            result = f"Error: {str(e)}"
            print(f"[Worker {self.worker_id}] Error: {e}")
            
        finally:
            # 브라우저 종료
            try:
                await self.browser.close()
            except:
                pass
        
        print(f"[Worker {self.worker_id}] Finished: {'Success' if success else 'Failed'}")
        print(f"[Worker {self.worker_id}] Result: {result[:100]}...")
        
        return {
            "subtask_id": subtask_id,
            "task": task,
            "success": success,
            "result": result,
            "screenshots": screenshots
        }
