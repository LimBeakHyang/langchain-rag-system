import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from document_chunking import ai_chunks, insurance_chunks

load_dotenv()

# ✅ 최신 지원 모델인 gemini-embedding-001 로 변경합니다.
embedding_model = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

all_chunks = ai_chunks + insurance_chunks
persist_directory = "chroma_data"

print("Chroma DB를 생성 중입니다. 시간이 다소 소요될 수 있습니다...")

vectorstore = Chroma.from_documents(
    documents=all_chunks,
    embedding=embedding_model,
    persist_directory=persist_directory
)

print(f"벡터 데이터베이스가 '{persist_directory}' 폴더에 성공적으로 저장되었습니다.")