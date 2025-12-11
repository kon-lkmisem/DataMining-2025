"""
WebVoyager Screenshot Annotator
스크린샷에 인터랙티브 요소 바운딩박스 오버레이
"""
import os
from typing import List
from PIL import Image, ImageDraw, ImageFont


class ScreenshotAnnotator:
    """스크린샷에 요소 바운딩박스 어노테이션"""
    
    def __init__(self):
        # 색상 팔레트 (구분하기 쉬운 색상들)
        self.colors = [
            (255, 0, 0),     # Red
            (0, 255, 0),     # Green
            (0, 0, 255),     # Blue
            (255, 255, 0),   # Yellow
            (255, 0, 255),   # Magenta
            (0, 255, 255),   # Cyan
            (255, 128, 0),   # Orange
            (128, 0, 255),   # Purple
            (0, 128, 255),   # Light Blue
            (255, 0, 128),   # Pink
        ]
        
    def annotate(
        self, 
        screenshot_path: str, 
        elements: List[dict], 
        output_path: str
    ) -> str:
        """
        스크린샷에 요소 바운딩박스와 번호 표시
        
        Args:
            screenshot_path: 원본 스크린샷 경로
            elements: 인터랙티브 요소 리스트
            output_path: 어노테이션된 이미지 저장 경로
            
        Returns:
            저장된 이미지 경로
        """
        img = Image.open(screenshot_path)
        draw = ImageDraw.Draw(img)
        
        # 폰트 설정 (기본 폰트 사용)
        try:
            font = ImageFont.truetype("arial.ttf", 14)
            small_font = ImageFont.truetype("arial.ttf", 12)
        except:
            font = ImageFont.load_default()
            small_font = font
        
        for element in elements:
            idx = element.get('id', 0)
            bbox = element.get('bbox', {})
            
            x = bbox.get('x', 0)
            y = bbox.get('y', 0)
            width = bbox.get('width', 0)
            height = bbox.get('height', 0)
            
            # 색상 선택 (순환)
            color = self.colors[idx % len(self.colors)]
            
            # 바운딩박스 그리기
            draw.rectangle(
                [x, y, x + width, y + height],
                outline=color,
                width=2
            )
            
            # 번호 배경 박스
            label = str(idx)
            label_bbox = draw.textbbox((0, 0), label, font=font)
            label_width = label_bbox[2] - label_bbox[0] + 6
            label_height = label_bbox[3] - label_bbox[1] + 4
            
            # 라벨 위치 (왼쪽 상단)
            label_x = x
            label_y = max(0, y - label_height)
            
            # 라벨 배경
            draw.rectangle(
                [label_x, label_y, label_x + label_width, label_y + label_height],
                fill=color
            )
            
            # 라벨 텍스트 (흰색 또는 검은색)
            text_color = (255, 255, 255) if sum(color) < 400 else (0, 0, 0)
            draw.text(
                (label_x + 3, label_y + 2),
                label,
                fill=text_color,
                font=font
            )
        
        # 저장
        img.save(output_path)
        return output_path
    
    def create_element_description(self, elements: List[dict]) -> str:
        """
        요소 목록을 텍스트 설명으로 변환
        
        Args:
            elements: 인터랙티브 요소 리스트
            
        Returns:
            요소 설명 텍스트
        """
        descriptions = []
        
        for el in elements:
            idx = el.get('id', 0)
            tag = el.get('tag', 'element')
            text = el.get('text', '')[:50]  # 텍스트 길이 제한
            attrs = el.get('attributes', {})
            
            # 요소 타입 설명
            if tag == 'input':
                input_type = attrs.get('type', 'text')
                placeholder = attrs.get('placeholder', '')
                desc = f"[{idx}] Input ({input_type})"
                if placeholder:
                    desc += f": '{placeholder}'"
            elif tag == 'button':
                desc = f"[{idx}] Button: '{text}'" if text else f"[{idx}] Button"
            elif tag == 'a':
                desc = f"[{idx}] Link: '{text}'" if text else f"[{idx}] Link"
            elif tag == 'textarea':
                desc = f"[{idx}] Textarea"
            elif tag == 'select':
                desc = f"[{idx}] Dropdown"
            else:
                desc = f"[{idx}] {tag.capitalize()}"
                if text:
                    desc += f": '{text}'"
            
            descriptions.append(desc)
        
        return "\n".join(descriptions)
