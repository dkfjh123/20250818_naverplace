# 네이버 키워드 검색 도구

네이버 검색광고 API를 사용하여 키워드 검색량을 조회하는 Python 도구입니다.

## 기능

- 연관 키워드 검색
- PC 및 모바일 검색량 조회
- 검색 결과를 JSON 파일로 저장
- 최대 5개 키워드 동시 검색 지원

## 설치 및 설정

### 1. 의존성 패키지 설치
```bash
pip install -r requirements.txt
```

### 2. API 인증 정보 설정

#### 방법 1: .env 파일 생성 (권장)
프로젝트 루트에 `.env` 파일을 생성하고 다음 내용을 입력하세요:

```bash
# 네이버 검색광고 API (키워드 도구)
Naver_Access_License=your_api_license_here
Naver_Secret_Key=your_secret_key_here
Naver_CUSTOMER_ID=your_customer_id_here
```

#### 방법 2: 시스템 환경 변수 설정
시스템 환경 변수로 설정할 수도 있습니다:

```bash
# Windows
set Naver_Access_License=your_api_license_here
set Naver_Secret_Key=your_secret_key_here
set Naver_CUSTOMER_ID=your_customer_id_here

# macOS/Linux
export Naver_Access_License=your_api_license_here
export Naver_Secret_Key=your_secret_key_here
export Naver_CUSTOMER_ID=your_customer_id_here
```

### 3. 네이버 검색광고 API 인증 정보 준비
- [네이버 검색광고 센터](https://searchad.naver.com/)에서 API 라이선스 발급
- Tools > API Manager에서 다음 정보 확인:
  - API License (API-KEY)
  - Secret key (API_SECRET)
  - Customer ID

## 사용법

### 1. 프로그램 실행
```bash
python 키워드검색.py
```

### 2. 키워드 검색
- 쉼표로 구분하여 최대 5개 키워드 입력
- 예: `꽃배달,flower,화환,bouquet`

## 응답 데이터

검색 결과는 다음 정보를 포함합니다:

| 필드명 | 설명 | 데이터 타입 |
|--------|------|-------------|
| `relKeyword` | 연관 키워드 | string |
| `monthlyPcQcCnt` | 최근 30일 PC 검색량 | string |
| `monthlyMobileQcCnt` | 최근 30일 모바일 검색량 | string |

## 출력 파일

검색 결과는 `키워드검색량_YYYYMMDD_HHMMSS.json` 형식의 파일로 자동 저장됩니다.

## 주의사항

- API 호출 제한이 있을 수 있습니다
- 검색량이 10 미만인 경우 "<10"으로 표시됩니다
- 네트워크 연결이 안정적인 환경에서 사용하세요
- `.env` 파일은 `.gitignore`에 추가하여 API 키가 노출되지 않도록 주의하세요

## 문제 해결

### API 요청 실패
- API 키, 시크릿, 고객 ID가 올바른지 확인
- `.env` 파일이 올바른 위치에 있는지 확인
- 네트워크 연결 상태 확인
- API 호출 제한 확인

### 환경 변수 로드 실패
- `.env` 파일이 프로젝트 루트에 있는지 확인
- 파일 형식이 올바른지 확인 (공백 없이 `KEY=value` 형식)
- `python-dotenv` 패키지가 설치되어 있는지 확인

### 인코딩 문제
- 파일은 UTF-8 인코딩으로 저장됩니다
- 한글 키워드 입력 시 문제가 없다면 정상 작동 중입니다

## API 문서

자세한 API 명세는 [네이버 검색광고 API 문서](https://naver.github.io/searchad-apidoc/)를 참조하세요.
