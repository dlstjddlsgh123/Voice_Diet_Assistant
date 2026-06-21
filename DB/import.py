
# 실행: python db/import.py

import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from urllib.parse import quote_plus
import os

# .env 파일 로드 (프로젝트 루트에 위치)
load_dotenv()

DB_USER     = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST     = os.getenv("DB_HOST", "localhost")
DB_PORT     = os.getenv("DB_PORT", "3306")
DB_NAME     = os.getenv("DB_NAME", "diet_diary")

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "식품영양성분_정리.csv")


def get_engine():
    # 비밀번호에 @, :, / 같은 특수문자가 있으면 URL이 깨지므로 인코딩 처리
    safe_password = quote_plus(DB_PASSWORD)
    url = f"mysql+pymysql://{DB_USER}:{safe_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    return create_engine(url)


def import_csv():
    engine = get_engine()

    df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")

    df = df.rename(columns={
        "식품명":            "food_name",
        "식품대분류명":       "category",
        "영양성분함량기준량":  "serving_size",
        "에너지(kcal)":      "calories",
        "탄수화물(g)":        "carbs",
        "단백질(g)":          "protein",
        "지방(g)":            "fat",
        "나트륨(mg)":         "sodium",
        "당류(g)":            "sugar",
        "식이섬유(g)":        "fiber",
        "콜레스테롤(mg)":     "cholesterol",
        "포화지방산(g)":      "saturated_fat",
        "칼슘(mg)":           "calcium",
        "비타민 C(mg)":       "vitamin_c",
        "1인(회)분량 참고량": "reference_amount",
    })

    df.to_sql("food_nutrition", engine, if_exists="append", index=False)
    print(f"food_nutrition 테이블에 {len(df):,}개 행 적재 완료")


if __name__ == "__main__":
    import_csv()