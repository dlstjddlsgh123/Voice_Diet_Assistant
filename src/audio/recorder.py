
# CLI 단계에서 마이크로 음성을 녹음하여 numpy 배열로 반환
# 실행: python src/audio/recorder.py


import sounddevice as sd
import numpy as np


SAMPLE_RATE = 16000 # Whisper가 16000Hz 로 학습되어있어서 맞춰야함
CHANNELS = 1  # 모노 (음성 인식엔 스테레오 불필요)


def record_audio() -> np.ndarray:
    """
    사용자가 엔터를 눌러 녹음을 시작하고,
    다시 엔터를 누르면 녹음을 종료함.

    1. 반환값
    np.ndarray
        shape=(samples,), dtype=float32(나중에 변환하기 귀찮으니), 범위 [-1.0, 1.0]
        Whisper가 바로 입력으로 받을 수 있는 형태
    """
    # 녹음된 청크를 쌓아둘 빈 리스트
    recorded_chunks = []

    def callback(indata, frames, time, status):

        # sounddevice가 일정 간격마다 자동으로 호출하는 콜백 함수
        # 마이크에서 들어오는 청크를 계속 리스트에 추가
        if status:
            print(f"[경고] {status}")
        recorded_chunks.append(indata.copy())

    input("녹음을 시작하려면 Enter 키를 누르세요...")
    print("녹음 중 (종료하려면 Enter 키를 다시 누르세요)")

    # InputStream: 실시간으로 마이크 입력을 계속 받는 스트림
    # 콜백 함수가 호출될 때마다 recorded_chunks에 소리 청크가 쌓임
    with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="float32",
            callback=callback,
    ):
        input()  # 사용자가 Enter를 누를 때까지 여기서 대기 (그 동안 콜백이 계속 녹음)

    print("녹음 완료")

    # 쌓인 청크를 하나의 배열로 합치고 2차원 -> 1 차원 축소
    audio = np.concatenate(recorded_chunks, axis=0)
    return audio.flatten()


if __name__ == "__main__":
    # 테스트 Enter로 시작/종료하며 녹음
    audio_data = record_audio()
    print(f"녹음된 배열 shape: {audio_data.shape}")
    print(f"녹음 길이: {len(audio_data) / SAMPLE_RATE:.2f}초")
    print(f"dtype: {audio_data.dtype}")
    print(f"Max/Min 값: {audio_data.max():.3f} / {audio_data.min():.3f}")