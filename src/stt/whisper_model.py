"""
실행: python src/stt/whisper_model.py
faster-whisper 모델로 음성을 텍스트로 변환
"""

from faster_whisper import WhisperModel
import numpy as np

# 약한 사양 노트북 + 한국어 짧은 녹음이라 small 모델로 선택
MODEL_SIZE = "small"

# int8로 양자화하면 연산량과 메모리 사용량이 줄어들어서 cpu에서도 속도가 빠름
COMPUTE_TYPE = "int8"
DEVICE = "cpu"


class WhisperSTT:
    def __init__(self):
        # 모델 로딩은 시간이 걸리기 때문에 객체 생성할 때 한 번만 실행
        print(f"모델 로딩 시작 (size={MODEL_SIZE}, compute_type={COMPUTE_TYPE})")
        self.model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
        print("모델 로딩 끝")

    def transcribe(self, audio: np.ndarray) -> str:
        # audio: recorder에서 받은 16000Hz, float32, 모노 배열
        # language="ko"로 고정해서 언어 자동 감지 과정을 생략하고 속도와 정확도를 높임
        # beam_size=5는 후보 문장 5개 중 가장 적합한 걸 고르는 탐색 폭
        segments, info = self.model.transcribe(
            audio,
            language="ko",
            beam_size=5,
        )

        # segments는 제너레이터라서 한번에 안 나오고 순회하면서 하나씩 꺼내야 함
        text_parts = []
        for segment in segments:
            text_parts.append(segment.text)

        # 청크 문장들을 이어 붙이고 앞뒤 공백 제거
        result = "".join(text_parts).strip()
        return result


if __name__ == "__main__":
    import sys
    import os

    # audio 폴더가 다른 경로에 있어서 import 하려면 경로를 추가
    sys.path.append(os.path.join(os.path.dirname(__file__), "..", "audio"))
    from recorder import record_audio

    # 마이크로 녹음해서 numpy 배열로 받기
    audio_data = record_audio()

    # whisper 모델 로딩
    stt = WhisperSTT()

    # 녹음한 배열을 텍스트로 변환
    print("인식 중")
    result_text = stt.transcribe(audio_data)

    print("결과:", result_text)