from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from document_chunking import crm_chunks

load_dotenv()

base_dir = Path(__file__).resolve().parent

embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

persist_directory = str(base_dir / "chroma_data")
collection_name = "crm_orders"

print("CRM 전용 Chroma DB를 생성합니다. 잠시만 기다려주세요...")

vectorstore = Chroma.from_documents(
    documents=crm_chunks,
    embedding=embedding_model,
    persist_directory=persist_directory,
    collection_name=collection_name,
)

print(
    f"벡터 데이터베이스가 '{persist_directory}' 폴더의 "
    f"'{collection_name}' 컬렉션으로 저장되었습니다."
)
