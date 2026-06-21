"""
실행: python src/nlu/query_parser.py
whisper로 받은 텍스트에서 먹은 음식과 의도를 뽑아내는 역할
"""

import google.generativeai as genai
from dotenv import load_dotenv
import os
import json

load_dotenv()

# env에서 제미나이 키 가져오기
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# 가벼운 모델로 선택 (구조화 정도는 flash로도 충분함)
MODEL_NAME = "gemini-2.5-flash"


class QueryParser:
    def __init__(self):
        self.model = genai.GenerativeModel(MODEL_NAME)

    def parse(self, text: str) -> dict:
        # llm한테 json 형식으로만 답하라고 프롬프트에 명시
        # 자연어 섞이면 파싱할 때 에러나기 때문
        prompt = f"""
다음은 사용자가 음성으로 말한 문장이다.
이 문장에서 사용자가 먹은 음식과, 사용자가 원하는 의도를 추출해라.

문장: "{text}"

아래 "json 형식으로만" 답해라. 다른 설명은 붙이지 마라.
{{
  "food": "사용자가 먹은 음식 (없으면 null)",
  "intent": "사용자가 원하는 것 (예: 저녁 메뉴 추천, 칼로리 확인, 부족한 영양소 등)"
}}
"""
        response = self.model.generate_content(prompt)
        raw_text = response.text.strip()

        # 제미나이가 가끔 ```json 코드블럭으로 감싸서 보내는 멍청한 애라 벗겨내야함
        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`")
            raw_text = raw_text.replace("json", "", 1).strip()

        # 문자열을 딕셔너리로 변환
        parsed = json.loads(raw_text)
        return parsed


if __name__ == "__main__":
    parser = QueryParser()

    # 테스트용 문장
    test_text = "오늘 짜장면을 먹었는데 저녁으로는 뭘 먹는게 건강에 좋을까?"

    result = parser.parse(test_text)
    print("입력 문장:", test_text)
    print("추출 결과:", result)