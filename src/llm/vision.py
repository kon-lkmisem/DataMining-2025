"""
WebVoyager LLM Vision Module
Ollama Qwen3 VL 비전 모델 통합
"""
import os
import json
import re
from typing import Optional

from ollama import Client

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from src.llm.prompts import get_system_prompt, get_user_prompt


class VisionModel:
    """Ollama Qwen3 VL 비전 모델"""
    
    def __init__(self):
        self.client = Client(host=OLLAMA_BASE_URL)
        self.model = OLLAMA_MODEL
        
    def analyze_and_decide(
        self,
        task: str,
        screenshot_path: str,
        elements_description: str,
        action_history: list,
        current_url: str
    ) -> dict:
        """
        스크린샷과 태스크를 분석하여 다음 액션 결정
        
        Args:
            task: 수행할 태스크
            screenshot_path: 어노테이션된 스크린샷 경로
            elements_description: 요소 설명 텍스트
            action_history: 이전 액션 히스토리
            current_url: 현재 URL
            
        Returns:
            액션 정보 딕셔너리
        """
        system_prompt = get_system_prompt()
        user_prompt = get_user_prompt(
            task=task,
            elements_description=elements_description,
            action_history=action_history,
            current_url=current_url
        )
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                        "images": [screenshot_path]
                    }
                ],
                options={"temperature": 0.1}
            )
            
            content = response["message"]["content"]
            action = self._parse_action(content)
            return action
            
        except Exception as e:
            print(f"Vision model error: {e}")
            return {
                "action_type": "Finish",
                "target": None,
                "value": None,
                "reasoning": f"Error: {str(e)}"
            }
    
    def _parse_action(self, content: str) -> dict:
        """
        LLM 출력에서 액션 파싱
        
        Args:
            content: LLM 응답 텍스트
            
        Returns:
            파싱된 액션 딕셔너리
        """
        # thinking 태그 제거 (Qwen3의 경우)
        content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
        content = content.strip()
        
        # JSON 블록 추출 시도
        json_match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass
        
        # 직접 JSON 파싱 시도
        try:
            # JSON 객체 찾기
            json_match = re.search(r'\{[^{}]*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass
        
        # 텍스트 기반 파싱
        action = {
            "action_type": "Finish",
            "target": None,
            "value": None,
            "reasoning": content[:200]
        }
        
        content_lower = content.lower()
        
        # Click 패턴
        click_match = re.search(r'click\s*\[?(\d+)\]?', content_lower)
        if click_match:
            action["action_type"] = "Click"
            action["target"] = int(click_match.group(1))
            return action
        
        # Type 패턴
        type_match = re.search(r'type\s*\[?(\d+)\]?\s*[:\s]+["\']?([^"\']+)["\']?', content_lower)
        if type_match:
            action["action_type"] = "Type"
            action["target"] = int(type_match.group(1))
            action["value"] = type_match.group(2).strip()
            return action
        
        # Scroll 패턴
        if 'scroll down' in content_lower:
            action["action_type"] = "Scroll"
            action["value"] = "down"
            return action
        elif 'scroll up' in content_lower:
            action["action_type"] = "Scroll"
            action["value"] = "up"
            return action
        
        # Navigate 패턴
        navigate_match = re.search(r'navigate\s+(?:to\s+)?["\']?(https?://[^\s"\']+)["\']?', content_lower)
        if navigate_match:
            action["action_type"] = "Navigate"
            action["value"] = navigate_match.group(1)
            return action
        
        # Finish 패턴
        if 'finish' in content_lower or 'complete' in content_lower or 'done' in content_lower:
            action["action_type"] = "Finish"
            # 결과 추출 시도
            result_match = re.search(r'(?:result|answer|found)[:\s]+(.+?)(?:\.|$)', content, re.IGNORECASE)
            if result_match:
                action["value"] = result_match.group(1).strip()
            return action
        
        return action
