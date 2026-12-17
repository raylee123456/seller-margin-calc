# 셀러·프리랜서 마진 계산기

크몽·스마트스토어·쿠팡 판매 수수료와 부가세를 반영해 **실제 정산금·순수익·마진율**을 계산하는 정적 웹사이트입니다.
목표 순수익에서 판매가를 역산하는 모드도 제공합니다.

- 라이브: https://raylee123456.github.io/seller-margin-calc/
- 호스팅: GitHub Pages (main 브랜치 / 루트, 빌드 없음)

## 구조

```
index.html            계산기 (직접 관리)
assets/style.css      공통 스타일
assets/favicon.svg    파비콘
guides/index.html     가이드 목록
guides/*.html         실전 가이드 10편 (build.py 생성)
about.html            사이트 소개 및 계산 기준
privacy.html          개인정보처리방침
contact.html          문의 안내
404.html              오류 페이지
robots.txt            검색 로봇 정책 (/tools/ 제외)
sitemap.xml           사이트맵
tools/build.py        가이드·정책 페이지 빌드 스크립트
tools/content/*.html  각 페이지의 본문 조각 (여기를 고치고 build.py 실행)
```

## 페이지 수정 방법

본문은 `tools/content/*.html` 조각에 있고, 머리말(메타·OG·JSON-LD)·내비게이션·푸터는
`tools/build.py` 가 붙입니다. 제목·설명·읽기 시간·관련 글은 `tools/build.py` 상단의
`GUIDES`, `POLICY` 목록에서 관리합니다.

```sh
python3 tools/build.py     # 사이트 루트의 HTML과 sitemap.xml 재생성
```

`index.html`(계산기)은 스크립트가 건드리지 않습니다. 직접 수정하세요.

## 수수료 요율 기준

| 플랫폼 | 기준 |
| --- | --- |
| 크몽 | 서비스 이용료 70만 원 이하 16.4% / 70만~200만 9.4% / 200만 초과 4.4%(구간 누진) + 결제망 3.3%, 두 수수료 합계의 부가세 10% |
| 스마트스토어 | 주문관리 수수료 1.947~3.630%(VAT 포함) + 판매 수수료 2.73%·0.91%(VAT 별도). 2025-06-02 개편 이후 |
| 쿠팡 | 카테고리별 4~10.9%(VAT 별도) — 계산기는 대표 카테고리 요율 제공 |

요율이 바뀌면 `index.html` 의 `calcFee()` 상수와 `about.html` 의 기준 표, 관련 가이드를
함께 고쳐 주세요.

## Google AdSense 승인 후 할 일

1. `index.html`·`tools/build.py` 의 `ADSENSE_HEAD` 에 있는 주석을 풀고
   `ca-pub-XXXXXXXXXXXXXXXX` 를 발급받은 퍼블리셔 ID로 바꿉니다.
2. `tools/build.py` 의 `AD_SLOT` 주석을 풀어 본문 중간 광고 자리를 활성화합니다.
3. `python3 tools/build.py` 실행 후 커밋·푸시합니다.
4. 루트에 `ads.txt` 를 추가합니다: `google.com, pub-발급ID, DIRECT, f08c47fec0942fa0`

광고는 콘텐츠와 구분된 자리에만 배치하고, 계산 결과나 가이드 내용을 광고주에게
유리하게 바꾸지 않습니다.
