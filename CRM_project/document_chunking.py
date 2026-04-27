import csv
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

CSV_PATH = "data/CRM_order.csv"


def _clean_text(value: str) -> str:
    return str(value).strip() if value is not None else ""


def _mask_phone(phone_number: str) -> str:
    phone_number = _clean_text(phone_number)
    parts = phone_number.split("-")
    if len(parts) == 3 and len(parts[2]) >= 4:
        return f"{parts[0]}-{parts[1]}-{parts[2][:2]}**"
    return phone_number


def _mask_email(email: str) -> str:
    email = _clean_text(email)
    if "@" not in email:
        return email

    local_part, domain = email.split("@", 1)
    if len(local_part) <= 2:
        masked_local = local_part[:1] + "*"
    else:
        masked_local = local_part[:2] + "*" * max(len(local_part) - 2, 1)

    return f"{masked_local}@{domain}"


base_documents = []
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as csv_file:
    reader = csv.DictReader(csv_file)
    for row in reader:
        record_id = _clean_text(row["번호"])
        customer_name = _clean_text(row["이름 (Name)"])
        birth_date = _clean_text(row["생년월일 (Date of Birth)"])
        gender = _clean_text(row["성별 (Gender)"])
        phone_number = _mask_phone(row["휴대폰번호 (Phone Number)"])
        email = _mask_email(row["이메일 (Email)"])
        address = _clean_text(row["주소 (Address)"])
        user_id = _clean_text(row["아이디 (User ID)"])
        registration_date = _clean_text(row["가입일 (Registration Date)"])
        customer_segment = _clean_text(row["고객 세그먼트 (Customer Segment)"])
        vehicle_type = _clean_text(row["차량구분(vehicle types)"])
        product_name = _clean_text(row["구매한 제품 (Purchased Product)"])
        purchase_date = _clean_text(row["제품 구매 날짜 (Purchase Date)"])
        transaction_amount = _clean_text(row["거래 금액 (Transaction Amount)"])
        transaction_method = _clean_text(row["거래 방식 (Transaction Method)"])
        purchase_frequency = _clean_text(row["제품 구매 빈도 (Purchase Frequency)"])
        purchase_path = _clean_text(row["제품 구매 경로 (Purchase Path)"])

        page_content = "\n".join(
            [
                f"고객번호: {record_id}",
                f"고객명: {customer_name}",
                f"생년월일: {birth_date}",
                f"성별: {gender}",
                f"휴대폰번호: {phone_number}",
                f"이메일: {email}",
                f"주소: {address}",
                f"아이디: {user_id}",
                f"가입일: {registration_date}",
                f"고객 세그먼트: {customer_segment}",
                f"차량구분: {vehicle_type}",
                f"구매 제품: {product_name}",
                f"제품 구매 날짜: {purchase_date}",
                f"거래 금액: {transaction_amount}",
                f"거래 방식: {transaction_method}",
                f"구매 빈도: {purchase_frequency}",
                f"구매 경로: {purchase_path}",
            ]
        )

        base_documents.append(
            Document(
                page_content=page_content,
                metadata={
                    "source_type": "crm_order",
                    "category": "CRM Customer Order",
                    "record_id": record_id,
                    "customer_name": customer_name,
                    "user_id": user_id,
                    "customer_segment": customer_segment,
                    "vehicle_type": vehicle_type,
                    "product_name": product_name,
                    "transaction_method": transaction_method,
                    "purchase_path": purchase_path,
                    "customer_segment_key": customer_segment.lower(),
                    "transaction_method_key": transaction_method.lower(),
                    "purchase_path_key": purchase_path.lower(),
                },
            )
        )

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
)

crm_chunks = text_splitter.split_documents(base_documents)

print(f"CRM 주문 문서 생성 완료: {len(base_documents)}건")
print(f"CRM 주문 청크 생성 완료: {len(crm_chunks)}개")