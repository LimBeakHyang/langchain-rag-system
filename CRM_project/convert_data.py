import os
import pandas as pd

def convert_to_utf8_csv(target_directory):
    # 1. 대상 폴더가 존재하는지 확인
    if not os.path.exists(target_directory):
        print(f"오류: {target_directory} 경로를 찾을 수 없습니다.")
        return

    # 2. 폴더 내의 모든 파일 목록 가져오기 (다중 파일 처리 로직)
    files = os.listdir(target_directory)
    
    for file_name in files:
        file_path = os.path.join(target_directory, file_name)
        
        # 파일 확장자 확인
        name, ext = os.path.splitext(file_name)
        ext = ext.lower()

        # 변환된 파일이 중복 처리되는 것을 방지 (선택 사항)
        if "_converted" in name:
            continue

        try:
            df = None
            
            # --- CASE 1: 엑셀 파일(.xlsx, .xls)인 경우 ---
            if ext in ['.xlsx', '.xls']:
                print(f"Excel 변환 중: {file_name}")
                df = pd.read_excel(file_path)
            
            # --- CASE 2: CSV 파일인 경우 ---
            elif ext == '.csv':
                print(f"CSV 인코딩 확인 및 변환 중: {file_name}")
                # 한국어 환경(EUC-KR/CP949)에서 생성된 CSV일 가능성을 고려하여 예외 처리
                try:
                    df = pd.read_csv(file_path, encoding='utf-8')
                except UnicodeDecodeError:
                    # UTF-8로 실패하면 한국어 기본 인코딩으로 시도
                    df = pd.read_csv(file_path, encoding='cp949')
            
            else:
                # 엑셀이나 CSV가 아니면 건너뜁니다.
                continue

            # --- 공통 처리: UTF-8(BOM 포함) CSV로 저장 ---
            # utf-8-sig는 엑셀에서 열었을 때 한글이 깨지지 않게 해주는 인코딩 방식입니다.
            output_file_name = f"{name}_converted.csv"
            output_path = os.path.join(target_directory, output_file_name)
            
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            print(f"성공: {output_file_name} 저장 완료.")

        except Exception as e:
            print(f"실패: {file_name} 처리 중 오류 발생 -> {e}")

if __name__ == "__main__":
    # 프로젝트 내 data 폴더 경로 설정
    # 사용자 환경에 맞춰 절대 경로 혹은 상대 경로를 사용하세요.
    DATA_DIR = r"C:\ChatBotProject\RAG_system\CRM_project\data"
    
    print("데이터 변환 작업을 시작합니다...")
    convert_to_utf8_csv(DATA_DIR)
    print("모든 작업이 종료되었습니다.")