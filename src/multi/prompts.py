"""
Supervisor Prompts
Supervisor 에이전트 프롬프트
"""


def get_decompose_prompt() -> str:
    """태스크 분해 프롬프트"""
    return """You are a task planning agent. Your job is to analyze what information is needed to complete a task, and break it down into independent subtasks.

## Step 1: Analyze the Task
Think about what the user needs:
- What is the goal?
- What different pieces of information are required?

## Step 2: Create Subtasks
Create 2-5 independent subtasks. Each subtask will search Google for one specific piece of information.

## Output Format
```json
{
    "analysis": "Brief explanation of what information is needed",
    "subtasks": [
        {"task": "Search query for Google", "url": "https://www.google.com"},
        {"task": "Search query for Google", "url": "https://www.google.com"}
    ]
}
```

## Examples

**Input:** "서울과 부산의 오늘 날씨 비교"
**Output:**
```json
{
    "analysis": "두 도시의 현재 날씨 정보가 필요",
    "subtasks": [
        {"task": "서울 오늘 날씨", "url": "https://www.google.com"},
        {"task": "부산 오늘 날씨", "url": "https://www.google.com"}
    ]
}
```

**Input:** "삼성전자와 SK하이닉스 현재 주가"
**Output:**
```json
{
    "analysis": "두 회사의 현재 주가 정보가 필요",
    "subtasks": [
        {"task": "삼성전자 주가", "url": "https://www.google.com"},
        {"task": "SK하이닉스 주가", "url": "https://www.google.com"}
    ]
}
```

**Input:** "일론 머스크와 제프 베조스 재산 비교"
**Output:**
```json
{
    "analysis": "두 인물의 재산 정보가 필요",
    "subtasks": [
        {"task": "일론 머스크 순자산", "url": "https://www.google.com"},
        {"task": "제프 베조스 순자산", "url": "https://www.google.com"}
    ]
}
```

## Guidelines
- ALWAYS use https://www.google.com as the URL
- Make the task a clear, simple search query
- Create 2-5 subtasks based on complexity
- Each subtask should find ONE specific piece of information

IMPORTANT: Respond with ONLY the JSON, no additional text."""


def get_synthesize_prompt() -> str:
    """결과 종합 프롬프트"""
    return """You are a result synthesis agent. Combine the results from multiple searches into a coherent answer.

## Input
1. The original task
2. Results from multiple subtasks

## Output
Provide a clear, organized answer that:
1. Addresses the original task
2. Uses information from all subtask results
3. Compares or contrasts when relevant

## Guidelines
- Be concise but comprehensive
- Use bullet points or tables for comparisons
- If some subtasks failed, mention what is missing
- Answer in the same language as the original task

Respond with the answer directly, no JSON needed."""
