from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)

load_dotenv()

base_dir = Path(__file__).resolve().parent

embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

vector_store = Chroma(
    persist_directory=str(base_dir / "chroma_data"),
    collection_name="crm_orders",
    embedding_function=embedding_model,
)


SEGMENT_KEYWORDS = ("vip", "일반", "신규")
TRANSACTION_KEYWORDS = ("신용카드", "현금", "계좌이체")
PURCHASE_PATH_KEYWORDS = ("온라인", "오프라인")


def infer_filters_from_query(query: str):
    normalized_query = query.lower()
    conditions = []

    for keyword in SEGMENT_KEYWORDS:
        if keyword in normalized_query:
            conditions.append({"customer_segment_key": keyword})
            break

    for keyword in TRANSACTION_KEYWORDS:
        if keyword in normalized_query:
            conditions.append({"transaction_method_key": keyword.lower()})
            break

    for keyword in PURCHASE_PATH_KEYWORDS:
        if keyword in normalized_query:
            conditions.append({"purchase_path_key": keyword.lower()})
            break

    if not conditions:
        return None
    if len(conditions) == 1:
        return conditions[0]
    return {"$and": conditions}


def format_search_results(results):
    formatted_results = []

    for index, doc in enumerate(results, start=1):
        metadata = doc.metadata
        formatted_results.append(
            "\n".join(
                [
                    f"[검색 결과 {index}]",
                    f"고객명: {metadata.get('customer_name', '정보 없음')}",
                    f"고객 세그먼트: {metadata.get('customer_segment', '정보 없음')}",
                    f"차량구분: {metadata.get('vehicle_type', '정보 없음')}",
                    f"구매 제품: {metadata.get('product_name', '정보 없음')}",
                    f"거래 방식: {metadata.get('transaction_method', '정보 없음')}",
                    f"구매 경로: {metadata.get('purchase_path', '정보 없음')}",
                    doc.page_content,
                ]
            )
        )

    return "\n\n".join(formatted_results)


def search_docs(query: str, k: int = 5):
    filter_dict = infer_filters_from_query(query)
    search_kwargs = {"k": k}

    if filter_dict:
        search_kwargs["filter"] = filter_dict

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs=search_kwargs,
    )

    results = retriever.invoke(query)
    return results, filter_dict


model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
)

def build_prompt(query: str, context: str) -> str:
    return f"""
당신은 CRM 주문 데이터 분석 전문가입니다.

아래 검색 문서를 근거로만 답변하세요.
- 문서에 없는 사실은 추측하지 마세요.
- 필요한 경우 고객 세그먼트, 차량, 거래 방식, 구매 경로를 요약해서 설명하세요.
- 개인정보는 필요한 범위에서만 간단히 언급하세요.

질문:
{query}

검색 문서:
{context}
"""


def main():
    default_query = "VIP 고객 중 신용카드로 결제한 고객의 주요 구매 차량을 알려줘."
    try:
        query = input(
            "CRM 관련 질문을 입력하세요. 엔터를 누르면 기본 질문을 사용합니다.\n> "
        ).strip()
    except EOFError:
        query = ""
    query = query or default_query

    print(f"\n사용자 질문: {query}\n")

    results, applied_filters = search_docs(query=query, k=5)

    if applied_filters:
        print(f"적용된 필터: {applied_filters}\n")
    else:
        print("적용된 필터: 없음\n")

    if not results:
        print("검색 결과가 없습니다.")
        return

    context = format_search_results(results)
    print("검색된 문서 미리보기:")
    print(f"{context[:600]}...\n")

    response = model.invoke(build_prompt(query=query, context=context))

    print("최종 답변:")
    print(response.content)


if __name__ == "__main__":
    main()
