# 음성 기반 식이 개선 추천 시스템

faster-whisper, LLM, RAG를 이용해서 음성으로 질문하면 식약처 영양 데이터를 근거로 식단을 추천해주는 프로그램이다.

## 개요

마이크에 대고 "오늘 짜장면 먹었는데 저녁 뭐 먹을까?" 라고 말하면

1. 음성을 텍스트로 바꾸고
2. 텍스트에서 먹은 음식과 의도를 뽑아내고
3. MySQL에 미리 적재해둔 식약처 영양 데이터에서 그 음식을 검색하고
4. 검색된 실제 영양정보를 근거로 LLM이 답변을 생성한다

LLM이 영양 정보를 추측해서 답하지 않고 DB에서 검색한 값만 근거로 쓰도록 설계해서, 거짓 정보를 줄이는 데 초점을 맞췄다.

## 전체 흐름

```
마이크 녹음 (sounddevice)
        ↓
음성 인식 (faster-whisper, small + int8)
        ↓
질의 분석 (Gemini 2.5 Flash) → 음식명, 의도 추출
        ↓
DB 검색 (MySQL food_nutrition)
        ↓
답변 생성 (Gemini 2.5 Flash) → 검색 결과 근거로 추천 답변 작성
```

## 폴더 구조

```
DL_Project/
├── .env                   # 환경변수 (git에는 안 올림)
├── .env.example           # 환경변수 양식
├── requirements.txt
├── main.py                # 전체 파이프라인 실행 진입점
│
├── data/
│   └── 식품영양성분_정리.csv   # 식약처 공공데이터(가공본)
│
├── db/
│   ├── schema.sql          # 테이블 생성 쿼리
│   ├── import.py           # csv를 mysql에 적재하는 코드
│   └── connection.py
│
└── src/
    ├── audio/
    │   └── recorder.py     # 마이크 녹음
    ├── stt/
    │   └── whisper_model.py # 음성 -> 텍스트 변환
    ├── nlu/
    │   └── query_parser.py # 텍스트에서 음식명, 의도 추출
    ├── rag/
    │   └── retriever.py    # mysql에서 영양정보 검색
    └── llm/
        └── responder.py    # 최종 답변 생성
```

## 사용 기술

| 분야 | 기술 |
|------|------|
| 음성 녹음 | sounddevice |
| 음성 인식 | faster-whisper (small, int8) |
| 질의 분석 / 답변 생성 | Gemini 2.5 Flash |
| 데이터베이스 | MySQL |
| 영양 데이터 출처 | 식품의약품안전처 공공데이터 |

## 설치 방법

### 1. 가상환경 생성 및 패키지 설치

```bash
python -m venv .venv
.venv\Scripts\activate          # 윈도우 기준
pip install -r requirements.txt
```

### 2. MySQL 데이터베이스 생성

```bash
mysql -u root -p < db/schema.sql
```

### 3. 환경변수 설정

`.env.example`을 복사해서 `.env`를 만들고 본인 값으로 채운다.

```
DB_USER=root
DB_PASSWORD=본인_mysql_비밀번호
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=diet_diary
GEMINI_API_KEY=본인_제미나이_api_키
```

### 4. 식품 영양 데이터 적재

```bash
python db/import.py
```

## 실행 방법

```bash
python main.py
```

실행하면 Enter로 녹음을 시작하고, 다시 Enter를 누르면 녹음이 끝나면서 인식 -> 분석 -> 검색 -> 답변까지 자동으로 진행된다.

## 데이터 출처

식품의약품안전처 공공데이터포털 - 전국통합식품영양성분정보(음식) 표준데이터