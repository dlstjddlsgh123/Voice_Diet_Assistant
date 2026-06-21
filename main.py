"""
실행: python main.py
프로그램의 진입점
"""

import sys
import os

# 각 모듈이 다른 폴더에 흩어져있어서 경로를 다 등록
sys.path.append(os.path.join(os.path.dirname(__file__), "src", "audio"))
sys.path.append(os.path.join(os.path.dirname(__file__), "src", "stt"))
sys.path.append(os.path.join(os.path.dirname(__file__), "src", "nlu"))
sys.path.append(os.path.join(os.path.dirname(__file__), "src", "rag"))
sys.path.append(os.path.join(os.path.dirname(__file__), "src", "llm"))

from recorder import record_audio
from whisper_model import WhisperSTT
from query_parser import QueryParser
from retriever import FoodRetriever
from responder import Responder


def run_pipeline():
    # 모델들은 로딩이 오래 걸려서 한 번만 만들어두고 계속 재사용
    print("모델 준비 중")
    stt = WhisperSTT()
    parser = QueryParser()
    retriever = FoodRetriever()
    responder = Responder()
    print("모델 준비 끝")
    print()

    # 마이크로 녹음해서 numpy 배열로 받기
    audio_data = record_audio()

    # 녹음한 배열을 한국어 텍스트로 변환
    print("음성 인식 중")
    user_text = stt.transcribe(audio_data)
    print("인식된 문장:", user_text)
    print()

    # 텍스트에서 먹은 음식과 의도를 뽑아냄
    print("문장 분석 중")
    parsed = parser.parse(user_text)
    food = parsed.get("food")
    intent = parsed.get("intent")
    print("추출된 음식:", food)
    print("추출된 의도:", intent)
    print()

    # 추출된 음식명으로 db에서 영양정보 검색
    food_info = None
    if food:
        print("db 검색 중")
        food_info = retriever.get_best_match(food)
        print("검색 결과:", food_info)
        print()

    # 검색된 영양정보를 근거로 최종 답변 생성
    print("답변 생성 중")
    answer = responder.generate(user_text, intent, food_info)

    print()
    print("=" * 40)
    print(answer)
    print("=" * 40)


if __name__ == "__main__":
    run_pipeline()