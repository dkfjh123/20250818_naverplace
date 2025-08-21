from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time
import pandas as pd
from datetime import datetime
import json
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 환경변수에서 설정값 읽기
SEARCH_KEYWORD = os.getenv('SEARCH_KEYWORD', '강남맛집')  # 기본값: 강남맛집
WAIT_TIME = int(os.getenv('WAIT_TIME', '10'))  # 기본값: 10초
MAX_PAGES = int(os.getenv('MAX_PAGES', '5'))  # 기본값: 5페이지

print(f"=== 설정 정보 ===")
print(f"검색어: {SEARCH_KEYWORD}")
print(f"대기시간: {WAIT_TIME}초")
print(f"최대페이지: {MAX_PAGES}페이지")
print(f"================\n")

def setup_driver():
    """Chrome 드라이버 설정"""
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Chrome 드라이버 생성
    driver = webdriver.Chrome(options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def search_naver_place(driver, search_query):
    """네이버 플레이스에서 검색 수행"""
    try:
        # 네이버 지도 페이지로 이동
        driver.get("https://map.naver.com/")
        print(f"네이버 지도 페이지 로딩 완료")
        
        # 검색창이 로드될 때까지 대기
        wait = WebDriverWait(driver, 10)
        search_input = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input.input_search"))
        )
        
        # 검색어 입력
        search_input.clear()
        search_input.send_keys(SEARCH_KEYWORD)
        print(f"검색어 '{SEARCH_KEYWORD}' 입력 완료")
        
        # 엔터키로 검색 실행
        search_input.send_keys(Keys.RETURN)
        print("검색 실행 완료")
        
        # 검색 결과 로딩 대기
        time.sleep(WAIT_TIME)
        
        return True
        
    except Exception as e:
        print(f"검색 중 오류 발생: {e}")
        return False

def switch_to_search_iframe(driver):
    """검색 결과 iframe으로 전환"""
    try:
        wait = WebDriverWait(driver, 15)
        
        # iframe이 로드될 때까지 대기
        iframe = wait.until(
            EC.presence_of_element_located((By.ID, "searchIframe"))
        )
        
        # iframe으로 전환
        driver.switch_to.frame(iframe)
        print("검색 결과 iframe으로 전환 완료")
        
        # iframe 내부 로딩 대기
        time.sleep(3)
        
        return True
        
    except Exception as e:
        print(f"iframe 전환 중 오류 발생: {e}")
        return False

def scroll_to_bottom(driver):
    """검색 결과를 끝까지 스크롤하여 모든 결과 로드"""
    try:
        print("검색 결과 스크롤 시작...")
        
        # 스크롤 컨테이너 찾기
        scroll_container = driver.find_element(By.CSS_SELECTOR, "#_pcmap_list_scroll_container")
        
        last_height = driver.execute_script("return arguments[0].scrollHeight", scroll_container)
        scroll_count = 0
        
        while True:
            # 현재 스크롤 위치에서 아래로 스크롤
            driver.execute_script("arguments[0].scrollTo(0, arguments[0].scrollHeight);", scroll_container)
            
            # 새로운 콘텐츠가 로드될 때까지 대기
            time.sleep(2)
            
            # 새로운 높이 계산
            new_height = driver.execute_script("return arguments[0].scrollHeight", scroll_container)
            scroll_count += 1
            
            print(f"스크롤 {scroll_count}회 완료 (현재 높이: {new_height})")
            
            # 높이가 더 이상 변하지 않으면 스크롤 완료
            if new_height == last_height:
                print("모든 검색 결과를 로드했습니다.")
                break
                
            last_height = new_height
            
            # 무한 루프 방지를 위한 최대 스크롤 횟수 제한
            if scroll_count >= 50:
                print("최대 스크롤 횟수에 도달했습니다.")
                break
        
        return True
        
    except Exception as e:
        print(f"스크롤 중 오류 발생: {e}")
        return False

def extract_place_names_with_ranking(driver):
    """검색 결과에서 상호명과 순위 추출"""
    try:
        print("\n=== 상호명과 순위 추출 시작 ===")
        
        # 검색 결과 li 요소들 찾기 (여러 셀렉터 시도)
        li_selectors = [
            "#_pcmap_list_scroll_container > ul > li",
            "#_pcmap_list_scroll_container ul li",
            "#_pcmap_list_scroll_container li",
            "li.UEzoS",
            "li.rTjJo"
        ]
        
        search_results = []
        for selector in li_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    search_results = elements
                    print(f"셀렉터 '{selector}'로 {len(elements)}개 요소 발견")
                    break
            except Exception as e:
                continue
        
        if not search_results:
            print("검색 결과 li 요소를 찾을 수 없습니다.")
            return []
        
        print(f"총 {len(search_results)}개의 검색 결과 li 요소 발견")
        
        place_rankings = []
        
        for i, li_elem in enumerate(search_results, 1):
            try:
                # 상호명 찾기 (여러 셀렉터 시도)
                name_selectors = [
                    "span.YwYLL",
                    "span.TYaxT", 
                    ".TYaxT",
                    "a.place_bluelink span",
                    ".place_bluelink span",
                    ".bSoi3 span",
                    ".CHC5F span",
                    "span[class*='TYax']",
                    "span[class*='place']"
                ]
                
                name_elem = None
                for name_selector in name_selectors:
                    try:
                        name_elem = li_elem.find_element(By.CSS_SELECTOR, name_selector)
                        if name_elem and name_elem.text.strip():
                            break
                    except:
                        continue
                
                if name_elem:
                    place_name = name_elem.text.strip()
                    if place_name:
                        # 광고 여부 확인 (여러 셀렉터 시도)
                        ad_selectors = [
                            "a.gU6bV._DHlh",
                            ".gU6bV._DHlh",
                            "a[class*='gU6bV']",
                            "span[class*='광고']",
                            "span:contains('광고')"
                        ]
                        
                        is_ad = False
                        for ad_selector in ad_selectors:
                            try:
                                ad_elements = li_elem.find_elements(By.CSS_SELECTOR, ad_selector)
                                if ad_elements:
                                    is_ad = True
                                    break
                            except:
                                continue
                        
                        # 광고 매장인 경우 "(광고)" 접두사 추가
                        if is_ad:
                            place_name = f"(광고) {place_name}"
                        
                        place_rankings.append({
                            'rank': i,
                            'name': place_name,
                            'is_ad': is_ad
                        })
                        
                        # 디버깅: 처음 5개 상호명 출력
                        if i <= 5:
                            print(f"  {i}위: {place_name}")
                        
            except Exception as e:
                # 상호명을 찾을 수 없는 경우는 건너뛰기
                continue
        
        print(f"총 {len(place_rankings)}개의 상호명을 추출했습니다.")
        return place_rankings
        
    except Exception as e:
        print(f"상호명과 순위 추출 중 오류 발생: {e}")
        return []

def get_total_pages(driver):
    """총 페이지 수 확인"""
    try:
        # 페이징 요소들 찾기 (페이지 번호가 있는 a 태그들)
        page_elements = driver.find_elements(By.CSS_SELECTOR, "div.zRM9F a.mBN2s")
        
        if not page_elements:
            print("페이징 요소를 찾을 수 없습니다.")
            return 1
        
        # 페이지 번호 추출하여 최대값 찾기
        page_numbers = []
        for page_elem in page_elements:
            try:
                page_num = int(page_elem.text.strip())
                page_numbers.append(page_num)
            except ValueError:
                continue
        
        if page_numbers:
            total_pages = max(page_numbers)
            print(f"총 {total_pages}페이지를 발견했습니다.")
            return total_pages
        else:
            print("페이지 번호를 추출할 수 없습니다.")
            return 1
            
    except Exception as e:
        print(f"총 페이지 수 확인 중 오류 발생: {e}")
        return 1

def go_to_page(driver, page_number):
    """지정된 페이지로 이동"""
    try:
        print(f"{page_number}페이지로 이동 중...")
        
        # 해당 페이지 번호의 링크 찾기
        page_selector = f"div.zRM9F a.mBN2s[href='#']"
        page_elements = driver.find_elements(By.CSS_SELECTOR, page_selector)
        
        target_page = None
        for page_elem in page_elements:
            if page_elem.text.strip() == str(page_number):
                target_page = page_elem
                break
        
        if target_page:
            # 페이지 클릭
            target_page.click()
            print(f"{page_number}페이지 클릭 완료")
            
            # 페이지 로딩 대기
            time.sleep(3)
            
            # 스크롤을 끝까지 내려서 모든 결과 로드
            if not scroll_to_bottom(driver):
                print(f"{page_number}페이지 스크롤 실패")
                return False
            
            return True
        else:
            print(f"{page_number}페이지 링크를 찾을 수 없습니다.")
            return False
            
    except Exception as e:
        print(f"{page_number}페이지 이동 중 오류 발생: {e}")
        return False

def calculate_similarity(str1, str2):
    """두 문자열의 유사도 계산 (간단한 방법)"""
    if not str1 or not str2:
        return 0.0
    
    # 공백 제거 및 소문자 변환
    str1_clean = str1.replace(" ", "").lower()
    str2_clean = str2.replace(" ", "").lower()
    
    if str1_clean == str2_clean:
        return 1.0
    
    # 포함 관계 확인
    if str1_clean in str2_clean or str2_clean in str1_clean:
        return 0.8
    
    # 공통 문자 수 계산
    common_chars = set(str1_clean) & set(str2_clean)
    total_chars = set(str1_clean) | set(str2_clean)
    
    if not total_chars:
        return 0.0
    
    return len(common_chars) / len(total_chars)

def find_our_store_ranking(driver, our_store_name, max_pages=5):
    """5페이지 내에서 우리 가게의 순위 찾기"""
    try:
        print(f"\n=== '{our_store_name}' 가게 순위 찾기 시작 ===")
        print(f"최대 {max_pages}페이지까지 검색합니다.")
        
        all_place_rankings = []
        
        # 총 페이지 수 확인 (최대 5페이지로 제한)
        total_pages = min(get_total_pages(driver), max_pages)
        print(f"검색할 페이지 수: {total_pages}페이지")
        
        # 1페이지부터 시작 (1페이지는 이미 로드되어 있음)
        for current_page in range(1, total_pages + 1):
            print(f"\n=== {current_page}페이지 처리 중 ===")
            
            if current_page == 1:
                # 1페이지는 이미 로드되어 있으므로 바로 추출
                place_rankings = extract_place_names_with_ranking(driver)
                if place_rankings:
                    # 페이지 번호 정보 추가
                    for ranking in place_rankings:
                        ranking['page'] = current_page
                    all_place_rankings.extend(place_rankings)
                    print(f"{current_page}페이지에서 {len(place_rankings)}개의 상호명 추출 완료")
                else:
                    print(f"{current_page}페이지에서 상호명을 찾을 수 없습니다.")
            else:
                # 다른 페이지로 이동
                if go_to_page(driver, current_page):
                    place_rankings = extract_place_names_with_ranking(driver)
                    if place_rankings:
                        # 페이지 번호 정보 추가
                        for ranking in place_rankings:
                            ranking['page'] = current_page
                        all_place_rankings.extend(place_rankings)
                        print(f"{current_page}페이지에서 {len(place_rankings)}개의 상호명 추출 완료")
                    else:
                        print(f"{current_page}페이지에서 상호명을 찾을 수 없습니다.")
                else:
                    print(f"{current_page}페이지 처리 실패")
                    continue
        
        # 우리 가게 찾기 (더 유연한 매칭)
        print(f"\n=== '{our_store_name}' 가게 검색 중 ===")
        print(f"총 {len(all_place_rankings)}개의 검색 결과에서 찾고 있습니다...")
        
        # 디버깅: 모든 상호명 출력 (처음 20개)
        print("\n=== 추출된 상호명 목록 (처음 20개) ===")
        for i, ranking in enumerate(all_place_rankings[:20]):
            print(f"  {ranking['rank']}위: {ranking['name']}")
        
        found_stores = []
        potential_matches = []
        
        for ranking in all_place_rankings:
            store_name = ranking['name']
            # 광고 표시 제거 후 비교
            clean_store_name = store_name.replace("(광고) ", "").strip()
            clean_our_name = our_store_name.strip()
            
            # 1. 정확한 매칭
            if clean_store_name == clean_our_name:
                found_stores.append(ranking)
                print(f"🎯 정확한 매칭 발견: '{clean_store_name}' == '{clean_our_name}'")
                continue
            
            # 2. 부분 매칭 (포함 관계)
            if clean_our_name in clean_store_name or clean_store_name in clean_our_name:
                found_stores.append(ranking)
                print(f"🔍 부분 매칭 발견: '{clean_store_name}' ⊃ '{clean_our_name}' 또는 '{clean_our_name}' ⊃ '{clean_store_name}'")
                continue
            
            # 3. 공백 제거 후 비교
            clean_store_name_no_space = clean_store_name.replace(" ", "")
            clean_our_name_no_space = clean_our_name.replace(" ", "")
            if clean_store_name_no_space == clean_our_name_no_space:
                found_stores.append(ranking)
                print(f"📝 공백 제거 후 매칭 발견: '{clean_store_name_no_space}' == '{clean_our_name_no_space}'")
                continue
            
            # 4. 유사도 계산 (0.7 이상인 경우)
            similarity = calculate_similarity(clean_store_name, clean_our_name)
            if similarity >= 0.7:
                potential_matches.append({
                    'ranking': ranking,
                    'similarity': similarity,
                    'store_name': clean_store_name
                })
        
        # 유사도가 높은 매치들 출력
        if potential_matches:
            print(f"\n⚠️  유사한 가게명 발견 (유사도 0.7 이상):")
            potential_matches.sort(key=lambda x: x['similarity'], reverse=True)
            for match in potential_matches[:5]:  # 상위 5개만 출력
                print(f"  📌 '{match['store_name']}' (유사도: {match['similarity']:.2f})")
                print(f"      순위: {match['ranking']['rank']}위, 페이지: {match['ranking']['page']}페이지")
        
        if found_stores:
            print(f"\n🎉 '{our_store_name}' 가게를 찾았습니다!")
            for store in found_stores:
                page_info = f"{store['page']}페이지" if store['page'] > 1 else "1페이지"
                ad_info = " (광고)" if store['is_ad'] else ""
                print(f"  📍 순위: {store['rank']}위 ({page_info}){ad_info}")
            
            return found_stores
        else:
            print(f"\n❌ '{our_store_name}' 가게를 {max_pages}페이지 내에서 찾을 수 없습니다.")
            print("다음 사항을 확인해보세요:")
            print("1. 가게명의 정확한 철자 확인")
            print("2. 공백이나 특수문자 포함 여부 확인")
            print("3. 다른 키워드로 검색 시도")
            print("4. 가게명의 약칭이나 풀네임 확인")
            print("5. 위에 표시된 유사한 가게명들 확인")
            return []
        
    except Exception as e:
        print(f"우리 가게 순위 찾기 중 오류 발생: {e}")
        return []

def save_search_results_to_excel(all_place_rankings, search_keyword, filename=None):
    """검색 결과를 엑셀 파일로 저장"""
    try:
        if filename is None:
            # 파일명 자동 생성
            today = datetime.now().strftime("%Y%m%d")
            filename = f"네이버플레이스검색결과_{search_keyword}_{today}.xlsx"
        
        # 데이터프레임 생성
        df = pd.DataFrame(all_place_rankings)
        
        # 컬럼 순서 조정
        df = df[['rank', 'name', 'page', 'is_ad']]
        df.columns = ['순위', '상호명', '페이지', '광고여부']
        
        # 엑셀 파일로 저장
        df.to_excel(filename, index=False, engine='openpyxl')
        
        print(f"\n검색 결과가 '{filename}' 엑셀 파일로 저장되었습니다.")
        print(f"- A열: 순위")
        print(f"- B열: 상호명")
        print(f"- C열: 페이지")
        print(f"- D열: 광고여부")
        
    except Exception as e:
        print(f"엑셀 파일 저장 중 오류 발생: {e}")

def debug_search_results(driver, search_keyword):
    """검색 결과 구조 디버깅"""
    try:
        print(f"\n=== '{search_keyword}' 검색 결과 디버깅 시작 ===")
        
        # 1. 기본 검색 결과 컨테이너 확인
        try:
            scroll_container = driver.find_element(By.CSS_SELECTOR, "#_pcmap_list_scroll_container")
            print(f"스크롤 컨테이너 발견: {scroll_container.tag_name}")
        except:
            print("스크롤 컨테이너를 찾을 수 없습니다.")
            return
        
        # 2. ul 요소 확인
        ul_elements = scroll_container.find_elements(By.CSS_SELECTOR, "ul")
        print(f"ul 요소 수: {len(ul_elements)}")
        
        # 3. li 요소들 확인 (다양한 방법으로)
        li_selectors = [
            "#_pcmap_list_scroll_container > ul > li",
            "#_pcmap_list_scroll_container ul li",
            "#_pcmap_list_scroll_container li",
            "li.UEzoS",
            "li.rTjJo"
        ]
        
        for selector in li_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                print(f"셀렉터 '{selector}': {len(elements)}개 요소 발견")
            except Exception as e:
                print(f"셀렉터 '{selector}' 오류: {e}")
        
        # 4. 상호명 관련 셀렉터들 시도
        name_selectors = [
            "span.YwYLL",
            "span.TYaxT",
            ".TYaxT",
            "a.place_bluelink span",
            ".place_bluelink span",
            ".bSoi3 span",
            ".CHC5F span",
            "span[class*='TYax']",
            "span[class*='place']"
        ]
        
        print("\n=== 상호명 요소 찾기 시도 ===")
        for selector in name_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    print(f"셀렉터 '{selector}': {len(elements)}개 요소 발견")
                    # 처음 3개 요소의 텍스트 출력
                    for i, elem in enumerate(elements[:3]):
                        try:
                            text = elem.text.strip()
                            if text:
                                print(f"  {i+1}. '{text}'")
                        except:
                            pass
            except Exception as e:
                print(f"셀렉터 '{selector}' 오류: {e}")
        
        # 5. 첫 번째 검색 결과의 HTML 구조 확인
        first_li = driver.find_elements(By.CSS_SELECTOR, "#_pcmap_list_scroll_container > ul > li")
        if first_li:
            try:
                html = first_li[0].get_attribute('outerHTML')
                print(f"\n첫 번째 검색 결과 HTML (처음 800자):")
                print(html[:800] + "..." if len(html) > 800 else html)
            except:
                print("HTML 구조 확인 실패")
        
        print("=== 디버깅 완료 ===\n")
        
    except Exception as e:
        print(f"디버깅 중 오류 발생: {e}")

def get_user_inputs():
    """사용자로부터 검색 키워드와 우리 가게 상호명 입력 받기"""
    print("=== 네이버 플레이스 우리 가게 순위 조회 ===")
    
    while True:
        keyword = input("\n검색할 키워드를 입력하세요 (예: 강남맛집, 홍대카페 등): ").strip()
        if keyword:
            break
        else:
            print("키워드를 입력해주세요.")
    
    while True:
        our_store = input("우리 가게 상호명을 입력하세요: ").strip()
        if our_store:
            break
        else:
            print("가게 상호명을 입력해주세요.")
    
    return keyword, our_store

def main():
    """메인 실행 함수"""
    driver = None
    
    try:
        # 사용자 입력 받기
        search_keyword, our_store_name = get_user_inputs()
        print(f"\n'{search_keyword}' 키워드로 검색하여 '{our_store_name}' 가게의 순위를 찾습니다.")
        
        # 드라이버 설정
        driver = setup_driver()
        
        # 검색 수행
        if not search_naver_place(driver, search_keyword):
            print("검색 실패")
            return
        
        # iframe으로 전환
        if not switch_to_search_iframe(driver):
            print("iframe 전환 실패")
            return
        
        # 1페이지 스크롤을 끝까지 내려서 모든 결과 로드
        if not scroll_to_bottom(driver):
            print("1페이지 스크롤 실패")
            return
        
        # 먼저 1페이지에서 디버깅 실행
        debug_search_results(driver, search_keyword)
        
        # 5페이지 내에서 우리 가게 순위 찾기
        found_stores = find_our_store_ranking(driver, our_store_name, max_pages=5)
        
        if found_stores:
            print(f"\n✅ '{our_store_name}' 가게를 성공적으로 찾았습니다!")
            print("검색 결과를 엑셀 파일로 저장합니다...")
            
            # 모든 검색 결과를 수집하여 엑셀로 저장
            all_place_rankings = []
            for page in range(1, 6):  # 5페이지까지
                if page == 1:
                    # 1페이지는 이미 로드되어 있음
                    pass
                else:
                    # 다른 페이지로 이동하여 결과 수집
                    go_to_page(driver, page)
                
                place_rankings = extract_place_names_with_ranking(driver)
                for ranking in place_rankings:
                    ranking['page'] = page
                all_place_rankings.extend(place_rankings)
            
            # 엑셀 파일로 저장
            save_search_results_to_excel(all_place_rankings, search_keyword)
            
        else:
            print(f"\n❌ '{our_store_name}' 가게를 5페이지 내에서 찾을 수 없습니다.")
            print("다른 키워드로 검색하거나, 가게명을 다시 확인해보세요.")
        
    except Exception as e:
        print(f"실행 중 오류 발생: {e}")
        
    finally:
        if driver:
            print("\n브라우저를 종료합니다...")
            driver.quit()

if __name__ == "__main__":
    main()
