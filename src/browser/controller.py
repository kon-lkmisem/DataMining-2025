"""
WebVoyager Browser Controller
Playwright 기반 브라우저 제어 모듈
"""
import asyncio
import base64
import os
from typing import List, Optional, Tuple
from playwright.async_api import async_playwright, Browser, Page, BrowserContext

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import HEADLESS, WINDOW_WIDTH, WINDOW_HEIGHT, OUTPUT_DIR


class BrowserController:
    """Playwright 기반 브라우저 제어 클래스"""
    
    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        
    async def launch(self) -> None:
        """브라우저 시작 (봇 감지 우회 설정 포함)"""
        self.playwright = await async_playwright().start()
        
        # 봇 감지 우회를 위한 설정
        self.browser = await self.playwright.chromium.launch(
            headless=HEADLESS,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-infobars',
                '--no-sandbox',
                '--disable-dev-shm-usage',
            ]
        )
        
        # 실제 브라우저처럼 보이도록 user agent 설정
        self.context = await self.browser.new_context(
            viewport={"width": WINDOW_WIDTH, "height": WINDOW_HEIGHT},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='ko-KR',
            timezone_id='Asia/Seoul',
        )
        
        # webdriver 속성 숨기기
        await self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        self.page = await self.context.new_page()
        
        # output 디렉토리 생성
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
    async def close(self) -> None:
        """브라우저 종료"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
            
    async def navigate(self, url: str) -> str:
        """URL 이동"""
        await self.page.goto(url, wait_until="domcontentloaded")
        await asyncio.sleep(1)  # 페이지 안정화 대기
        return self.page.url
    
    async def get_current_url(self) -> str:
        """현재 URL 반환"""
        return self.page.url
    
    async def screenshot(self, filename: str) -> str:
        """스크린샷 캡처"""
        filepath = os.path.join(OUTPUT_DIR, filename)
        await self.page.screenshot(path=filepath, full_page=False)
        return filepath
    
    async def click(self, selector: str) -> bool:
        """요소 클릭"""
        try:
            await self.page.click(selector, timeout=5000)
            await asyncio.sleep(0.5)
            return True
        except Exception as e:
            print(f"Click failed: {e}")
            return False
    
    async def click_at_position(self, x: int, y: int) -> bool:
        """좌표 클릭"""
        try:
            await self.page.mouse.click(x, y)
            await asyncio.sleep(0.5)
            return True
        except Exception as e:
            print(f"Click at position failed: {e}")
            return False
            
    async def type_text(self, selector: str, text: str) -> bool:
        """텍스트 입력"""
        try:
            await self.page.click(selector, timeout=5000)
            await self.page.fill(selector, text)
            await asyncio.sleep(0.3)
            return True
        except Exception as e:
            print(f"Type failed: {e}")
            return False
    
    async def type_at_position(self, x: int, y: int, text: str, auto_submit: bool = True) -> bool:
        """좌표에 텍스트 입력 (옵션: Enter 키 자동 전송)"""
        try:
            await self.page.mouse.click(x, y)
            await asyncio.sleep(0.2)
            # 기존 텍스트 선택 및 삭제
            await self.page.keyboard.press("Control+a")
            await asyncio.sleep(0.1)
            await self.page.keyboard.type(text)
            await asyncio.sleep(0.3)
            
            # 검색 폼에서 자동으로 Enter 전송
            if auto_submit:
                await self.page.keyboard.press("Enter")
                await asyncio.sleep(1)  # 페이지 로딩 대기
            
            return True
        except Exception as e:
            print(f"Type at position failed: {e}")
            return False
    
    async def press_key(self, key: str) -> bool:
        """키 입력"""
        try:
            await self.page.keyboard.press(key)
            await asyncio.sleep(0.3)
            return True
        except Exception as e:
            print(f"Press key failed: {e}")
            return False
            
    async def scroll(self, direction: str = "down", amount: int = 500) -> bool:
        """페이지 스크롤"""
        try:
            if direction == "down":
                await self.page.mouse.wheel(0, amount)
            elif direction == "up":
                await self.page.mouse.wheel(0, -amount)
            await asyncio.sleep(0.5)
            return True
        except Exception as e:
            print(f"Scroll failed: {e}")
            return False
    
    async def get_interactive_elements(self) -> List[dict]:
        """인터랙티브 요소 추출"""
        elements = await self.page.evaluate("""
            () => {
                const interactiveSelectors = [
                    'a[href]',
                    'button',
                    'input',
                    'textarea',
                    'select',
                    '[role="button"]',
                    '[role="link"]',
                    '[onclick]',
                    '[tabindex]:not([tabindex="-1"])'
                ];
                
                const elements = [];
                const seen = new Set();
                
                interactiveSelectors.forEach(selector => {
                    document.querySelectorAll(selector).forEach((el, idx) => {
                        const rect = el.getBoundingClientRect();
                        
                        // 화면에 보이고 크기가 있는 요소만
                        if (rect.width > 0 && rect.height > 0 && 
                            rect.top >= 0 && rect.top < window.innerHeight &&
                            rect.left >= 0 && rect.left < window.innerWidth) {
                            
                            const key = `${rect.x}-${rect.y}-${rect.width}-${rect.height}`;
                            if (!seen.has(key)) {
                                seen.add(key);
                                
                                let text = el.innerText || el.value || el.placeholder || 
                                          el.getAttribute('aria-label') || el.getAttribute('title') || '';
                                text = text.trim().substring(0, 100);
                                
                                elements.push({
                                    tag: el.tagName.toLowerCase(),
                                    text: text,
                                    bbox: {
                                        x: Math.round(rect.x),
                                        y: Math.round(rect.y),
                                        width: Math.round(rect.width),
                                        height: Math.round(rect.height)
                                    },
                                    attributes: {
                                        id: el.id || '',
                                        class: el.className || '',
                                        href: el.href || '',
                                        type: el.type || '',
                                        name: el.name || '',
                                        placeholder: el.placeholder || ''
                                    }
                                });
                            }
                        }
                    });
                });
                
                return elements;
            }
        """)
        
        # ID 부여
        for i, el in enumerate(elements):
            el['id'] = i
            el['selector'] = self._generate_selector(el)
            
        return elements
    
    def _generate_selector(self, element: dict) -> str:
        """요소에 대한 CSS 선택자 생성"""
        attrs = element.get('attributes', {})
        tag = element.get('tag', 'div')
        
        if attrs.get('id'):
            return f"#{attrs['id']}"
        elif attrs.get('name'):
            return f"{tag}[name='{attrs['name']}']"
        elif attrs.get('placeholder'):
            return f"{tag}[placeholder='{attrs['placeholder']}']"
        else:
            # bbox 기반 좌표로 클릭
            return f"_position_{element['bbox']['x']}_{element['bbox']['y']}"
