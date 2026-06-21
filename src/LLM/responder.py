"""
src/llm/responder.py
검색된 영양정보를 근거로 최종 답변을 만드는 역할
"""

import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# 2.0 flash는 서비스 종료되어 2.5로 고정
MODEL_NAME = "gemini-2.5-flash"


class Responder:
    def __init__(self):
        self.model = genai.GenerativeModel(MODEL_NAME)

    def generate(self, user_text: str, intent: str, food_info: dict | None) -> str:
        # food_info가 없으면 db에 없는 음식이라는 뜻이라 그 사실을 텍스트로 명시함
        if food_info is None:
            nutrition_text = "해당 음식의 영양정보를 db에서 찾지 못함"
        else:
            nutrition_text = f"""
음식명: {food_info['food_name']}
칼로리: {food_info['calories']}kcal
탄수화물: {food_info['carbs']}g
단백질: {food_info['protein']}g
지방: {food_info['fat']}g
나트륨: {food_info['sodium']}mg
당류: {food_info['sugar']}g
"""

        # 역할을 영양 컨설턴트로 부여하고 db 정보만 근거로 쓰라고 강조해서 환각을 줄임
        prompt = f"""
넌 이제부터 누구보다 전문적인 영양학자이며 영양 컨설턴트이다.
사용자의 말과 먹은 음식을 보고 사용자의 의도를 반영한 답변을 한다.
단, db에서 검색한 음식 영양 정보를 보고 정확히 답변하며, db 에서 검색이 되지않은 음식이면
"db 에서 찾을 수 없습니다" 라는 답변만 한다.

사용자가 다음과 같이 말했다.
"{user_text}"

사용자의 의도: {intent}

아래는 db에서 검색한 음식 영양정보다. "이 정보를 근거로만" 답변해라.
{nutrition_text}

위 영양정보를 바탕으로 사용자에게 친절하게 답변해라.
영양 균형을 고려해서 구체적인 메뉴를 추천하고, 왜 그런지 짧게 이유도 설명해라.
존댓말로 3문장 이내로 답해라.
"""

        response = self.model.generate_content(prompt)
        return response.text.strip()


if __name__ == "__main__":
    import sys

    sys.path.append(os.path.join(os.path.dirname(__file__), "..", "rag"))
    from retriever import FoodRetriever

    # 테스트용 입력값
    test_text = "오늘 짜장면을 먹었는데 저녁으로는 뭘 먹는게 건강에 좋을까?"
    test_intent = "저녁 메뉴 추천"
    test_food = "짜장면"

    # 먼저 db에서 영양정보 검색
    retriever = FoodRetriever()
    food_info = retriever.get_best_match(test_food)

    print("검색된 영양정보:", food_info)

    # 검색된 정보를 바탕으로 답변 생성
    responder = Responder()
    answer = responder.generate(test_text, test_intent, food_info)

    print()
    print("최종 답변:", answer)