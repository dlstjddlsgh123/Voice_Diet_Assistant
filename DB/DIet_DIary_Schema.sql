-- 식단 일기 (Diet Diary) DB Schema

CREATE DATABASE IF NOT EXISTS diet_diary
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE diet_diary;


-- 식품 영양성분 (식약처 데이터)
CREATE TABLE IF NOT EXISTS food_nutrition (
    id                INT AUTO_INCREMENT  PRIMARY KEY,
    food_name         VARCHAR(200)        NOT NULL    COMMENT '식품명',
    category          VARCHAR(100)                    COMMENT '식품대분류명',
    serving_size      VARCHAR(50)                     COMMENT '영양성분함량기준량',
    calories          FLOAT                           COMMENT '에너지(kcal)',
    carbs             FLOAT                           COMMENT '탄수화물(g)',
    protein           FLOAT                           COMMENT '단백질(g)',
    fat               FLOAT                           COMMENT '지방(g)',
    sodium            FLOAT                           COMMENT '나트륨(mg)',
    sugar             FLOAT                           COMMENT '당류(g)',
    fiber             FLOAT                           COMMENT '식이섬유(g)',
    cholesterol       FLOAT                           COMMENT '콜레스테롤(mg)',
    saturated_fat     FLOAT                           COMMENT '포화지방산(g)',
    calcium           FLOAT                           COMMENT '칼슘(mg)',
    vitamin_c         FLOAT                           COMMENT '비타민C(mg)',
    reference_amount  FLOAT                           COMMENT '1인(회)분량 참고량(g)',

    INDEX idx_food_name (food_name),
    INDEX idx_category  (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='식품영양성분(식약처)';


-- 2. 사용자
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT  PRIMARY KEY,
    name        VARCHAR(50)         NOT NULL    COMMENT '사용자명',
    created_at  DATETIME            DEFAULT NOW()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- 음성 질의 / 대화 로그
CREATE TABLE IF NOT EXISTS conversation_logs (
    id              INT AUTO_INCREMENT  PRIMARY KEY,
    user_id         INT                 NOT NULL    COMMENT '사용자 ID',
    raw_text        TEXT                            COMMENT 'Whisper STT 결과 원문',
    parsed_food     VARCHAR(200)                    COMMENT 'LLM이 추출한 먹은 음식',
    parsed_intent   VARCHAR(200)                    COMMENT 'LLM이 추출한 의도',
    llm_response    TEXT                            COMMENT '최종 LLM 답변',
    created_at      DATETIME            DEFAULT NOW(),

    FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='음성 질의 및 답변 로그';


-- 식사 기록 (TODO - 추후 식단 일기 기능 확장 시 사용)
CREATE TABLE IF NOT EXISTS meals (
    id          INT AUTO_INCREMENT  PRIMARY KEY,
    user_id     INT                 NOT NULL    COMMENT '사용자 ID',
    meal_type   ENUM('아침','점심','저녁','간식')
                                    NOT NULL    COMMENT '식사 유형',
    food_name   VARCHAR(200)                    COMMENT '먹은 음식명',
    eaten_at    DATETIME            DEFAULT NOW() COMMENT '식사 시간',

    FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- 확인
SHOW TABLES;