import hashlib
import hmac
import time
import requests
import json
import base64
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional

class NaverKeywordTool:
    def __init__(self, api_key: str, api_secret: str, customer_id: str):
        """
        네이버 검색광고 API 키워드 도구 초기화
        
        Args:
            api_key: API 라이선스 키
            api_secret: API 시크릿 키
            customer_id: 고객 ID
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.customer_id = customer_id
        self.base_url = "https://api.naver.com"
        self.endpoint = "/keywordstool"
    
    def _generate_signature(self, timestamp: str, method: str, uri: str) -> str:
        """
        API 요청을 위한 서명 생성
        
        Args:
            timestamp: Unix 타임스탬프 (밀리초)
            method: HTTP 메서드
            uri: 요청 URI
            
        Returns:
            생성된 서명 (base64 인코딩)
        """
        message = f"{timestamp}.{method}.{uri}"
        print(f"서명 생성 메시지: {message}")
        
        # HMAC-SHA256 서명 생성
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).digest()
        
        # base64 인코딩
        base64_signature = base64.b64encode(signature).decode('utf-8')
        print(f"생성된 서명: {base64_signature}")
        
        return base64_signature
    
    def _get_headers(self, timestamp: str, signature: str) -> Dict[str, str]:
        """
        API 요청을 위한 헤더 생성
        
        Args:
            timestamp: Unix 타임스탬프
            signature: 생성된 서명
            
        Returns:
            HTTP 헤더 딕셔너리
        """
        headers = {
            "X-Timestamp": timestamp,
            "X-API-KEY": self.api_key,
            "X-Customer": self.customer_id,
            "X-Signature": signature,
            "Content-Type": "application/json"
        }
        
        print(f"요청 헤더:")
        for key, value in headers.items():
            if key == "X-API-KEY":
                print(f"  {key}: {value[:20]}...")
            elif key == "X-Signature":
                print(f"  {key}: {value}")
            else:
                print(f"  {key}: {value}")
        
        return headers
    
    def search_keywords(self, hint_keywords: List[str], show_detail: int = 0) -> Optional[List[Dict]]:
        """
        키워드 검색 수행
        
        Args:
            hint_keywords: 키워드 힌트 리스트 (최대 5개)
            show_detail: 상세 정보 여부 (1: 상세, 0: 기본)
            
        Returns:
            키워드 검색 결과 리스트
        """
        if len(hint_keywords) > 5:
            raise ValueError("키워드는 최대 5개까지 입력 가능합니다.")
        
        # 현재 타임스탬프 (밀리초)
        timestamp = str(int(time.time() * 1000))
        print(f"타임스탬프: {timestamp}")
        
        # 요청 파라미터 구성
        params = {
            "hintKeywords": ",".join(hint_keywords),
            "showDetail": show_detail
        }
        print(f"요청 파라미터: {params}")
        
        # 서명 생성
        signature = self._generate_signature(timestamp, "GET", self.endpoint)
        
        # 헤더 생성
        headers = self._get_headers(timestamp, signature)
        
        try:
            print(f"\nAPI 요청 URL: {self.base_url}{self.endpoint}")
            response = requests.get(
                f"{self.base_url}{self.endpoint}",
                params=params,
                headers=headers
            )
            
            print(f"응답 상태 코드: {response.status_code}")
            print(f"응답 헤더: {dict(response.headers)}")
            
            if response.status_code == 200:
                # 응답 데이터 구조 확인
                response_data = response.json()
                print(f"응답 데이터 타입: {type(response_data)}")
                print(f"응답 데이터 키: {list(response_data.keys()) if isinstance(response_data, dict) else '리스트'}")
                print(f"응답 데이터: {response_data}")
                
                # 응답 구조 분석
                if isinstance(response_data, dict):
                    for key, value in response_data.items():
                        if isinstance(value, list):
                            print(f"키 '{key}'의 리스트 길이: {len(value)}")
                            if len(value) > 0:
                                print(f"첫 번째 항목 예시: {value[0]}")
                        else:
                            print(f"키 '{key}'의 값: {value}")
                
                return response_data
            else:
                print(f"API 요청 실패: {response.status_code}")
                print(f"응답 내용: {response.text}")
                return None
                
        except Exception as e:
            print(f"키워드 검색 중 오류 발생: {str(e)}")
            return None
    
    def extract_keyword_stats(self, search_results, original_keywords) -> List[Dict]:
        """
        검색 결과에서 입력한 키워드와 연관 키워드 모두 추출
        
        Args:
            search_results: API 응답 결과
            original_keywords: 사용자가 입력한 원본 키워드 리스트
            
        Returns:
            입력한 키워드와 연관 키워드의 통계 정보
        """
        print(f"extract_keyword_stats 호출됨")
        print(f"search_results 타입: {type(search_results)}")
        print(f"original_keywords: {original_keywords}")
        
        extracted_data = []
        
        # 응답 데이터 구조에 따라 처리
        if isinstance(search_results, dict):
            # 딕셔너리인 경우
            if 'keywordList' in search_results:
                results = search_results['keywordList']
            elif 'relKeywordList' in search_results:
                results = search_results['relKeywordList']
            else:
                print(f"예상치 못한 응답 구조: {search_results}")
                return []
        elif isinstance(search_results, list):
            # 리스트인 경우
            results = search_results
        else:
            print(f"지원하지 않는 응답 타입: {type(search_results)}")
            return []
        
        print(f"처리할 결과 개수: {len(results)}")
        
        # 모든 키워드 결과 추출 (입력한 키워드 + 연관 키워드)
        for i, result in enumerate(results):
            print(f"결과 {i+1}: {result}")
            
            if isinstance(result, dict):
                keyword = result.get("relKeyword", "")
                
                # 검색량을 숫자로 변환 (<10은 0으로, 숫자는 그대로)
                pc_count = result.get("monthlyPcQcCnt", "0")
                mobile_count = result.get("monthlyMobileQcCnt", "0")
                
                # <10 등의 문자열을 0으로 변환
                if isinstance(pc_count, str) and not pc_count.isdigit():
                    pc_count = "0"
                if isinstance(mobile_count, str) and not mobile_count.isdigit():
                    mobile_count = "0"
                
                # 총합 계산
                total_count = int(pc_count) + int(mobile_count)
                
                keyword_data = {
                    "keyword": keyword,
                    "monthlyPcQcCnt": pc_count,
                    "monthlyMobileQcCnt": mobile_count,
                    "totalCount": str(total_count)
                }
                extracted_data.append(keyword_data)
                print(f"키워드 '{keyword}' 추가됨 - PC: {pc_count}, 모바일: {mobile_count}, 총합: {total_count}")
            else:
                print(f"결과 {i+1}이 딕셔너리가 아님: {type(result)}")
        
        print(f"최종 추출된 키워드 수: {len(extracted_data)}")
        return extracted_data

def format_search_results(extracted_stats, original_keywords):
    """
    검색 결과를 요청된 형식으로 포맷팅
    
    Args:
        extracted_stats: 추출된 통계 데이터
        original_keywords: 원본 입력 키워드
        
    Returns:
        포맷팅된 결과 리스트
    """
    formatted_results = []
    
    # 입력한 키워드 먼저 추가 (정확히 일치하는 것)
    for keyword in original_keywords:
        # 입력한 키워드와 일치하는 결과 찾기
        matching_result = None
        for result in extracted_stats:
            if result["keyword"] == keyword:
                matching_result = result
                break
        
        if matching_result:
            formatted_results.append({
                "keyword": f"-{keyword}",
                "monthlyPcQcCnt": matching_result["monthlyPcQcCnt"],
                "monthlyMobileQcCnt": matching_result["monthlyMobileQcCnt"],
                "totalCount": matching_result["totalCount"]
            })
            print(f"입력 키워드 '{keyword}' 일치 - 추가됨")
        else:
            # 입력한 키워드가 결과에 없는 경우 0으로 설정
            formatted_results.append({
                "keyword": f"-{keyword}",
                "monthlyPcQcCnt": "0",
                "monthlyMobileQcCnt": "0",
                "totalCount": "0"
            })
            print(f"입력 키워드 '{keyword}' 결과 없음 - 0으로 설정")
    
    # 연관 키워드 추가 (입력한 키워드가 아닌 것들)
    for result in extracted_stats:
        if result["keyword"] not in original_keywords:
            formatted_results.append({
                "keyword": result["keyword"],
                "monthlyPcQcCnt": result["monthlyPcQcCnt"],
                "monthlyMobileQcCnt": result["monthlyMobileQcCnt"],
                "totalCount": result["totalCount"]
            })
            print(f"연관 키워드 '{result['keyword']}' 추가됨")
    
    print(f"최종 포맷팅된 결과 수: {len(formatted_results)}")
    return formatted_results

def get_api_credentials():
    """
    env.example에서 제공된 API 정보를 반환합니다.
    """
    api_key = "0100000000e94e36c0a132c6ecb6bb7520b55e1d07d7bb3c3879649ee6a59132812ce51fdb"
    api_secret = "AQAAAACrrUsgqo67lhZk50k/GZvMiim9EHy3gmoS+bohGe825w=="
    customer_id = "1897469"
    
    return api_key, api_secret, customer_id

def main():
    """
    메인 실행 함수
    """
    print("=== 네이버 키워드 도구 ===")
    
    # API 정보 로드
    api_key, api_secret, customer_id = get_api_credentials()
    
    print(f"API 키: {api_key[:20]}...")
    print(f"고객 ID: {customer_id}")
    print("env.example의 API 정보를 사용하여 키워드 검색을 시작합니다.")
    print("-" * 50)
    
    # 키워드 도구 인스턴스 생성
    keyword_tool = NaverKeywordTool(api_key, api_secret, customer_id)
    
    while True:
        print("\n--- 키워드 검색 ---")
        print("1. 키워드 검색")
        print("2. 종료")
        
        choice = input("선택하세요 (1-2): ").strip()
        
        if choice == "1":
            # 키워드 입력
            keywords_input = input("검색할 키워드를 쉼표로 구분하여 입력하세요 (최대 5개): ").strip()
            keywords = [k.strip() for k in keywords_input.split(",") if k.strip()]
            
            if not keywords:
                print("키워드를 입력해주세요.")
                continue
            
            if len(keywords) > 5:
                print("키워드는 최대 5개까지 입력 가능합니다.")
                continue
            
            print(f"\n검색 중: {', '.join(keywords)}")
            
            # 키워드 검색 수행
            search_results = keyword_tool.search_keywords(keywords)
            
            if search_results:
                # 필요한 통계 정보만 추출
                extracted_stats = keyword_tool.extract_keyword_stats(search_results, keywords)
                
                # 결과를 요청된 형식으로 포맷팅
                formatted_results = format_search_results(extracted_stats, keywords)
                
                print(f"\n검색 결과 ({len(formatted_results)}개):")
                print("-" * 100)
                print(f"{'키워드':<25} {'PC 검색량':<12} {'모바일 검색량':<15} {'총합':<8}")
                print("-" * 100)
                
                for stat in formatted_results:
                    print(f"{stat['keyword']:<25} {stat['monthlyPcQcCnt']:<12} {stat['monthlyMobileQcCnt']:<15} {stat['totalCount']:<8}")
                
                # 결과를 Excel 파일로 저장
                today = datetime.now().strftime("%Y%m%d")
                filename = f"[키워드_{today}].xlsx"
                
                # DataFrame 생성 및 컬럼명 한글로 변경
                df = pd.DataFrame(formatted_results)
                df.columns = ['키워드', 'PC 검색량', '모바일 검색량', '총 검색량']
                
                # Excel 파일로 저장
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='키워드검색결과', index=False)
                    
                    # 워크시트 가져오기
                    worksheet = writer.sheets['키워드검색결과']
                    
                    # 컬럼 너비 자동 조정
                    for column in worksheet.columns:
                        max_length = 0
                        column_letter = column[0].column_letter
                        for cell in column:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except:
                                pass
                        adjusted_width = min(max_length + 2, 50)
                        worksheet.column_dimensions[column_letter].width = adjusted_width
                
                print(f"\n검색 결과가 '{filename}' 파일로 저장되었습니다.")
                print(f"파일명: {filename}")
                
            else:
                print("키워드 검색에 실패했습니다.")
        
        elif choice == "2":
            print("프로그램을 종료합니다.")
            break
        
        else:
            print("잘못된 선택입니다. 1 또는 2를 입력해주세요.")

if __name__ == "__main__":
    main()
