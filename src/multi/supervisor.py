"""
Supervisor Agent
복합 태스크 분해 및 결과 종합 담당
"""
import json
import re
from typing import List, Dict, Any

from ollama import Client

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from src.multi.prompts import get_decompose_prompt, get_synthesize_prompt
from src.multi.state import SubTask


class SupervisorAgent:
    """Supervisor 에이전트 - 태스크 분해 및 결과 종합"""
    
    def __init__(self):
        self.client = Client(host=OLLAMA_BASE_URL)
        self.model = OLLAMA_MODEL
    
    def decompose_task(self, main_task: str) -> List[SubTask]:
        """
        복합 태스크를 서브태스크로 분해
        
        Args:
            main_task: 메인 태스크 설명
            
        Returns:
            서브태스크 리스트
        """
        prompt = get_decompose_prompt()
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": f"Task: {main_task}"}
                ],
                options={"temperature": 0.1}
            )
            
            content = response["message"]["content"]
            subtasks, analysis = self._parse_subtasks(content)
            
            if analysis:
                print(f"\n[Supervisor] Analysis: {analysis}")
            print(f"[Supervisor] Decomposed into {len(subtasks)} subtasks:")
            for i, st in enumerate(subtasks):
                print(f"  [{i+1}] {st['task']} -> {st['url']}")
            
            return subtasks
            
        except Exception as e:
            print(f"[Supervisor] Decomposition failed: {e}")
            # 폴백: 단일 태스크로 반환
            return [{
                "id": 0,
                "task": main_task,
                "url": "https://www.google.com",
                "status": "pending",
                "result": None
            }]
    
    def _parse_subtasks(self, content: str) -> tuple:
        """LLM 출력에서 서브태스크 파싱. (subtasks, analysis) 튜플 반환"""
        # thinking 태그 제거
        content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
        content = content.strip()
        
        analysis = ""
        
        # JSON 추출
        json_match = re.search(r'\{[^{}]*"subtasks"[^{}]*\[.*?\][^{}]*\}', content, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
                analysis = data.get("analysis", "")
                subtasks = []
                for i, st in enumerate(data.get("subtasks", [])):
                    subtasks.append({
                        "id": i,
                        "task": st.get("task", ""),
                        "url": st.get("url", "https://www.google.com"),
                        "status": "pending",
                        "result": None
                    })
                return subtasks, analysis
            except json.JSONDecodeError:
                pass
        
        # JSON 배열만 찾기
        array_match = re.search(r'\[.*?\]', content, re.DOTALL)
        if array_match:
            try:
                data = json.loads(array_match.group(0))
                subtasks = []
                for i, st in enumerate(data):
                    subtasks.append({
                        "id": i,
                        "task": st.get("task", ""),
                        "url": st.get("url", "https://www.google.com"),
                        "status": "pending",
                        "result": None
                    })
                return subtasks, analysis
            except json.JSONDecodeError:
                pass
        
        return [], ""
    
    def synthesize_results(self, main_task: str, results: List[Dict]) -> str:
        """
        Worker 결과들을 종합하여 최종 답변 생성
        
        Args:
            main_task: 원래 메인 태스크
            results: Worker 실행 결과 리스트
            
        Returns:
            종합된 최종 답변
        """
        prompt = get_synthesize_prompt()
        
        # 결과 포맷팅
        results_text = ""
        for r in results:
            status = "✓ 성공" if r.get("success") else "✗ 실패"
            results_text += f"\n### {r.get('task', 'Unknown task')} [{status}]\n"
            results_text += f"{r.get('result', 'No result')}\n"
        
        user_message = f"""## Original Task
{main_task}

## Subtask Results
{results_text}

Please synthesize these results into a comprehensive answer."""
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": user_message}
                ],
                options={"temperature": 0.1}
            )
            
            content = response["message"]["content"]
            # thinking 태그 제거
            content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
            
            print(f"\n[Supervisor] Synthesized final answer")
            return content.strip()
            
        except Exception as e:
            print(f"[Supervisor] Synthesis failed: {e}")
            # 폴백: 결과들을 단순 연결
            return "\n".join([f"- {r.get('task')}: {r.get('result', 'N/A')}" for r in results])
