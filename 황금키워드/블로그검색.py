# 네이버 검색 API 예제 - 블로그 검색
import os
import sys
import urllib.request
import urllib.parse
import json

# API 키 설정
client_id = "J1OdSXHe16NE8StC6dyI"
client_secret = "h6QJ_EuFcD"

# 사용자로부터 검색어 입력 받기
search_query = input("검색어를 입력하세요: ").strip()
if not search_query:
    search_query = "동래정"
    print(f"검색어를 입력하지 않아 기본값 '{search_query}'을 사용합니다.")

print(f"검색어: {search_query}")
encText = urllib.parse.quote(search_query)

# API URL 설정
url = "https://openapi.naver.com/v1/search/blog?query=" + encText  # JSON 결과
# url = "https://openapi.naver.com/v1/search/blog.xml?query=" + encText  # XML 결과

# HTTP 요청 생성
request = urllib.request.Request(url)
request.add_header("X-Naver-Client-Id", client_id)
request.add_header("X-Naver-Client-Secret", client_secret)

try:
    # API 요청 실행
    response = urllib.request.urlopen(request)
    rescode = response.getcode()
    
    if rescode == 200:
        response_body = response.read()
        # JSON 응답 파싱
        json_data = json.loads(response_body.decode('utf-8'))
        
        # Total 문서 수만 출력
        total_count = json_data.get('total', 0)
        print(f"총 검색 결과: {total_count:,}개")
        
    else:
        print("Error Code:", rescode)
        
except urllib.error.URLError as e:
    print("네트워크 오류:", e)
except Exception as e:
    print("오류 발생:", e)
