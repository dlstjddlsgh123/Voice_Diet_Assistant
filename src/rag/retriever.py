"""
실행: python src/rag/retriever.py
query_parser가 뽑아낸 음식명으로 mysql에서 영양정보 검색
"""

from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from urllib.parse import quote_plus
import os

load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "diet_diary")


def get_engine():
    # 비밀번호에 특수문자 있으면 url이 깨지기 때문에 인코딩 처리
    safe_password = quote_plus(DB_PASSWORD)
    url = f"mysql+pymysql://{DB_USER}:{safe_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    return create_engine(url)


class FoodRetriever:
    def __init__(self):
        self.engine = get_engine()

    def search(self, food_name: str, limit: int = 5) -> list[dict]:
        # like 검색으로 비슷한 이름의 음식까지 같이 찾음
        # 정확히 일치하는 것을 맨 위로 올리려고 case when으로 정렬 우선순위 부여
        query = text("""
            SELECT
                food_name, category, calories, carbs,
                protein, fat, sodium, sugar, fiber
            FROM food_nutrition
            WHERE food_name LIKE :keyword
            ORDER BY
                CASE WHEN food_name = :exact THEN 0 ELSE 1 END,
                LENGTH(food_name) ASC
            LIMIT :limit
        """)
        # like 검색
        with self.engine.connect() as conn:
            result = conn.execute(query, {
                "keyword": f"%{food_name}%",
                "exact": food_name,
                "limit": limit,
            })
            rows = result.mappings().all()

        # mappings 결과를 그냥 dict 리스트로 변환해서 다루기 쉽게 만듦
        return [dict(row) for row in rows]

    def get_best_match(self, food_name: str) -> dict | None:
        # 검색 결과 중 제일 위에 있는 것 하나만 반환
        # rag에서는 보통 가장 유사한 것 하나만 쓰면 충분할듯
        results = self.search(food_name, limit=1)

        if not results:
            return None

        return results[0]


if __name__ == "__main__":
    retriever = FoodRetriever()

    # 테스트용 검색어
    test_food = "짜장면"

    print(f"'{test_food}' 검색 결과")
    results = retriever.search(test_food)

    for r in results:
        print(r)

    print()
    print("가장 유사한 항목 1순위")
    best = retriever.get_best_match(test_food)
    print(best)