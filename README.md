# RAG System 실습 프로젝트

## 1. 프로젝트 개요

이 프로젝트는 LangChain, Chroma DB, Gemini API를 사용하여 문서 기반 질의응답 시스템을 만드는 RAG 실습 프로젝트입니다.

RAG는 Retrieval-Augmented Generation의 약자로, AI가 단순히 자신의 학습 지식으로 답변하는 것이 아니라, 사용자가 제공한 문서를 검색한 뒤 그 내용을 근거로 답변하는 구조입니다.

현재 프로젝트에서는 다음 두 종류의 문서를 사용합니다.

- AI / Python 용어 문서
- 펫보험 약관 PDF 문서

---

## 2. 전체 흐름

```text
문서 파일
↓
document_chunking.py
↓
문서 로드 + 청킹 + 메타데이터 추가
↓
create_vector_db.py
↓
임베딩 생성 + Chroma DB 저장
↓
RAG_Agent.py
↓
질문 입력 + 자동 카테고리 선택 + 검색 + 답변 생성
```

---

## 3. 폴더 구조

```text
RAG_system/
├── data/
│   ├── Python_AI_Glossary_Guide.txt
│   └── meritz_pet_insurance.pdf
│
├── chroma_data/
│   └── Chroma DB 저장 폴더
│
├── .env
├── document_chunking.py
├── create_vector_db.py
├── retriever_search.py
├── RAG_Agent.py
└── README.md
```

---

## 4. 각 파일 역할

### 4.1 `.env`

Gemini API 키를 저장하는 파일입니다.

```env
GOOGLE_API_KEY=본인의_Gemini_API_Key
```

주의사항:

```text
GOOGLE_API_KEY=AIza...
```

형식으로 작성해야 합니다.

잘못된 예시는 아래와 같습니다.

```env
GOOGLE_API_KEY : AIza...
GOOGLE_API_KEY = AIza...
"GOOGLE_API_KEY=AIza..."
```

---

### 4.2 `document_chunking.py`

문서를 불러오고 작은 청크로 나누는 파일입니다.

주요 역할:

- 텍스트 파일 로드
- PDF 파일 로드
- 문서를 일정 크기로 분할
- 각 청크에 메타데이터 추가

예시 메타데이터:

```python
chunk.metadata["source_type"] = "glossary"
chunk.metadata["category"] = "AI & Python"
```

```python
chunk.metadata["source_type"] = "insurance"
chunk.metadata["category"] = "Pet Insurance"
```

이 메타데이터는 나중에 AI가 문서를 구분해서 검색할 때 사용됩니다.

---

### 4.3 `create_vector_db.py`

청킹된 문서를 임베딩하고 Chroma DB에 저장하는 파일입니다.

주요 역할:

- `document_chunking.py`에서 만든 청크 불러오기
- Gemini 임베딩 모델 사용
- Chroma DB 생성
- `chroma_data` 폴더에 저장

Gemini 임베딩 모델:

```python
GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)
```

실행 후 `chroma_data` 폴더가 생성되면 벡터 DB 저장이 완료된 것입니다.

---

### 4.4 `retriever_search.py`

저장된 Chroma DB를 불러와 검색 테스트를 하는 파일입니다.

주요 역할:

- Chroma DB 로드
- 전체 문서 검색
- 필터 검색
- MMR 검색 테스트

검색 방식 예시:

```python
retriever = retrieved_vectorstore.as_retriever()
```

필터 검색 예시:

```python
retriever = retrieved_vectorstore.as_retriever(
    search_kwargs={
        "filter": {"source_type": "insurance"}
    }
)
```

MMR 검색 예시:

```python
mmr_retriever = retrieved_vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 5,
        "fetch_k": 20
    }
)
```

---

### 4.5 `RAG_Agent.py`

최종 RAG Agent 파일입니다.

주요 역할:

- 사용자 질문 입력
- AI가 질문 카테고리 자동 판단
- 적절한 문서 검색
- 검색 결과 기반 답변 생성
- 부족하면 `k=10`으로 확장 검색

현재 추천 구조:

```text
질문
↓
AI가 source_type 자동 선택
↓
1차 검색 k=5
↓
답변 생성
↓
답변 부족 판단
↓
부족하면 k=10 재검색
↓
최종 답변
```

---

## 5. 실행 순서

### 5.1 가상환경 활성화

PowerShell 기준:

```powershell
cd C:\ChatBotProject\RAG_system
.\.venv\Scripts\Activate.ps1
```

정상적으로 활성화되면 앞에 `(.venv)`가 표시됩니다.

```powershell
(.venv) PS C:\ChatBotProject\RAG_system>
```

---

### 5.2 필요한 패키지 설치

```powershell
pip install python-dotenv
pip install langchain
pip install langchain-chroma
pip install langchain-google-genai
pip install chromadb
pip install pypdf
```

---

### 5.3 문서 로드 및 청킹 확인

```powershell
python document_chunking.py
```

정상 출력 예시:

```text
AI 용어 청킹: 230개 청크로 분할
펫보험 청킹: 259개 청크로 분할
```

---

### 5.4 벡터 DB 생성

```powershell
python create_vector_db.py
```

정상적으로 실행되면 `chroma_data` 폴더가 생성됩니다.

---

### 5.5 검색 테스트

```powershell
python retriever_search.py
```

검색 결과 예시:

```text
검색 결과 문서 수: 4개
```

---

### 5.6 RAG Agent 실행

```powershell
python RAG_Agent.py
```

---

## 6. 중요한 개념 정리

### 6.1 Chunk

Chunk는 긴 문서를 AI가 검색하기 쉽게 작은 조각으로 나눈 것입니다.

```python
chunk_size=200
chunk_overlap=20
```

의미:

- `chunk_size`: 한 조각의 크기
- `chunk_overlap`: 앞뒤 문맥이 끊기지 않도록 겹치는 범위

---

### 6.2 Embedding

Embedding은 텍스트를 숫자 벡터로 바꾸는 작업입니다.

예시:

```text
"OOP란 무엇인가?"
↓
[0.12, -0.35, 0.88, ...]
```

AI는 이 숫자 벡터를 이용해 질문과 문서의 의미적 유사도를 계산합니다.

---

### 6.3 Vector DB

Vector DB는 임베딩된 문서를 저장하는 데이터베이스입니다.

이 프로젝트에서는 Chroma DB를 사용합니다.

```text
chroma_data/
```

폴더가 바로 벡터 DB 저장 위치입니다.

---

### 6.4 Retriever

Retriever는 질문과 가장 관련 있는 문서를 찾아오는 검색기입니다.

기본 검색:

```python
retriever = vector_store.as_retriever()
```

이 경우 기본적으로 관련 문서 4개를 가져옵니다.

---

### 6.5 k 값

`k`는 검색 결과로 가져올 문서 개수입니다.

```python
search_kwargs={"k": 5}
```

의미:

```text
질문과 가장 관련 있는 청크 5개를 가져온다
```

추천 기준:

```text
k=3 : 간단한 정의 질문
k=5 : 일반 질문
k=10 : 약관, 계약서, 긴 문서 질문
```

---

### 6.6 Metadata Filter

메타데이터 필터는 특정 문서만 검색하도록 제한하는 기능입니다.

예시:

```python
filter_dict = {"source_type": "insurance"}
```

의미:

```text
펫보험 문서만 검색
```

---

### 6.7 MMR 검색

MMR은 Maximal Marginal Relevance의 약자입니다.

일반 검색은 가장 비슷한 문서만 가져옵니다.

MMR은 비슷하면서도 서로 다른 내용을 가져옵니다.

```python
search_type="mmr"
```

사용 목적:

```text
중복 줄이기
다양한 근거 확보
전체 요약에 유리
```

---

## 7. 현재 RAG Agent 구조

현재 추천하는 단순 안정형 구조는 다음과 같습니다.

```text
사용자 질문
↓
AI가 source_type 판단
↓
source_type 고정
↓
1차 검색 k=5
↓
답변 생성
↓
AI가 답변 충분성 판단
↓
부족하면 같은 질문으로 k=10 재검색
↓
최종 답변
```

이 구조에서는 질문 재작성은 하지 않습니다.

이유:

- 질문 재작성 시 원래 의도가 흐려질 수 있음
- 예를 들어 "펫보험 자기부담금"이 "보험금 지급 시 본인 부담 비율"로 바뀌면 펫보험 맥락이 약해질 수 있음
- 현재 학습 목표는 AI가 카테고리를 자동 선택하는 구조를 이해하는 것이므로 단순한 k 확장이 더 안정적임

---

## 8. 현재 구조의 장점과 한계

### 장점

```text
문서 기반 답변 가능
질문에 따라 카테고리 자동 선택 가능
필터를 통해 문서 오염 방지
k 확장으로 누락 일부 보완 가능
```

### 한계

```text
전체 문서를 전부 읽는 구조는 아님
검색된 일부 청크만 보고 답변함
k가 너무 작으면 누락 가능
k가 너무 크면 노이즈 증가 가능
```

중요한 이해:

```text
RAG는 모든 문서를 완벽히 읽는 시스템이 아니라,
질문과 가장 관련 있는 문서를 선택해서 답변하는 시스템입니다.
```

---

## 9. 추천 실행 방식

처음 한 번:

```powershell
python document_chunking.py
python create_vector_db.py
```

이후 질문 답변만 할 때:

```powershell
python RAG_Agent.py
```

문서가 바뀌면 다시 실행:

```powershell
python document_chunking.py
python create_vector_db.py
```

---

## 10. 자주 발생한 오류 정리

### 10.1 `ModuleNotFoundError`

예시:

```text
No module named 'langchain_chroma'
```

해결:

```powershell
pip install langchain-chroma
```

---

### 10.2 `No module named 'pypdf'`

해결:

```powershell
pip install pypdf
```

---

### 10.3 API Key 오류

예시:

```text
api_key client option must be set
```

해결:

`.env` 파일 확인

```env
GOOGLE_API_KEY=AIza...
```

그리고 코드에서:

```python
load_dotenv()
```

사용 여부 확인

---

### 10.4 OpenAI 코드와 Gemini 코드 혼동

OpenAI 사용 코드:

```python
from langchain_openai import OpenAIEmbeddings
```

Gemini 사용 코드:

```python
from langchain_google_genai import GoogleGenerativeAIEmbeddings
```

현재 프로젝트는 Gemini 기준입니다.

---

### 10.5 경로 오류

현재 위치가:

```powershell
C:\ChatBotProject\RAG_system
```

이라면 문서 경로는 이렇게 작성합니다.

```python
TextLoader("data/Python_AI_Glossary_Guide.txt", encoding="utf-8")
PyPDFLoader("data/meritz_pet_insurance.pdf")
```

상위 폴더에서 실행할 경우 경로가 달라질 수 있으므로 가능하면 항상 `RAG_system` 폴더 안에서 실행합니다.

---

## 11. 최종 요약

이 프로젝트는 다음 과정을 학습합니다.

```text
1. 문서 로드
2. 문서 청킹
3. 메타데이터 추가
4. 임베딩 생성
5. Chroma DB 저장
6. 검색 테스트
7. AI Agent 기반 자동 검색
8. 문서 기반 답변 생성
9. 부족하면 k 확장 검색
```

현재 구조는 실습용으로 안정적인 RAG Agent 구조입니다.

가장 중요한 핵심은 다음입니다.

```text
AI가 질문을 보고 source_type을 자동 선택한다.
선택된 카테고리 안에서 k=5 검색한다.
답변이 부족하면 같은 질문으로 k=10까지 확장한다.
질문 재작성은 현재 단계에서는 사용하지 않는다.
```
