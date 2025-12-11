"""
WebVoyager Action Executor
LLM 출력을 브라우저 액션으로 변환 및 실행
"""
from typing import Optional
from src.browser.controller import BrowserController


class ActionExecutor:
    """액션 실행기"""
    
    def __init__(self, browser: BrowserController):
        self.browser = browser
        
    async def execute(self, action: dict, elements: list) -> dict:
        """
        액션 실행
        
        Args:
            action: 액션 딕셔너리
            elements: 현재 페이지의 요소 리스트
            
        Returns:
            실행 결과 딕셔너리
        """
        action_type = action.get("action_type", "")
        target = action.get("target")
        value = action.get("value")
        
        # target 정규화: 리스트나 문자열이면 정수로 변환
        if isinstance(target, list) and len(target) > 0:
            target = target[0]
        if isinstance(target, str):
            try:
                target = int(target)
            except ValueError:
                pass
        
        result = {
            "success": False,
            "message": "",
            "new_url": None
        }
        
        try:
            if action_type == "Click":
                result = await self._execute_click(target, elements)
            elif action_type == "Type":
                result = await self._execute_type(target, value, elements)
            elif action_type == "Scroll":
                result = await self._execute_scroll(value)
            elif action_type == "Navigate":
                result = await self._execute_navigate(value)
            elif action_type == "Finish":
                result = {
                    "success": True,
                    "message": f"Task finished: {value}",
                    "new_url": await self.browser.get_current_url()
                }
            else:
                result = {
                    "success": False,
                    "message": f"Unknown action type: {action_type}",
                    "new_url": await self.browser.get_current_url()
                }
                
        except Exception as e:
            result = {
                "success": False,
                "message": f"Execution error: {str(e)}",
                "new_url": await self.browser.get_current_url()
            }
            
        return result
    
    async def _execute_click(self, target: int, elements: list) -> dict:
        """클릭 액션 실행"""
        if target is None:
            return {"success": False, "message": "No target specified for click"}
        
        # 요소 찾기
        element = None
        for el in elements:
            if el.get("id") == target:
                element = el
                break
        
        if not element:
            return {"success": False, "message": f"Element {target} not found"}
        
        # 좌표로 클릭 (bbox 중심점)
        bbox = element.get("bbox", {})
        x = bbox.get("x", 0) + bbox.get("width", 0) // 2
        y = bbox.get("y", 0) + bbox.get("height", 0) // 2
        
        success = await self.browser.click_at_position(x, y)
        
        return {
            "success": success,
            "message": f"Clicked element [{target}]" if success else f"Failed to click element [{target}]",
            "new_url": await self.browser.get_current_url()
        }
    
    async def _execute_type(self, target: int, value: str, elements: list) -> dict:
        """타이핑 액션 실행"""
        if target is None:
            return {"success": False, "message": "No target specified for type"}
        if not value:
            return {"success": False, "message": "No value specified for type"}
        
        # 요소 찾기
        element = None
        for el in elements:
            if el.get("id") == target:
                element = el
                break
        
        if not element:
            return {"success": False, "message": f"Element {target} not found"}
        
        # 좌표로 클릭 후 타이핑
        bbox = element.get("bbox", {})
        x = bbox.get("x", 0) + bbox.get("width", 0) // 2
        y = bbox.get("y", 0) + bbox.get("height", 0) // 2
        
        success = await self.browser.type_at_position(x, y, value)
        
        return {
            "success": success,
            "message": f"Typed '{value}' in element [{target}]" if success else f"Failed to type in element [{target}]",
            "new_url": await self.browser.get_current_url()
        }
    
    async def _execute_scroll(self, direction: str) -> dict:
        """스크롤 액션 실행"""
        direction = direction.lower() if direction else "down"
        success = await self.browser.scroll(direction)
        
        return {
            "success": success,
            "message": f"Scrolled {direction}" if success else f"Failed to scroll {direction}",
            "new_url": await self.browser.get_current_url()
        }
    
    async def _execute_navigate(self, url: str) -> dict:
        """네비게이션 액션 실행"""
        if not url:
            return {"success": False, "message": "No URL specified for navigate"}
        
        try:
            new_url = await self.browser.navigate(url)
            return {
                "success": True,
                "message": f"Navigated to {url}",
                "new_url": new_url
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to navigate: {str(e)}",
                "new_url": await self.browser.get_current_url()
            }
