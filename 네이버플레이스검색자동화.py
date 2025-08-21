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
        search_input.send_keys(search_query)
        print(f"검색어 '{search_query}' 입력 완료")
        
        # 엔터키로 검색 실행
        search_input.send_keys(Keys.RETURN)
        print("검색 실행 완료")
        
        # 검색 결과 로딩 대기
        time.sleep(5)
        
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

def debug_search_results(driver, search_keyword):
    """검색 결과 구조 디버깅"""
    try:
        print(f"\n=== '{search_keyword}' 검색 결과 디버깅 시작 ===")
        
        # 1. 기본 검색 결과 컨테이너 확인
        scroll_container = driver.find_element(By.CSS_SELECTOR, "#_pcmap_list_scroll_container")
        print(f"스크롤 컨테이너 발견: {scroll_container.tag_name}")
        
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

def extract_place_names(driver):
    """검색 결과에서 상호명 추출 (광고와 일반 매장 구분)"""
    try:
        print("\n=== 상호명 추출 시작 ===")
        
        # 올바른 셀렉터로 검색 결과 li 요소들 찾기
        # #_pcmap_list_scroll_container > ul > li 구조
        search_results = driver.find_elements(By.CSS_SELECTOR, "#_pcmap_list_scroll_container > ul > li")
        
        if not search_results:
            print("검색 결과 li 요소를 찾을 수 없습니다.")
            return []
        
        print(f"총 {len(search_results)}개의 검색 결과 li 요소 발견")
        
        place_names = []
        
        for i, li_elem in enumerate(search_results, 1):
            try:
                # 각 li 요소 내에서 상호명 찾기
                # span.YwYLL 클래스를 가진 요소 찾기 (올바른 셀렉터)
                name_elem = li_elem.find_element(By.CSS_SELECTOR, "span.YwYLL")
                
                if name_elem:
                    place_name = name_elem.text.strip()
                    if place_name:
                        # 광고 여부 확인 - gU6bV _DHlh 클래스를 가진 요소가 있는지 체크
                        ad_elements = li_elem.find_elements(By.CSS_SELECTOR, "a.gU6bV._DHlh")
                        
                        # 광고 매장인 경우 "(광고)" 접두사 추가
                        if ad_elements:
                            place_name = f"(광고) {place_name}"
                            print(f"{i}. {place_name}")
                        else:
                            print(f"{i}. {place_name}")
                        
                        place_names.append(place_name)
                        
            except Exception as e:
                # 상호명을 찾을 수 없는 경우는 건너뛰기
                continue
        
        print(f"총 {len(place_names)}개의 상호명을 추출했습니다.")
        return place_names
        
    except Exception as e:
        print(f"상호명 추출 중 오류 발생: {e}")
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

def extract_place_names_from_all_pages(driver):
    """모든 페이지에서 상호명 추출"""
    try:
        all_place_names = []
        
        # 총 페이지 수 확인
        total_pages = get_total_pages(driver)
        
        # 1페이지부터 시작 (1페이지는 이미 로드되어 있음)
        for current_page in range(1, total_pages + 1):
            print(f"\n=== {current_page}페이지 처리 중 ===")
            
            if current_page == 1:
                # 1페이지는 이미 로드되어 있으므로 바로 추출
                place_names = extract_place_names(driver)
                if place_names:
                    all_place_names.extend(place_names)
                    print(f"{current_page}페이지에서 {len(place_names)}개의 상호명 추출 완료")
                else:
                    print(f"{current_page}페이지에서 상호명을 찾을 수 없습니다.")
            else:
                # 다른 페이지로 이동
                if go_to_page(driver, current_page):
                    place_names = extract_place_names(driver)
                    if place_names:
                        all_place_names.extend(place_names)
                        print(f"{current_page}페이지에서 {len(place_names)}개의 상호명 추출 완료")
                    else:
                        print(f"{current_page}페이지에서 상호명을 찾을 수 없습니다.")
                else:
                    print(f"{current_page}페이지 처리 실패")
                    continue
        
        # 중복 제거
        unique_place_names = list(set(all_place_names))
        print(f"\n총 {len(all_place_names)}개의 상호명을 추출했으며, 중복 제거 후 {len(unique_place_names)}개입니다.")
        
        return unique_place_names
        
    except Exception as e:
        print(f"모든 페이지에서 상호명 추출 중 오류 발생: {e}")
        return []

def save_results_to_excel(place_names, search_keyword, filename=None):
    """결과를 엑셀 파일로 저장"""
    try:
        if filename is None:
            # 파일명 자동 생성: 네이버플레이스순위_키워드명_yyyymmdd.xlsx
            today = datetime.now().strftime("%Y%m%d")
            filename = f"네이버플레이스순위_{search_keyword}_{today}.xlsx"
        
        # 데이터프레임 생성
        df = pd.DataFrame({
            '순번': range(1, len(place_names) + 1),
            '상호명': place_names
        })
        
        # 엑셀 파일로 저장
        df.to_excel(filename, index=False, engine='openpyxl')
        
        print(f"\n결과가 '{filename}' 엑셀 파일로 저장되었습니다.")
        print(f"- A열: 순번 (총 {len(place_names)}개)")
        print(f"- B열: 상호명")
        
    except Exception as e:
        print(f"엑셀 파일 저장 중 오류 발생: {e}")

def get_user_keyword():
    """사용자로부터 검색 키워드 입력 받기"""
    while True:
        keyword = input("\n검색할 키워드를 입력하세요 (예: 강남맛집, 홍대카페 등): ").strip()
        if keyword:
            return keyword
        else:
            print("키워드를 입력해주세요.")

def main():
    """메인 실행 함수"""
    driver = None
    
    try:
        print("=== 네이버 플레이스 검색 자동화 시작 ===")
        
        # 사용자로부터 검색 키워드 입력 받기
        search_keyword = get_user_keyword()
        print(f"\n'{search_keyword}' 키워드로 검색을 시작합니다.")
        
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
        
        # 모든 페이지에서 상호명 추출
        print("\n=== 모든 페이지에서 상호명 추출 시작 ===")
        
        # 먼저 1페이지에서 디버깅 실행
        debug_search_results(driver, search_keyword)
        
        place_names = extract_place_names_from_all_pages(driver)
        
        if place_names:
            print(f"\n총 {len(place_names)}개의 고유한 상호명을 추출했습니다.")
            
            # 결과를 엑셀 파일로 저장
            save_results_to_excel(place_names, search_keyword)
            
        else:
            print("상호명을 찾을 수 없습니다.")
        
    except Exception as e:
        print(f"실행 중 오류 발생: {e}")
        
    finally:
        if driver:
            print("\n브라우저를 종료합니다...")
            driver.quit()

if __name__ == "__main__":
    main()
