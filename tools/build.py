#!/usr/bin/env python3
"""셀러·프리랜서 마진 계산기 — 가이드/정책 페이지 빌드 스크립트

tools/content/*.html 의 본문 조각을 공통 템플릿(머리말·내비게이션·푸터)에 넣어
사이트 루트에 정적 HTML 을 생성한다. index.html(계산기)은 직접 관리한다.

사용법:  python3 tools/build.py
"""
import json
import pathlib
import re
import html as htmllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "tools" / "content"
SITE = "https://raylee123456.github.io/seller-margin-calc"
BRAND = "셀러·프리랜서 마진 계산기"
TODAY = "2026-12-17"
YEAR = "2026"

ADSENSE_HEAD = """
<!-- ────────────────────────────────────────────────────────────────
     Google AdSense 승인 후 사용할 코드 자리입니다.
     승인되면 아래 주석을 풀고 ca-pub-XXXXXXXXXXXXXXXX 를 발급받은
     퍼블리셔 ID로 바꿔 주세요. (승인 전에는 어떤 광고 코드도 넣지 않습니다)

<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXXXXXXXXXX"
        crossorigin="anonymous"></script>
     ──────────────────────────────────────────────────────────────── -->
"""

AD_SLOT = """
<!-- 광고 자리 — AdSense 승인 후 아래 주석을 해제하세요.
<div class="ad-slot" aria-label="광고">
  <ins class="adsbygoogle" style="display:block"
       data-ad-client="ca-pub-XXXXXXXXXXXXXXXX" data-ad-slot="0000000000"
       data-ad-format="auto" data-full-width-responsive="true"></ins>
  <script>(adsbygoogle = window.adsbygoogle || []).push({});</script>
</div>
-->
"""

# ── 페이지 정의 ───────────────────────────────────────────────────
# slug: 사이트 루트 기준 경로(확장자 제외), tag: 목록에 표시할 분류
GUIDES = [
    dict(
        slug="guides/kmong-fee",
        tag="크몽",
        title="크몽 수수료 계산 완벽 정리 — 구간별 요율과 실수령액 높이는 6가지 방법",
        h1="크몽 수수료 계산 완벽 정리: 구간별 요율과 실수령액 높이는 6가지 방법",
        desc="크몽 판매 수수료는 서비스 이용료(구간별 16.4%·9.4%·4.4%) + 결제망 3.3% + 수수료 부가세 10%로 구성됩니다. 50만 원·350만 원·500만 원 실제 계산 예시와 주문을 쪼갤 때 오히려 손해가 커지는 이유, 실수령액을 높이는 방법을 정리했습니다.",
        related=["reverse-margin", "payout-cycle", "digital-product-margin"],
    ),
    dict(
        slug="guides/smartstore-fee",
        tag="스마트스토어",
        title="스마트스토어 수수료 구조 — 주문관리 + 판매 수수료, 검색 유입 2%는 폐지",
        h1="스마트스토어 수수료 구조: 주문관리 수수료와 판매 수수료를 나눠 계산하기",
        desc="2025년 6월 2일 개편으로 네이버쇼핑 유입 수수료 2%가 폐지되고 판매 수수료가 신설되었습니다. 매출 등급별 주문관리 수수료(1.947~3.630%, VAT 포함)와 유입 경로별 판매 수수료(2.73%·0.91%, VAT 별도)를 3만 원 상품 예시로 계산합니다.",
        related=["kmong-fee", "vat-included", "payout-cycle"],
    ),
    dict(
        slug="guides/coupang-fee",
        tag="쿠팡",
        title="쿠팡 마켓플레이스 카테고리 수수료와 마진율 계산법",
        h1="쿠팡 마켓플레이스 카테고리 수수료와 마진율 계산법",
        desc="쿠팡 판매 수수료는 카테고리에 따라 4~10.9%로 달라집니다. 카테고리별 요율 표, 최종 결제금액 기준 부과 원칙, 배송비 수수료와 월 서비스 이용료, 주정산 70%·월정산 구조까지 실제 마진 계산 순서로 정리했습니다.",
        related=["reverse-margin", "payout-cycle", "shipping-breakeven"],
    ),
    dict(
        slug="guides/reverse-margin",
        tag="가격 설계",
        title="역마진 피하는 판매가 역산 공식 — 목표 순수익에서 가격 거꾸로 계산하기",
        h1="역마진 피하는 판매가 역산 공식: 목표 순수익에서 가격 거꾸로 계산하기",
        desc="판매가에서 비용을 빼는 계산으로는 손해 상품을 걸러낼 수 없습니다. 수수료율이 일정한 플랫폼과 크몽처럼 구간이 나뉜 플랫폼의 역산 공식, 원가에 넣어야 할 다섯 가지 비용, 역마진이 나는 전형적인 다섯 가지 경우를 숫자로 설명합니다.",
        related=["kmong-fee", "coupang-fee", "shipping-breakeven"],
    ),
    dict(
        slug="guides/payout-cycle",
        tag="정산·현금흐름",
        title="프리랜서·1인 셀러 정산 주기 비교 — 크몽·스마트스토어·쿠팡·외주",
        h1="프리랜서·1인 셀러 정산 주기 비교: 크몽·스마트스토어·쿠팡·외주",
        desc="같은 매출도 정산 주기에 따라 필요한 운영자금이 두 배 이상 차이납니다. 크몽(구매확정 후 2일+출금), 스마트스토어(구매확정+1영업일), 쿠팡(주정산 70%·월정산 15영업일), 외주(30일)를 비교하고 묶이는 돈을 계산하는 공식을 정리했습니다.",
        related=["smartstore-fee", "business-tax-checklist", "coupang-fee"],
    ),
    dict(
        slug="guides/vat-included",
        tag="부가세·세금",
        title="부가세 포함·별도 계산 헷갈리지 않는 법 — 공급가액과 공급대가",
        h1="부가세 포함·별도 계산 헷갈리지 않는 법: 공급가액과 공급대가 구분",
        desc="33,000원에서 10%를 빼면 29,700원이지만 실제 공급가액은 30,000원입니다. 포함↔별도 변환 공식, 일반과세자와 간이과세자의 부가세 차이, 플랫폼별 VAT 표기 방식, 마진 계산 세 가지 원칙과 흔한 실수 6가지를 정리합니다.",
        related=["smartstore-fee", "business-tax-checklist", "reverse-margin"],
    ),
    dict(
        slug="guides/first-review",
        tag="판매 전략",
        title="초기 셀러 첫 리뷰·가격 전략 — 리뷰 1건의 값을 계산하기",
        h1="초기 셀러 첫 리뷰·가격 전략: 리뷰 1건의 값을 계산하기",
        desc="리뷰 0개 상품이 팔리지 않는 구조와, 할인으로 리뷰를 확보할 때의 건당 비용(3,508원)을 광고 CAC와 비교합니다. 합법적인 리뷰 확보 방법, 하면 안 되는 것, 3단 가격 설계와 초기 3개월 가격 로드맵, 별점 관리 원칙을 담았습니다.",
        related=["digital-product-margin", "shipping-breakeven", "smartstore-fee"],
    ),
    dict(
        slug="guides/digital-product-margin",
        tag="디지털 상품",
        title="디지털 상품(전자책·템플릿·스크립트) 원가 0원의 마진 구조",
        h1="디지털 상품(전자책·템플릿·스크립트) 원가 0원의 마진 구조",
        desc="원가 0원이지만 마진은 90%가 아닙니다. 제작 시간을 시급으로 환산해 손익분기 판매량(77~84건)을 계산하고, 채널별 수수료 비교, 번들·구독 설계, 무한 복제 리스크 관리, 전자책 부가세 과세까지 정리했습니다.",
        related=["kmong-fee", "vat-included", "first-review"],
    ),
    dict(
        slug="guides/shipping-breakeven",
        tag="배송·반품",
        title="배송비·포장비·반품비까지 넣은 손익분기 판매가 계산",
        h1="배송비·포장비·반품비까지 넣은 손익분기 판매가 계산",
        desc="포장 400원, 택배 2,800원, 반품률 10%가 15,000원 상품의 마진율을 26.8%에서 22.0%로 떨어뜨립니다. 손익분기 판매가 공식(10,440원), 반품 기대 손실 계산, 무료배송과 유료배송의 수수료 차이, 묶음 판매 효과를 정리했습니다.",
        related=["reverse-margin", "coupang-fee", "first-review"],
    ),
    dict(
        slug="guides/business-tax-checklist",
        tag="세금·행정",
        title="사업자등록 전후 세금·정산 체크리스트 — 간이과세와 일반과세 선택",
        h1="사업자등록 전후 세금·정산 체크리스트: 간이과세와 일반과세 선택",
        desc="사업자등록 시점과 업종코드, 간이과세(1억 400만 원 기준)와 일반과세 선택 기준, 3.3% 원천징수의 의미, 부가세 신고 일정(1·7월)과 세금 통장 분리, 종합소득세 필요경비, 단계별 체크리스트를 정리했습니다.",
        related=["vat-included", "payout-cycle", "digital-product-margin"],
    ),
]

POLICY = [
    dict(
        slug="about",
        tag="사이트 안내",
        title="사이트 소개 및 계산 기준 — 셀러·프리랜서 마진 계산기",
        h1="사이트 소개 및 계산 기준",
        desc="셀러·프리랜서 마진 계산기가 만들어진 이유와 계산에 사용하는 크몽·스마트스토어·쿠팡·배달앱·리셀 수수료 기준(2026년 12월), 계산 결과의 한계, 자동 반영되지 않는 항목을 안내합니다.",
        related=[],
    ),
    dict(
        slug="privacy",
        tag="정책",
        title="개인정보처리방침 — 셀러·프리랜서 마진 계산기",
        h1="개인정보처리방침",
        desc="이 사이트가 수집하지 않는 정보와 브라우저에만 저장되는 계산 입력값, 쿠키 사용, 향후 Google AdSense 등 제3자 광고 도입 시의 맞춤 광고 쿠키와 거부 방법을 안내합니다.",
        related=[],
    ),
    dict(
        slug="contact",
        tag="정책",
        title="문의 안내 — 셀러·프리랜서 마진 계산기",
        h1="문의 안내",
        desc="계산 결과 오류, 요율 변경 제보, 가이드 정정, 기능 제안을 GitHub 저장소 이슈로 접수하는 방법과, 문의 시 적어 주시면 좋은 내용을 안내합니다.",
        related=[],
    ),
]

ALL = GUIDES + POLICY
BY_SLUG = {p["slug"]: p for p in ALL}


def depth_of(slug):
    return slug.count("/")


def rel(slug, target):
    """slug 페이지에서 target 페이지로 가는 상대경로"""
    up = "../" * depth_of(slug)
    return up + target + ".html"


def asset(slug, path):
    """slug 페이지에서 정적 자산(assets/...)으로 가는 상대경로"""
    return "../" * depth_of(slug) + path


NAV_ITEMS = [
    ("index", "계산기"),
    ("guides/index", "가이드"),
    ("about", "소개"),
    ("contact", "문의"),
]


def head(p):
    slug = p["slug"]
    url = f"{SITE}/{slug}.html"
    title = p["title"]
    desc = p["desc"]
    og_type = "article" if slug.startswith("guides/") else "website"
    ld = {
        "@context": "https://schema.org",
        "@type": "Article" if slug.startswith("guides/") else "WebPage",
        "headline": p["h1"] if slug.startswith("guides/") else title,
        "name": title,
        "description": desc,
        "inLanguage": "ko-KR",
        "url": url,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
    }
    if slug.startswith("guides/"):
        ld["datePublished"] = TODAY
        ld["dateModified"] = TODAY
        ld["author"] = {"@type": "Organization", "name": BRAND}
        ld["publisher"] = {"@type": "Organization", "name": BRAND}
        ld["articleSection"] = p["tag"]
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": f"{SITE}/"},
            {
                "@type": "ListItem",
                "position": 2,
                "name": "가이드",
                "item": f"{SITE}/guides/index.html",
            } if slug.startswith("guides/") else
            {"@type": "ListItem", "position": 2, "name": "사이트 안내", "item": url},
            {"@type": "ListItem", "position": 3, "name": p["h1"], "item": url},
        ],
    }
    if not slug.startswith("guides/"):
        crumbs["itemListElement"] = crumbs["itemListElement"][:2]
        crumbs["itemListElement"][1]["name"] = p["h1"]
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":"))
    crumb_json = json.dumps(crumbs, ensure_ascii=False, separators=(",", ":"))
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<meta name="google-site-verification" content="Yz9OevMVhfMUEIeHsrsXJW1pYboZ5mTgOCLXvAlo7Q8" />
<title>{htmllib.escape(title)}</title>
<meta name="description" content="{htmllib.escape(desc)}" />
<meta name="robots" content="index,follow,max-image-preview:large" />
<meta name="author" content="{BRAND}" />
<link rel="canonical" href="{url}" />
<meta property="og:type" content="{og_type}" />
<meta property="og:site_name" content="{BRAND}" />
<meta property="og:title" content="{htmllib.escape(p['h1'])}" />
<meta property="og:description" content="{htmllib.escape(desc)}" />
<meta property="og:url" content="{url}" />
<meta property="og:locale" content="ko_KR" />
<meta name="twitter:card" content="summary" />
<meta name="twitter:title" content="{htmllib.escape(p['h1'])}" />
<meta name="twitter:description" content="{htmllib.escape(desc)}" />
<meta name="theme-color" content="#0f766e" />
<link rel="icon" href="{asset(slug, 'assets/favicon.svg')}" type="image/svg+xml" />
<link rel="stylesheet" href="{asset(slug, 'assets/style.css')}?v=20261217" />
<script type="application/ld+json">{ld_json}</script>
<script type="application/ld+json">{crumb_json}</script>
{ADSENSE_HEAD}</head>
<body>
"""


def nav(slug):
    cur = "guides/index" if slug.startswith("guides/") else slug
    links = []
    for target, label in NAV_ITEMS:
        active = ' aria-current="page"' if target == cur else ""
        links.append(
            f'<a class="nav-link" href="{rel(slug, target)}"{active}>{label}</a>'
        )
    brand_href = rel(slug, "index")
    return (
        '<header class="site-nav"><div class="wrap">'
        f'<a class="brand" href="{brand_href}">💸 셀러 마진 계산기</a>'
        + "".join(links)
        + "</div></header>\n"
    )


def footer(slug):
    items = [
        ("index", "마진 계산기"),
        ("guides/index", "가이드"),
        ("about", "사이트 소개"),
        ("contact", "문의"),
        ("privacy", "개인정보처리방침"),
    ]
    links = "".join(
        f'<a href="{rel(slug, t)}">{l}</a>' for t, l in items
    )
    return (
        '<footer class="site-footer"><div class="wrap">'
        f"<nav>{links}</nav>"
        f"<p>© {YEAR} {BRAND}. 모든 계산 결과와 가이드는 참고용이며, 실제 정산 금액은 각 플랫폼의 정산 내역을 기준으로 합니다.</p>"
        "<p>수수료·세금 기준일: 2026년 12월 · 광고: 현재 게재하지 않음 · 문의: GitHub 이슈</p>"
        "</div></footer>\n"
    )


def reading_minutes(text):
    plain = re.sub(r"<[^>]+>", " ", text)
    plain = re.sub(r"\s+", " ", plain)
    hangul = len(re.findall(r"[가-힣]", plain))
    return max(3, round(hangul / 450))


def crumbs_html(p):
    slug = p["slug"]
    name = p["h1"]
    if slug.startswith("guides/"):
        return (
            f'<div class="crumbs"><a href="{rel(slug, "index")}">홈</a> › '
            f'<a href="{rel(slug, "guides/index")}">가이드</a> › '
            f"<span>{name}</span></div>"
        )
    return (
        f'<div class="crumbs"><a href="{rel(slug, "index")}">홈</a> › '
        f"<span>{name}</span></div>"
    )


def related_html(p):
    if not p["related"]:
        return ""
    items = []
    for r in p["related"]:
        q = BY_SLUG.get(f"guides/{r}")
        if not q:
            continue
        items.append(
            f'<li><a href="{pathlib.Path(q["slug"]).name}.html">{q["h1"]}</a></li>'
        )
    if not items:
        return ""
    return (
        '<div class="related"><h2>함께 읽으면 좋은 글</h2><ul>'
        + "".join(items)
        + "</ul></div>"
    )


def cta_html(slug):
    if not slug.startswith("guides/"):
        return ""
    return (
        f'<a class="cta" href="{rel(slug, "index")}">'
        "<strong>💸 이 글의 공식을 계산기로 바로 확인하기</strong>"
        "<span>플랫폼을 고르고 금액만 넣으면 수수료·정산금·순수익이 즉시 나옵니다. "
        "목표 순수익에서 판매가를 역산할 수도 있습니다.</span></a>"
    )


def build_page(p):
    slug = p["slug"]
    body = (CONTENT / f"{pathlib.Path(slug).name}.html").read_text(encoding="utf-8")
    mins = reading_minutes(body)
    meta = (
        '<div class="art-meta">기준일 <strong>2026년 12월 17일</strong> · '
        f"읽는 시간 약 {mins}분 · <strong>{BRAND}</strong> 편집</div>"
    )
    art = (
        '<main class="wrap"><article class="article">'
        + crumbs_html(p)
        + f'<h1 class="art-title">{htmllib.escape(p["h1"])}</h1>'
        + meta
        + body
        + AD_SLOT
        + cta_html(slug)
        + related_html(p)
        + "</article></main>\n"
    )
    out = ROOT / f"{slug}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head(p) + nav(slug) + art + footer(slug) + "</body>\n</html>\n", encoding="utf-8")
    return out


def build_guides_index():
    slug = "guides/index"
    p = dict(
        slug=slug,
        tag="가이드",
        title="셀러·프리랜서 실전 가이드 10편 — 수수료·정산·가격·세금",
        h1="셀러·프리랜서 실전 가이드",
        desc="크몽·스마트스토어·쿠팡 수수료 구조, 판매가 역산 공식, 정산 주기, 부가세 계산, 초기 리뷰·가격 전략, 디지털 상품 마진, 배송·반품 손익분기, 사업자등록 체크리스트를 실제 계산 예시와 함께 정리했습니다.",
        related=[],
    )
    cards = []
    for g in GUIDES:
        cards.append(
            f'<a class="guide-card" href="{pathlib.Path(g["slug"]).name}.html">'
            f'<span class="tag">{g["tag"]}</span>'
            f'<span class="t">{htmllib.escape(g["h1"])}</span>'
            f'<span class="d">{htmllib.escape(g["desc"][:110])}…</span></a>'
        )
    table = ['<div><table><thead><tr><th>분류</th><th>글</th><th>다루는 내용</th></tr></thead><tbody>']
    for g in GUIDES:
        table.append(
            f'<tr><td>{g["tag"]}</td>'
            f'<td><a href="{pathlib.Path(g["slug"]).name}.html">{htmllib.escape(g["h1"])}</a></td>'
            f'<td>{htmllib.escape(g["desc"][:90])}…</td></tr>'
        )
    table.append("</tbody></table></div>")
    body = (
        '<p class="lede">크몽·스마트스토어·쿠팡의 수수료를 실제 숫자로 계산하고, '
        "가격을 정하는 순서, 정산이 들어오는 시점, 세금 신고 일정까지 순서대로 정리한 10편입니다. "
        "모든 글에 계산 예시와 기준일을 넣었습니다.</p>"
        '<div class="guide-grid">' + "".join(cards) + "</div>"
        + '<h2 id="all">전체 글 목록</h2>' + "".join(table)
        + '<h2 id="start">어디서부터 읽을까</h2>'
        + "<p>처음 시작한다면 <strong>① <a href=\"reverse-margin.html\">판매가 역산 공식</a></strong>으로 "
        "내 상품의 최소 가격을 정하고, <strong>② <a href=\"coupang-fee.html\">쿠팡</a> 또는 "
        "<a href=\"smartstore-fee.html\">스마트스토어 수수료</a></strong>로 실제 공제액을 확인한 뒤, "
        "<strong>③ <a href=\"payout-cycle.html\">정산 주기</a></strong>로 자금 계획을 세우는 순서가 효율적입니다. "
        "세금이 걱정된다면 <a href=\"vat-included.html\">부가세 계산</a>과 "
        "<a href=\"business-tax-checklist.html\">사업자등록 체크리스트</a>를 함께 보세요.</p>"
        + AD_SLOT
        + f'<a class="cta" href="{rel(slug, "index")}"><strong>💸 마진 계산기 바로 쓰기</strong>'
        "<span>판매가를 넣으면 수수료·정산금·순수익을, 목표 순수익을 넣으면 필요한 판매가를 계산합니다.</span></a>"
    )
    mins = reading_minutes(body)
    art = (
        '<main class="wrap"><article class="article">'
        + crumbs_html(p)
        + f'<h1 class="art-title">{htmllib.escape(p["h1"])}</h1>'
        + f'<div class="art-meta">기준일 <strong>2026년 12월 17일</strong> · 전체 10편 · <strong>{BRAND}</strong> 편집</div>'
        + body
        + "</article></main>\n"
    )
    out = ROOT / "guides" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head(p) + nav(slug) + art + footer(slug) + "</body>\n</html>\n", encoding="utf-8")
    return out


def build_404():
    slug = "404"
    p = dict(
        slug="404",
        title="페이지를 찾을 수 없습니다 — 셀러·프리랜서 마진 계산기",
        h1="페이지를 찾을 수 없습니다",
        desc="요청한 페이지가 없습니다. 마진 계산기와 셀러·프리랜서 가이드로 이동해 주세요.",
        related=[],
    )
    # 404는 루트에 있으므로 상대경로 보정
    body = (
        '<p class="lede">주소가 바뀌었거나 잘못 입력된 것 같습니다. 아래에서 원하는 페이지로 이동해 주세요.</p>'
        '<ul><li><a href="/seller-margin-calc/index.html">마진 계산기</a></li>'
        '<li><a href="/seller-margin-calc/guides/index.html">셀러·프리랜서 가이드 10편</a></li>'
        '<li><a href="/seller-margin-calc/about.html">사이트 소개 및 계산 기준</a></li>'
        '<li><a href="/seller-margin-calc/contact.html">문의</a></li></ul>'
    )
    art = (
        '<main class="wrap"><article class="article">'
        f'<h1 class="art-title">{htmllib.escape(p["h1"])}</h1>'
        f'<div class="art-meta">오류 404</div>'
        + body
        + "</article></main>\n"
    )
    out = ROOT / "404.html"
    doc = head(p) + nav(slug) + art + footer(slug) + "</body>\n</html>\n"
    # 어떤 경로에서 404가 떠도 동작하도록 루트 기준 절대경로로 바꾼다
    for name in ("index", "guides/index", "about", "contact", "privacy"):
        doc = doc.replace(f'href="{name}.html"', f'href="/seller-margin-calc/{name}.html"')
    doc = doc.replace('href="assets/', 'href="/seller-margin-calc/assets/')
    doc = doc.replace(
        '<meta name="robots" content="index,follow,max-image-preview:large" />',
        '<meta name="robots" content="noindex,follow" />',
    )
    doc = re.sub(r'<link rel="canonical"[^>]*/>\n', "", doc)
    out.write_text(doc, encoding="utf-8")
    return out


def build_sitemap():
    entries = [(f"{SITE}/", "1.0", "weekly"), ("{}/guides/index.html".format(SITE), "0.9", "weekly")]
    for g in GUIDES:
        entries.append((f"{SITE}/{g['slug']}.html", "0.8", "monthly"))
    for q in POLICY:
        pri = "0.6" if q["slug"] == "about" else "0.4"
        entries.append((f"{SITE}/{q['slug']}.html", pri, "yearly"))
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, pri, freq in entries:
        lines.append("  <url>")
        lines.append(f"    <loc>{loc}</loc>")
        lines.append(f"    <lastmod>{TODAY}</lastmod>")
        lines.append(f"    <changefreq>{freq}</changefreq>")
        lines.append(f"    <priority>{pri}</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /tools/\n"
        "\n"
        f"Sitemap: {SITE}/sitemap.xml\n"
    )
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")


def main():
    made = []
    for p in ALL:
        made.append(build_page(p))
    made.append(build_guides_index())
    made.append(build_404())
    build_sitemap()
    for m in made:
        print("built", m.relative_to(ROOT))


if __name__ == "__main__":
    main()
