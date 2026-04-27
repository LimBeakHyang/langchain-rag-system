from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_chroma import Chroma
from pydantic import BaseModel, Field
from langchain.tools import tool
from langchain.agents import create_agent

# 환경 변수 로드
load_dotenv()

# 임베딩 모델
embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

# 벡터 DB 로드
vector_store = Chroma(
    persist_directory="chroma_data",
    embedding_function=embedding_model
)


# =========================
# 1. 입력 스키마 정의
# =========================
class SearchInput(BaseModel):
    query: str = Field(description="검색할 질문이나 키워드")
    source_type: str = Field(
        default="all",
        description="검색 대상: 'glossary'(AI), 'insurance'(보험), 'all'(전체)"
    )
    k: int = Field(default=3, description="반환할 결과 개수")


# =========================
# 2. 검색 도구 정의
# =========================
@tool(args_schema=SearchInput, description="RAG 지식베이스에서 관련 문서를 검색합니다.")
def search_docs(query, source_type="all", k=3):
    """
    RAG 지식베이스에서 관련 문서를 검색합니다.
    """

    # 필터 설정
    if source_type == "all":
        filter_dict = None
    else:
        filter_dict = {"source_type": source_type}

    # Retriever 생성
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": k,
            "filter": filter_dict
        }
    )

    # 검색 실행
    results = retriever.invoke(query)

    if not results:
        return "검색 결과가 없습니다."

    return results


# =========================
# 3. LLM 설정
# =========================
model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)

tools = [search_docs]


# =========================
# 4. 시스템 프롬프트
# =========================
system_prompt = """
당신은 AI 기술, 파이썬, 펫보험 전문가입니다.

답변 전 반드시:
1. search_docs 도구를 사용하여 검색하세요
2. query에 사용자 질문 전달
3. source_type 선택:
   - glossary: AI/파이썬
   - insurance: 보험
   - all: 모르면 전체

4. 정보 부족하면 k 증가
5. 문서 기반으로 답변
6. 없는 정보는 없다고 명시
"""


# =========================
# 5. Agent 생성
# =========================
rag_agent = create_agent(
    model=model,
    tools=tools,
    system_prompt=system_prompt
)


# =========================
# 6. 실행 (스트리밍 로그)
# =========================
query = "펫보험의 자기부담금은 어떻게 되나요?"

messages = [
    {
        "role": "user",
        "content": query
    }
]

print(f"사용자 질문: {query}\n")

for chunk in rag_agent.stream(
    {"messages": messages},
    stream_mode="values"
):

    latest_msg = chunk["messages"][-1]

    # AI 생각 과정
    if latest_msg.__class__.__name__ == "AIMessage":
        if latest_msg.content:
            print(f"Agent 생각:\n{latest_msg.content[:150]}...\n")

        # 도구 호출
        if latest_msg.tool_calls:
            for tc in latest_msg.tool_calls:
                print(f"도구 호출: {tc['name']}")
                print(f"입력: {tc['args']}\n")

    # 도구 결과
    elif latest_msg.__class__.__name__ == "ToolMessage":
        print("도구 결과:")
        print(f"{latest_msg.content[:200]}...\n")

# 최종 답변
print("\n최종 응답:")
print(chunk["messages"][-1].content)