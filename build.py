"""data/quotes.json(앞뒤를 읽고 확인한 문장)으로 site/ 를 통째로 굽는다. API 는 부르지 않는다.

    SITE_URL=https://주소 REPO_URL=https://github.com/… python build.py [--그림없이]
"""
import functools, hashlib, html, json, os, pathlib, re, shutil, sys
from PIL import Image, ImageDraw, ImageFont

여기 = pathlib.Path(__file__).parent
밖 = 여기 / "site"
URL = os.environ.get("SITE_URL", "").rstrip("/")
저장소 = os.environ.get("REPO_URL", "").rstrip("/")
자료 = json.loads((여기 / "data/quotes.json").read_text(encoding="utf8"))
AI = {"claude-haiku-5.5": "Claude", "gemini-3.5-flash-lite": "Gemini", "gpt-6-luna": "GPT",
      "google-ai-overview": "구글 AI 개요", "naver-ai-mode": "네이버 AI탭", "naver-ai-overview": "네이버 AI 브리핑"}
분야말 = [("home", "집과 가전"), ("electronics", "전자기기"), ("baby", "아기"), ("beauty", "화장품"), ("fashion", "옷과 가방"),
       ("food", "먹는 것"), ("sports", "운동"), ("vehicle", "탈것"), ("pet", "반려동물"), ("health", "몸 관리"), ("", "그 밖")]
글꼴길 = 여기 / "src/NotoSansKR-VF.ttf"  # 공유 그림에만 쓴다. 화면은 기기에 있는 글꼴로 보인다
그림들 = json.loads((여기 / "src/icons.json").read_text(encoding="utf8"))
# 크게 보일 짧은 말과, 받을 분께 보일 문장(이름과 값을 가림). 물건과 문장이 글자까지 같을 때만 붙는다
쉬운 = {(x["물건"], x["문장"]): x for x in json.loads((여기 / "data/easy.json").read_text(encoding="utf8"))}
# 뜻이 같은 단점끼리 묶은 것(갈래마다). 문장이 글자까지 같을 때만 붙는다. 결과 화면의 「비슷한 말이 더 있어요」에 쓴다. 「내가만」은 물건 값 이야기: 받는 분은 값을 못 보고 고르셨으니 받은 답에서는 쓰지 않는다
같은점 = json.loads((여기 / "data/same.json").read_text(encoding="utf8"))
# 첫 화면 칸에 적을 때 알아들을 다른 이름(화면에는 보이지 않는다). 「여럿이라_묻는_말」은 꼭 같아도 어느 것인지 묻는다
다른이름 = json.loads((여기 / "data/names.json").read_text(encoding="utf8"))
# 첫 화면에 보일 물건과 문장. 화면에 나오는 AI의 말은 모두 data/quotes.json 에서 온다(앞에 흐리게 보이는 추천 말은 그 문장의 「추천」 칸).
첫물건 = "킨들 베이직"
첫단점 = "잠금화면 광고가 붙는 저가 모델"
# 찾기말은 아니지만 문장에 나오면 물건이 드러나는 말
더가림 = {"다이슨 에어랩 코안다2x": ["에어랩", "코안다"], "아이패드 에어": ["애플", "Apple"], "갤럭시 버즈4 프로": ["갤럭시"], "픽셀 11 Pro Fold": ["픽셀"],
       "삼성 스마트싱스 플러그": ["삼성 스마트싱스", "스마트싱스"], "덴티넘 슈퍼소프트 스펀지 치실": ["스펀지 치실"], "닌텐도 스위치 라이트": ["스위치 2", "OLED"],
       "킨들 베이직": ["아마존"], "킨들 페이퍼화이트": ["아마존"], "킨들 스크라이브": ["아마존"], "맥북 프로": ["macOS", "맥북"], "글로벌나이프": ["G-57"], "JBL Charge 6": ["Flip 7"],
       "발코니팜 팟": ["LG 안내"], "데카트론": ["900 홈짐 랙"], "애플 홈킷": ["애플 홈킷", "애플"], "브라운 IRT6525": ["6520"], "갤럭시 Z 플립8": ["엑시노스", "폴드", "플립"],
       "LG 디오스 DUE1BGLE": ["트루스팀"], "LG 디오스 DUE2BGE": ["트루스팀"], "네오봇": ["레고"]}
곳말 = (("claude", "Claude"), ("gemini", "Gemini"), ("gpt", "GPT"))


def 곳이름(k):
    """AI 이름. 모델 판 번호가 바뀐 주에도 같은 이름으로 부른다."""
    return AI.get(k) or next((n for p, n in 곳말 if k.startswith(p)), k)

e = lambda s: html.escape(str(s), quote=True)
짧은 = lambda q: re.sub(r"-ko$", "", q["slug"])
원 = lambda q: f"https://www.genrank.com/q/{q['slug']}"


def 날(s):
    y, m, d = map(int, s.split("-"))
    return f"{y}년 {m}월 {d}일"


제목바꿈 = {"가장 좋은 드론": "드론", "분유포트나 분유제조기": "분유포트·분유제조기", "이동식 TV나 스마트 모니터": "이동식 TV·스마트 모니터", "소프트웨어 개발에 가장 좋은 노트북": "개발용 노트북",
        "머리 말리면서 스타일링 되는 멀티 스타일러": "드라이 겸용 멀티 스타일러", "홈짐을 꾸리기에 가장 좋은 운동 기구 브랜드": "홈짐 운동 기구 브랜드", "출퇴근용으로 가장 좋은 자전거": "출퇴근용 자전거",
        "출장이 잦은 사람에게 좋은 기내용 캐리어": "출장용 기내 캐리어", "신혼부부가 쓰기 좋은 감성 도자기 식기 세트": "신혼 도자기 식기 세트", "부모님 쓰시기 좋은 효도폰": "부모님 효도폰",
        "바람 세고 모발 손상 적은 헤어 드라이기": "바람 센 헤어 드라이기", "나무 가지치기할 때 쓰기 좋은 전정가위": "가지치기용 전정가위", "여행 가서 쓰기 좋은 똑딱이 카메라": "여행용 똑딱이 카메라",
        "총각김치나 깍두기 맛있는": "총각김치·깍두기", "3세 4세 아이 첫 보드게임으로 좋은": "3세 4세 아이 첫 보드게임", "이유식 마스터기 좋은 브랜드": "이유식 마스터기 브랜드",
        "스텐 프라이팬 좋은 브랜드": "스텐 프라이팬 브랜드", "구스 이불 좋은 브랜드": "구스 이불 브랜드", "날면도기 좋은 브랜드": "날면도기 브랜드",
        "이유식 보관용기 좋은 브랜드": "이유식 보관용기 브랜드", "한식 그릇 예쁜 브랜드": "예쁜 한식 그릇 브랜드", "창문형 에어컨 괜찮은 브랜드": "창문형 에어컨 브랜드",
        "가벼운 무선청소기": "가벼운 무선청소기", "PDF 보기와 필기에 좋은 전자책 리더기": "PDF 보고 필기하기 좋은 전자책 리더기"}


def 주제(t):
    """질문에서 부탁하는 말만 떼어 짧은 제목으로."""
    t = re.sub(r"\s*(하나만 )?(추천해 ?줘|추천해 주세요|알려 ?줘|뭐 ?있어|뭐야|뭐가 좋아|뭐가 제일 좋아|어디야)\??$", "", t.strip())
    t = re.sub(r"\s*(어디 브랜드가|어느 브랜드가)( 제일)? 좋아\??$", "", t)
    t = re.sub(r"(은|는)\?$", "", t.strip())
    t = re.sub(r"( 중에 맛있는| 가성비 좋은| 괜찮은)? 거$", "", t).strip(" ?")
    return 제목바꿈.get(t, t)


def 분야(q):
    k = " ".join(q.get("분야") or [])
    return next(n for s, n in 분야말 if not s or f"products-{s}" in k)


def 가까움(a, b):
    """두 질문의 분야 키(products-baby-feeding 꼴)가 앞에서부터 몇 마디 같은가."""
    x, y = (a.get("분야") or [""])[0].split("-"), (b.get("분야") or [""])[0].split("-")
    return next((i for i, (p, r) in enumerate(zip(x, y)) if p != r), min(len(x), len(y)))


def 보임(x):
    """원문의 앞이나 뒤를 자른 인용은 말줄임표로 밝힌다."""
    t = x["문장"]
    뒤 = x.get("뒤") or re.search(r"(지만|때문에|므로|이라|어|고|며|나|아|여|라|서|니|는|여기면|많다면|거나)$", t)
    return ("…" if x.get("앞") else "") + t + ("…" if 뒤 else "")


def 가림(t, w, q=None):
    """물건 이름을 감싼다. 같은 쪽에 있는 다른 물건의 이름도 감싼다. 가리는 일은 화면에서 자바스크립트가 한다."""
    말 = sorted({x for v in (q["물건"] if q else [w]) for x in (v["이름"], *v["찾기"], *더가림.get(v["이름"], []))}, key=len, reverse=True)
    p = re.compile("|".join(re.escape(e(x)) for x in 말 if len(x) > 1), re.I)
    return p.sub(lambda m: f'<span class="ink">{m[0]}</span>', e(t))


# 견줄 이름이 가려져도 나머지 말만으로 뜻이 통하는 문장(앞머리로 적는다). 여기 없는 「[이름]보다」 꼴은 고르는 화면에서 뺀다
통하는말 = ("본체 가격은 10만 원대 중반이 일반적이라", "가격은 캐리어나 삼성보다", "기존 6520 모델 대비", "망원 카메라가 없으며")


def 못읽을말(x, w, 가릴):
    """이름을 가리면 무엇과 견준 말인지 알 수 없는 문장인가(「소음은 [이름]보다 약간 높다」)."""
    제 = {t.lower() for t in (w["이름"], *w["찾기"])}
    return not x["문장"].startswith(통하는말) and any(html.unescape(m[1]).lower() not in 제 and html.unescape(m[1]).lower() not in w["이름"].lower() for m in re.finditer(r'<span class="ink">([^<]*)</span>[^.,<]{0,14}?(?:보다|에 비해|대비)', 가림(보임(x), w, 가릴)))


뜯으면 = "선크림|생리대|물티슈|티슈|치실|젖병|유축기|면도기|구강세정기|이어폰"  # 뜯거나 쓰면 반품이 안 될 수 있는 것


def 곳날(x, q):
    """문장마다 어느 AI가 언제 한 말인지. 지난주에 확인한 문장은 지난주 날짜로 남는다."""
    _, m, d = map(int, x.get("주", q["주"]).split("-"))
    return f"{곳이름(x['AI'])}의 답, {m}월 {d}일 주"


def 주글(주):
    _, m, d = map(int, 주.split("-"))
    return f"{m}월 {d}일 주"


def 센주(q, w):
    """몇 곳이 이 물건을 말했는지 센 주. 새 주 답에서 문장을 다 다시 찾지 못한 물건은 앞 주에 센 수가 남아 있다."""
    return w.get("말한주", q["주"])


def 물건갈래(q, w):
    """이 물건의 단점이 드는 갈래(주소, 이름). 「싫다」고 한 것을 다른 물건을 고를 때 알아보는 데 쓴다."""
    있는 = {주소.split("/")[1] for 종, 주소, *_ in 모음() if 종 == "con"}  # 모아 보는 쪽이 있는 갈래만(화면에서 그 쪽으로 잇는다)
    return [[주소, 이름] for 주소, _, 이름, p, 뺄 in 갈래 if 주소 in 있는 and any(갈래고르기(p, 뺄)(q, w, g) for g in w["단점"])]


def 공개(q):
    물건 = []
    for w in q["물건"]:
        d = {"이름": w["이름"], "단점": [[곳날(g[0], q), 보임(g[0])] for g in w["단점"]]}
        if 물건갈래(q, w):
            d["갈"] = 물건갈래(q, w)
        if 한곳만(q, w):  # 그 물건 이름이 나온 답을 전부 읽어 확인한 물건에만 붙는다
            d["한곳"] = f"{주글(센주(q, w))}에 AI {몇곳(len(w['말한AI']), '의')} 답에 나왔는데, 단점은 {곳이름(w['단점'][0][0]['AI'])}의 답에서만 찾았습니다."
        물건.append(d)
    return {"slug": 짧은(q), "원": 원(q), "주제": 주제(q["질문"]), "브랜드": "브랜드" in q["질문"], "뜯": 분야(q) in ("먹는 것", "화장품") or bool(re.search(뜯으면, q["질문"])), "물건": 물건}


로고 = """<svg class="logo" role="img" aria-label="다만," viewBox="0 0 88 38" fill="#005c4c"><path d="M1 5h19v6H8v12q7 0 13-1l.6 5.8Q14 29 1 29ZM24 2h7v12h6v6h-6v16h-7ZM40 4h19v17H40ZM46.5 9.5v6h6v-6ZM63 2h7v8h6v6h-6v10h-7ZM43 24h7v6h21v6H43Z" fill-rule="evenodd"/><path fill="#b63324" d="M82 23a5 5 0 0 1 5 5c0 4-3 8-9 10l-1.5-3.2c2.7-1.4 4-2.5 4.5-3.2a4.4 4.4 0 1 1 1-8.6Z"/></svg>"""


def 물건그림(이름):
    return f'<svg viewBox="0 0 56 56" aria-hidden="true" stroke="#124e45" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle class="spot" cx="28" cy="28" r="27" stroke="none"/>{그림들[이름]}</svg>'


화살 = '<svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h16m-7-7 7 7-7 7"/></svg>'


def 껍데기(길, 제목, 설명, 몸, 그림="og/home.png", 깊이=0, 더="", 머리칸=None, 몸꼴="", 출처=""):
    밑 = "../" * 깊이
    if 길 == "404.html" and URL:  # 어느 깊이의 주소에서 떠도 그림과 꾸밈이 나오게
        밑 = URL + "/"
    절대 = lambda p: f"{URL}/{p}" if URL else 밑 + p
    뿌리 = 밑 or "./"
    if 머리칸 is None:
        머리칸 = f'<header class="top"><a href="{뿌리}" class="home-link">{로고}</a><a class="sub" href="{밑}about/">단점을 모은 방법</a></header>'
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(제목)}</title><meta name="description" content="{e(설명)}">
{f'<link rel="canonical" href="{절대(길)}">' if URL else ''}
<meta property="og:type" content="website"><meta property="og:site_name" content="다만,"><meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{e(제목)}"><meta property="og:description" content="{e(설명)}">
<meta property="og:image" content="{절대(그림)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{'#e1f6ec' if 몸꼴 == 'front' else '#ffffff'}"><meta name="referrer" content="no-referrer"><link rel="icon" href="{밑}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{밑}assets/style.css"><script>document.documentElement.className="js"</script><script type="application/json" id="messages">{json.dumps(알림말, ensure_ascii=False)}</script>{더}</head>
<body{f' class="{몸꼴}"' if 몸꼴 else ''} data-root="{뿌리}" data-week="{max(q["주"] for q in 자료)}"><a class="skip" href="#main">본문으로</a>
{머리칸}<main id="main" tabindex="-1">{몸}</main>
<footer><p>출처: <a href="https://www.genrank.com">GenRank.com</a>{출처 or "."} 문장은 AI가 한 말입니다. 맞는지는 사기 전에 상품 화면에서 확인하세요.</p><p>단점 문장은 저희가 골라낸 것입니다. GenRank.com의 순위나 평가가 아닙니다.</p><p>{주글(max(q["주"] for q in 자료))}까지 받은 답입니다. <a href="{밑}about/#update">월요일마다 새로 받습니다.</a></p>
{f'<p><a href="{저장소}/issues">틀린 문장 알리기</a></p>' if 저장소 else ''}</footer>
<script src="{밑}assets/app.js" defer onerror="document.documentElement.className=''"></script></body></html>"""


# 한 화면에서 같이 고르는 물건 종류: (주소, 이름, 질문 주제에서 찾을 말). 여기 없는 질문은 그 질문 하나가 한 화면이다.
종류표 = [("vacuum", "청소기", r"청소기"), ("laptop", "노트북", r"노트북"), ("earphones", "이어폰", r"이어폰"), ("water-purifier", "정수기", r"정수기"),
       ("tablet", "태블릿", r"태블릿"), ("monitor", "모니터", r"사무용 모니터"), ("ereader", "이북리더기", r"전자책 리더기|이북리더기"), ("coffee-machine", "커피머신", r"커피머신"),
       ("massage-chair", "안마의자", r"안마의자"), ("luggage", "캐리어", r"캐리어"), ("shaver", "전기면도기", r"전기면도기"), ("keyboard", "키보드", r"키보드"),
       ("phone-case", "폰케이스", r"폰케이스|휴대폰 케이스"), ("breast-pump", "유축기", r"유축기"), ("baby-carrier", "아기띠", r"아기띠"), ("fire-pit", "캠핑 화로대", r"화로대"),
       ("robot-toy", "로봇 완구", r"로봇 완구"), ("tableware", "그릇", r"그릇|식기 세트"), ("air-conditioner", "에어컨", r"에어컨"), ("projector", "빔프로젝터", r"프로젝터")]
# 첫 화면에서 고르고 받을 분께도 물을 수 있는 갈래(고르는 화면 주소: 부르는 이름). 이 차례로 보이고, 처음 셋은 그림과 함께 먼저 보인다
갈래이름 = {
    "pick/vacuum": "청소기",
    "pick/massage-chair": "안마의자",
    "pick/tableware": "그릇",
    "pick/coffee-machine": "커피머신",
    "q/home-grills-best-electric-grill": "전기그릴",
    "q/home-cookware-best-frying-pan": "프라이팬",
    "q/home-appliances-major-best-dishwasher": "식기세척기",
    "pick/water-purifier": "정수기",
    "pick/shaver": "전기면도기",
    "q/beauty-oral-best-water-flosser": "구강세정기",
    "pick/luggage": "캐리어",
    "pick/earphones": "이어폰",
    "pick/tablet": "태블릿",
    "pick/ereader": "이북리더기",
    "pick/laptop": "노트북",
    "q/electronics-tvs-best-general-3": "모니터",
    "q/electronics-peripherals-best-general": "키보드",
    "q/electronics-phones-best-general-5": "폴더블폰",
    "pick/phone-case": "폰케이스",
    "pick/projector": "빔프로젝터",
    "q/electronics-tvs-best-general-2": "TV",
    "pick/air-conditioner": "에어컨",
    "pick/baby-carrier": "아기띠",
    "pick/breast-pump": "유축기",
}
짧은키 = lambda 키: 키.split("/")[1]


@functools.lru_cache
def 종류들():
    """[(주소, 이름, [질문…])]. 한 질문은 한 종류에만 든다(표에서 먼저 맞은 쪽)."""
    쓴, 나 = set(), []
    for 키, 이름, p in 종류표:
        qs = [q for q in 자료 if id(q) not in 쓴 and re.search(p, 주제(q["질문"]))]
        쓴 |= {id(q) for q in qs}
        if qs:
            나.append((키, 이름, qs))
    return 나


def 고를것(qs):
    """고르는 화면 하나에 나올 물건들. 두 질문에 나온 같은 물건은 한 줄로 합친다. [(이름, [(질문, 물건, 보일 단점, 뺀 문장)…])]
    이름을 가리면 뜻이 안 통하는 문장은 이 화면에서만 빼고 결과에서 이름과 함께 보인다. 보일 단점이 하나도 없는 물건은 나오지 않는다."""
    모, 가릴 = {}, {"물건": [w for q in qs for w in q["물건"]]}
    for q in qs:
        for w in q["물건"]:
            거른 = [(g, [x for x in g if not 못읽을말(x, w, 가릴)]) for g in w["단점"]]
            보일 = [v for _, v in 거른 if v]
            if 보일:
                모.setdefault(w["이름"], []).append((q, w, 보일, [g[0] for g, v in 거른 if not v]))
    return list(모.items())


def 빠진물건(qs):
    """보일 단점이 하나도 없어 고르는 화면에 나오지 않는 물건 이름."""
    나온 = {이름 for 이름, _ in 고를것(qs)}
    return list(dict.fromkeys(w["이름"] for q in qs for w in q["물건"] if w["이름"] not in 나온))


# 그 이름이 모델이 아니라 회사(그 회사 제품 전체)를 가리키는 물건. 한 화면에 회사와 모델이 섞이면 줄마다 어느 쪽인지 적는다
회사 = {"LG전자", "파세코", "바디프랜드", "세라젬", "파나소닉", "UAG", "케이스티파이", "슈프케이스", "닥터브라운", "헤겐", "어파베이비", "포그내", "글로벌나이프", "덴비", "놋담", "포트메리온", "에라토"}


def 섞임(qs):
    return len({이름 in 회사 for 이름, _ in 고를것(qs)}) > 1


내가만 = {"pick/air-conditioner"}  # 설치하는 물건이라 선물로 묻지 않는다
부모아님 = {"pick/baby-carrier", "pick/breast-pump"}  # 「엄마」「아빠」 줄을 보이지 않는다
# 받을 분 화면에 나오면 안 되는 말: 이름을 아는 말들과 물건 값 이야기. 쓰면서 드는 돈(전기료·필터 값·캡슐)은 받는 분도 알아야 해서 보인다
이름말 = """ASUS TUF 그램북 맥북 macOS ROG UAG 케이스티파이 슈프 dbrand 슈피겐 링케 XGIMI 오브룸 앤커 네뷸라 뷰소닉 메델라 유니맘 스펙트라 다이슨 삼성 LG 엘지 브라운 필립스 파나소닉 갤럭시 에어팟 애플 아이패드 아마존 킨들 북스
오닉스 BOOX 소니 샥즈 비츠 QCY 레노버 아이뮤즈 샤오미 리디 후지쯔 덴비 포트메리온 에라토 놋담 코웨이 쿠쿠 SK매직 브리타 바디프랜드 코지마 제스파 세라젬 스메그 돌체 네스프레소 펠로우 캐리어나 파세코 쌤소나이트 리모와 어웨이 에르고 포그내 아이엔젤 베이비뵨 FE보다""".split()
값말 = re.compile(r"가격|최고가|저가|렌탈료|설치비")
금액 = re.compile(r"[\d천백] ?만 ?원|\d ?원")  # 필터 값·전기료처럼 쓰면서 드는 돈이 아니면 물건 값으로 본다
새값말 = re.compile(값말.pattern + r"|[\d천백] ?만 ?원|\d원|비싸|비싼|비쌉|고가|할인|예산")  # 사람이 안 본 새 문장에는 더 넓게 댄다


def 새는말(t, 쪽이름, 값=값말):
    """받을 분께 보일 글에 이름이나 물건 값이 남아 있으면 그 말들. 쪽이름 = 그 화면에 나오는 물건들의 이름과 찾기말."""
    작 = t.lower()
    return [x for x in dict.fromkeys([*이름말, *쪽이름]) if len(x) > 1 and x.lower() in 작] + ([값.search(t)[0]] if 값.search(t) else []) + ([금액.search(t)[0]] if 금액.search(t) and not re.search("필터|전기료|전기 ?요금|유지비", t) else [])


# 받을 분이 싫다고 한 말의 갈래. 그 분께 실제로 보인 한 줄에서 확인되는 것만 센다
보인갈래 = {"무거운 것": r"묵직|무겁|무거|무게|kg|615g", "소리가 나는 것": r"소리|소음|진동", "자리를 차지하는 것": r"폭|자리|부피|크기|두툼", "사고 나서 돈이 더 드는 것": r"정품|캡슐|따로|별도|필터 ?값|전기료|전기를"}


def 한줄(q, w, g, 가릴, 쪽이름, 여럿):
    """단점 하나가 화면마다 어떻게 보이는지. t 원래 문장 · m/e 내 화면의 가린 문장과 짧은 말 · gm/g 받을 분 화면의 가린 문장과 짧은 말 · 숨 받을 분께 안 보이는 까닭."""
    x, t = g[0], 보임(g[0])
    가린 = html.unescape(re.sub(r'<span class="ink">.*?</span>', "[가린 이름]", 가림(t, w, 가릴)))
    손 = 쉬운.get((w["이름"], t))
    if 손:
        d = {"m": 손["내문장"], "e": 손["내큰말"], "gm": 손["받는분문장"], "g": 손["큰말"], "숨": "값" if 손["값이야기뿐"] else "폰" if 손.get("폰따라") else ""}
        샌 = [] if d["숨"] else 새는말(d["g"] + " " + d["gm"], 쪽이름)
        if 샌:  # 이름이나 값이 드러나는 말은 받을 분께 보내지 않는다
            d["숨"] = "이름"
            print("받을 분께 안 보이게 한 줄(이름이나 값이 드러남):", 샌, "|", d["gm"])
    else:  # 새 문장: 짧은 말 없이 AI가 한 말 그대로. 이름이나 값이 들었으면 받을 분께는 안 보인다
        d = {"m": 가린, "e": "", "gm": t, "g": "", "숨": "값" if 새값말.search(t) else "이름" if 가린 != t or 새는말(t, 쪽이름) else ""}
    갈 = 물건갈래(q, {**w, "단점": [g]})
    주 = lambda v: 날(v.get("주", q["주"])) + " 주"
    d |= {"t": t, "a": 곳이름(x["AI"]), "주": 주(x), "물": 주제(q["질문"]) if 여럿 else "", "원": 원(q), "갈": 갈,
          "또": [[곳이름(v["AI"]), 주(v), 보임(v), 원(q)] for v in g[1:]]}
    d["받갈"] = [n for _, n in 물건갈래(q, w) if n in 보인갈래 and re.search(보인갈래[n], d["g"] + " " + d["gm"])] if not d["숨"] else []
    return d


@functools.lru_cache
def 고름자료(키):
    """고르는 화면 하나(키 = pick/… 또는 q/…)의 자료. 고르기 · 물어보기 · 받은 답 쪽이 모두 같은 자료를 쓴다.
    v 는 번호가 무엇을 가리키는지만으로 만든 확인 값이다: 물건 이름과 원래 문장, 그 차례. 하나라도 바뀌면 달라져서 옛 주소가 다른 물건을 가리키지 않는다.
    잰 주·짧은 말·가린 말·묶음은 넣지 않는다. 그것만 바뀌었는데 보낸 주소가 죽으면 받는 분이 못 여신다."""
    이름, qs = next((이름, qs) for k, 이름, qs in 고름들() if k == 키)
    여럿, 섞, 물건 = len(qs) > 1, 섞임(qs), []
    가릴 = {"물건": [w for q in qs for w in q["물건"]]}
    쪽이름 = [x for w in 가릴["물건"] for x in (w["이름"], *w["찾기"], *더가림.get(w["이름"], []))]
    for 이름줄, 짝 in 고를것(qs):
        d = {"이름": 이름줄, "단점": [], "뺀": []}
        if 섞:
            d["꼴"] = "회사" if 이름줄 in 회사 else "모델"
        for 째, (q, w, 보일, 뺀) in enumerate(짝):
            p = 공개(q)
            if not 째:
                d |= {"s": p["slug"], "원": p["원"], "주제": p["주제"], "뜯": p["뜯"], "브": p["브랜드"]}
                if len(짝) == 1 and 한곳만(q, w):
                    d["한곳"] = p["물건"][q["물건"].index(w)]["한곳"]
            for g in 보일:
                x = 한줄(q, w, g, 가릴, 쪽이름, 여럿)
                if x["t"] not in {y["t"] for y in d["단점"]}:
                    d["단점"].append(x)
            d["뺀"] += [한줄(q, w, [v], 가릴, 쪽이름, 여럿) for v in 뺀]
        # 짧은 말이 같은 둘째 줄은 고를 때 한 번만 보인다
        본, 본2 = set(), set()
        for x in d["단점"]:
            if x["g"] and not x["숨"]:
                x["숨"] = "겹침" if x["g"] in 본 else ""
                본.add(x["g"])
            x["겹"] = bool(x["e"]) and x["e"] in 본2
            본2.add(x["e"])
        물건.append(d)
    묶음 = (같은점.get(키) or 같은점.get(키.split("/")[1]) or []) if 키 in 갈래이름 else []
    for d in 물건:
        for x in d["단점"]:
            x["묶"] = [n for n, g in enumerate(묶음) if x["t"] in g["문장"]]
    보낼 = sum(any(not x["숨"] for x in d["단점"]) for d in 물건)
    모 = {"값묶": [n for n, g in enumerate(묶음) if g["내가만"]], "k": 키, "주제": 갈래이름.get(키, 이름), "선물": 키 in 갈래이름 and 보낼 >= 3 and 키 not in 내가만, "부모": 키 not in 부모아님, "물건": 물건}
    return {"v": hashlib.sha1(json.dumps([키, [[d["이름"], [x["t"] for x in d["단점"]]] for d in 물건]], ensure_ascii=False).encode()).hexdigest()[:7], **모}


@functools.lru_cache
def 고름들():
    """고르는 화면 전부: [(주소, 이름, [질문…])]. 질문마다 하나, 같은 종류의 질문이 둘 이상이면 합친 화면이 하나 더 있다."""
    return [(f"pick/{키}", 이름, qs) for 키, 이름, qs in 종류들() if len(qs) > 1] + [(f"q/{짧은(q)}", 주제(q["질문"]), [q]) for q in 자료]


def 자료칸(키):
    return f'<script type="application/json" id="q">{json.dumps(고름자료(키), ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>'


def 물건글(q, w, 보일, 가릴, 물음="", 앞=""):
    """한 물건의 단점 문장들(원문 그대로)과 몇 곳이 말했는지. 앞 = 물음마다 센 값이 다를 때 어느 물음에서 센 것인지. 가릴 = 이 화면에 함께 나오는 물건들(이름을 서로 가린다)."""
    말 = ""
    for 몇째, g in enumerate(보일):
        말 += f'<blockquote><p class="say">{가림(보임(g[0]), w, 가릴)}</p><footer><a href="{원(q)}">{e(곳날(g[0], q))}</a>{물음}</footer></blockquote>'
        # 단점이 둘 이상인 물건은 어느 단점을 다른 AI도 말했는지 적는다(안 적으면 마지막 단점에 딸린 말로 읽힌다)
        어느 = f'{("첫", "두", "세", "네", "다섯")[몇째]} 번째 단점은 ' if len(보일) > 1 else ""
        말 += "".join(f'<p class="also">{어느}{e(곳이름(x["AI"]))}도 말했습니다(<a href="{원(q)}">{e(곳날(x, q).split(", ")[1])}</a>). <q>{가림(보임(x), w, 가릴)}</q></p>' for x in g[1:])
    곳, 말한 = list(dict.fromkeys(곳이름(x["AI"]) for g in w["단점"] for x in g)), len(w["말한AI"])
    그때 = "" if 센주(q, w) == q["주"] else f"{주글(센주(q, w))}에는 "
    if 말한 == 1:
        셈말 = f"{그때}AI 여섯 곳 중 {곳[0]}만 이 물건을 말했습니다."
    elif 한곳만(q, w):
        셈말 = f"{그때}AI {몇곳(말한)} 이 물건을 말했습니다. <strong>단점은 {곳[0]}의 답에서만 찾았습니다.</strong>"
    else:  # 다른 답을 다 읽지 않았거나 다른 곳도 아쉬운 점을 적었으면 「한 곳만」이라고 말하지 않는다
        셈말 = f"{그때}AI {몇곳(말한)} 이 물건을 말했" + (f"고, 단점은 {', '.join(곳)}에서 찾았습니다." if len(곳) > 1 else "습니다.")
        if 읽음(q, w) and 다른곳단점(w):
            셈말 += f' {", ".join(다른곳단점(w))}의 답에도 아쉬운 점으로 읽힐 말이 있지만 싣지 않았습니다(<a href="../../about/#skip">까닭</a>).'
    return 말 + f'<p class="count">{앞}{셈말}</p>'


def 고름몸(키, 이름, qs, 덧=""):
    """고르는 화면의 몸. 자바스크립트가 없으면 이름과 단점이 그대로 보이는 목록이고, 있으면 app.js 가 자료칸을 읽어 이름을 가린 고르는 화면으로 바꾼다."""
    여럿, 섞, 가릴 = len(qs) > 1, 섞임(qs), {"물건": [w for q in qs for w in q["물건"]]}
    줄 = ""
    for 물, 짝 in 고를것(qs):
        글 = "".join(물건글(q, w, 보일, 가릴, f' · 물음: 「{e(주제(q["질문"]))}」' if 여럿 else "", f'「{e(주제(q["질문"]))}」 물음에서는 ' if len(짝) > 1 else "") for q, w, 보일, _ in (짝 if 여럿 else 짝[:1]))
        줄 += f'<li class="item"><div class="t"><p class="name"><span class="ink">{e(물)}</span>{f' <small>{"회사" if 물 in 회사 else "모델"}</small>' if 섞 else ""}</p>{글}</div></li>'
    n = len(고를것(qs))
    if 여럿:
        원문 = f"GenRank가 AI 여섯 곳에 물은 질문 {len(qs)}개의 답에서 골랐습니다. 문장마다 어느 물음의 답인지와 AI가 답한 주를 적었습니다. GenRank.com 원문: " + ", ".join(f'<a href="{원(q)}">「{e(주제(q["질문"]))}」</a>' for q in qs)
    else:
        원문 = f'문장마다 AI가 답한 주를 적었습니다. <a href="{원(qs[0])}">GenRank.com에서 이 질문의 답 전부 보기</a>'
    if 빠진물건(qs):
        원문 += f' 이름을 가리면 무엇과 견준 말인지 알 수 없는 단점만 있는 물건은 이 화면에서 뺐습니다: {e(", ".join(빠진물건(qs)))}.'
    if 섞:
        덧 += '<p class="kind">「회사」라고 적힌 줄은 그 회사 제품을 통틀어 한 말이고, 「모델」은 그 모델 하나를 두고 한 말입니다.</p>\n'
    return n, f"""<div id="app"><article class="sheet play static" id="pick">
<h1>{e(이름)}, 싫은 것만 골라요</h1>
<p class="lead">AI가 추천하면서 붙인 단점입니다.</p>
{덧}<ol class="items">{줄}</ol>
<p class="lead">고른 뒤에는 남은 물건마다 「가격 찾아보기」와 「각서 쓰기」가 나옵니다. 각서를 쓴 물건은 반품 기한이 이틀 남는 날을 「달력에 넣기」로 남길 수 있습니다.</p>
<p class="src">{원문}</p>
</article></div>
{자료칸(키)}"""


def 질문쪽(q):
    나올 = 고를것([q])
    t, n = 주제(q["질문"]), len(나올)
    이름들 = ", ".join(이름 for 이름, _ in 나올[:3])
    두이름 = ", ".join(이름 for 이름, _ in 나올[:2])
    k = 자료.index(q)
    # 같은 큰 분야 안에서도 세부 분야가 가까운 것부터(식기세척기 옆에 전정가위가 나오지 않게)
    이웃 = sorted((x for x in 자료 if x is not q and 분야(x) == 분야(q)), key=lambda x: (-가까움(q, x), (자료.index(x) - k) % len(자료)))[:4]
    곁 = "".join(f'<li><a href="../{짧은(x)}/">{e(주제(x["질문"]))}</a></li>' for x in 이웃)
    구조 = {"@context": "https://schema.org", "@type": "ItemList", "name": f"{t}: AI가 말한 단점", "numberOfItems": n,
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": 이름, "description": 보임(짝[0][2][0][0])} for i, (이름, 짝) in enumerate(나올)]}
    # 같은 종류의 다른 질문이 있으면 합친 화면으로 잇는다
    무리 = next(((키, 이름, qs) for 키, 이름, qs in 종류들() if q in qs and len(qs) > 1), None)
    덧 = f'<p class="merge"><a href="../../pick/{무리[0]}/">다른 {e(무리[1])} 질문까지 합쳐 {len(고를것(무리[2]))}개 한 번에 고르기</a></p>\n' if 무리 else ""
    _, 몸 = 고름몸(f"q/{짧은(q)}", t, [q], 덧)
    몸 += f'\n<nav class="near" aria-label="비슷한 물건"><h2>이것도 사려던 참이면</h2><ul>{곁}</ul></nav>' if 곁 else ""
    설명 = f"{이름들}. AI가 추천하면서 작게 붙인 단점을 모았습니다. 고를 때는 짧게 풀어 쓰고, 결과에서 원문을 보여 드립니다."
    머리 = f'<script type="application/ld+json">{json.dumps(구조, ensure_ascii=False)}</script>'
    return 껍데기(f"q/{짧은(q)}/", f"{t} 고를 때 알아둘 단점: {두이름}{' 등' if n > 2 else ''} | 다만,", 설명, 몸, f"og/{짧은(q)}.png", 2, 머리)


def 종류쪽(키, 이름, qs):
    """같은 종류의 질문 여럿을 합쳐 한 화면에서 고르는 쪽."""
    n, 몸 = 고름몸(f"pick/{키}", 이름, qs)
    물음들 = ", ".join(f"「{주제(q['질문'])}」" for q in qs)
    return 껍데기(f"pick/{키}/", f"{이름} {n}개, AI가 추천하면서 붙인 단점만 보고 고르기 | 다만,",
                f"{물음들}. 이 질문들의 답에서 AI가 추천하면서 작게 붙인 단점을 모았습니다. 고를 때는 짧게 풀어 쓰고, 결과에서 원문을 보여 드립니다.", 몸, f"og/pick-{키}.png", 2)


def 물을갈래():
    """지금 자료에 있는 갈래: [(고르는 화면 주소, 이름)]."""
    있는 = {k for k, *_ in 고름들()}
    return [(k, 이름) for k, 이름 in 갈래이름.items() if k in 있는]


def 보기출처(단):
    """첫 화면 보기 세 줄이 온 물음과 주. 같은 물음에서 온 줄은 번호를 묶는다."""
    묶 = {}
    for n, d in enumerate(단, 1):
        묶.setdefault((d["원"], re.sub(r"^\d+년 ", "", d["주"])), []).append(str(n))
    주들 = {주 for _, 주 in 묶}
    한주 = next(iter(주들)) if len(주들) == 1 else ""
    고리 = lambda 원, 번, 주: f'<a href="{원}" aria-label="{번}번 말이 나온 GenRank.com 원문">{번}번{"" if 한주 else ", " + 주}</a>'
    return (f"{한주} 답이에요. " if 한주 else "") + "원문 " + " ".join(고리(원, "·".join(번), 주) for (원, 주), 번 in 묶.items())


def 물음출처(키, 가려):
    """부탁과 답장 쪽 맨 아래: 이 말들이 나온 GenRank.com 물음으로 가는 길.
    가려 = 받을 분 화면. 물음 제목에 「가성비 좋은」 같은 값 이야기가 있어 제목은 적지 않고, 누르면 이름이 보인다고 먼저 적는다."""
    qs = next(qs for k, _, qs in 고름들() if k == 키)
    if not 가려:
        return "의 물음 " + ", ".join(f'<a href="{원(q)}">「{e(주제(q["질문"]))}」</a>' for q in qs) + "."
    if len(qs) == 1:
        return f'의 <a href="{원(qs[0])}">물음 하나</a>. 그곳을 누르면 물건 이름이 보입니다.'
    째 = ("첫째", "둘째", "셋째", "넷째", "다섯째", "여섯째", "일곱째", "여덟째")
    셈 = ("두", "세", "네", "다섯", "여섯", "일곱", "여덟")[len(qs) - 2]
    고리 = ", ".join(f'<a href="{원(q)}">{째[n]}</a>' for n, q in enumerate(qs))
    return f"의 물음 {셈} 개({고리}). 이 {셈} 곳을 누르면 물건 이름이 보입니다."


# 빈 결과, 느림, 오류를 알리는 글(화면에 뜨는 글 그대로). app.js 도 이 글을 쓴다
알림말 = json.loads((여기 / "src/messages.json").read_text(encoding="utf8"))


def 가린목록(키, 이름도=False):
    """부탁과 답장 쪽 첫 HTML에 들어가는 글: 받을 분께 보일 말만(이름과 값이 든 말은 이미 뺀 것). 자바스크립트가 켜지면 숨고 누르는 화면이 나온다.
    이름도 = 답장 쪽. 보낸 분이 여는 쪽이라 물건 이름을 함께 적는다."""
    줄 = []
    for d in 고름자료(키)["물건"]:
        for x in d["단점"]:
            if not x["숨"]:
                때 = re.sub(r"^\d+년 ", "", x["주"])
                줄.append(f'<li>{"<b>" + e(d["이름"]) + "</b>: " if 이름도 else ""}{e(x["g"] or x["gm"])} <small><a href="{e(x["원"])}">{e(x["a"])}의 답, {e(때)}</a></small></li>')
    return "".join(줄)


def 물음쪽(키, 이름):
    """받을 분께 물어보는 쪽(보낼 물건 고르기 · 받을 분 화면 · 보낼 답). 카톡 미리보기는 주소의 # 뒤를 모르므로 제목과 그림에 물건 이름과 값을 넣지 않는다."""
    return 껍데기(f"ask/{짧은키(키)}/", f"{이름}, 싫은 것만 눌러 주세요", f"{이름} 단점만 모았어요. 물건 이름과 값은 일부러 가렸어요.",
                f'<div id="app"><article class="sheet static"><h1>{e(이름)} 중에서 싫은 것만 눌러 주세요</h1><p class="lead">AI가 추천하면서 붙인 단점이에요. 물건 이름과 값은 일부러 가렸어요. 누르는 화면은 자바스크립트를 켜야 열려요. 말마다 붙은 「…의 답」을 누르면 GenRank.com 원문이 열리고 물건 이름이 보여요.</p><ul>{가린목록(키)}</ul></article></div>\n{자료칸(키)}', f"og/ask-{짧은키(키)}.png", 2, 출처=물음출처(키, True))


def 답쪽(키, 이름):
    """받을 분의 답이 열리는 쪽."""
    return 껍데기(f"answer/{짧은키(키)}/", f"{이름}, 답이 왔어요", f"{이름} 가운데 어떤 말에 싫다고 했는지 보여 드려요.",
                f'<div id="app"><article class="sheet static"><h1>{e(이름)}, 받은 답</h1><p class="lead">받은 답은 주소 끝에 담겨 있어서 자바스크립트를 켜야 보여요. 여쭤볼 때 쓰는 단점은 아래와 같아요.</p><ul>{가린목록(키, True)}</ul></article></div>\n{자료칸(키)}', f"og/answer-{짧은키(키)}.png", 2, 출처=물음출처(키, False))


# 싫은 단점으로 찾기: 주소, 제목, 첫 화면 말, 문장에서 찾을 말, 뜻이 달라 빼는 물건
갈래 = [
    ("price", "비싸다", "비싼 것", r"비싸|비싼|비쌉|고가의|고가\.|단가가 높|가격[^.]{0,22}(높|부담|올라)|가격[^.]{0,34}높은 편|높은 가격|가격[^.]{0,6}(중고가|상승)|\d만 원(이라|으로 확)|최고가|비용[^.]{0,8}(높|부담)|비용[^.]{0,16}높습니다|예산 부담", {"보코 해바라기 샤워수전", "쿠쿠 제로100 얼음정수기"}),
    ("heavy", "무겁다", "무거운 것", r"무겁|무거운|무거워|무게|묵직|\dkg", {"오디오테크니카 AT-LP60X", "캠프파이어 메쉬 화로대", "레노버 A100 올인원", "디클 일체형 PC 27형", "레노버 탭 원 8.7", "비비고 깍두기",
        "풀무원 톡톡 깍두기", "까사마루 멀티 2단 행거", "에비앙", "평창수", "드림카카오 82%", "베이비뵨 미니", "코지마 아르코", "맥북 에어", "데카트론", "에르고베이비 엠브레이스"}),
    ("cleaning", "씻고 관리하기 번거롭다", "씻고 관리하기 번거로운 것", r"세척|설거지|물기를|시즈닝|드라이클리닝|물세탁|미생물·필터 관리|주기적으로|양액", {"플랙커스 마이크로민트", "스마트베이스 디럭스 프레임"}),
    ("noise", "소리가 난다", "소리가 나는 것", r"소음|소리가 날", {"샥즈 오픈런 프로 2", "에어팟 4 노이즈 캔슬링", "QCY 멜로버즈 프로 플러스"}),
    ("bulky", "자리를 차지한다", "자리를 차지하는 것", r"부피|공간을 더 차지|크기가 부담|본체 크기|본체가 커|팬 크기가 커|설치 폭|꽤 크게", {"베이비브레짜", "갤럭시 Z 폴드8"}),
    ("battery", "배터리가 아쉽다", "배터리가 아쉬운 것", r"배터리", {"샤카웨어", "JBL Charge 6"}),
    ("extra", "돈이 더 든다", "사고 나서 돈이 더 드는 것", r"별매|별도[^.]{0,14}(구매|비용|허브|설치비|시 )|설치비[^.]{0,6}별도|허브가|브리지가|필름|캡슐이|전용 캡슐|추가 구매|전용 용지|일회용|유지비|펜을 별도로|배송비", {"몬세라믹 해바라기"}),
]
상표 = [("lg", "LG", ("LG",)), ("samsung", "삼성", ("삼성", "갤럭시")), ("dyson", "다이슨", ("다이슨",)), ("apple", "애플", ("애플", "아이패드", "맥북", "에어팟")),
      ("lenovo", "레노버", ("레노버", "씽크패드")), ("braun", "브라운", ("브라운",)), ("philips", "필립스", ("필립스",)), ("coway", "코웨이", ("코웨이",))]


def 줄들(골라):
    """골라(q, w, g)가 참인 단점만 물건별로 모아 한 줄씩. 두 질문에 나온 같은 물건은 한 줄로 합친다. 이름은 가리지 않는다."""
    모, 개, 문 = {}, 0, []
    for q in 자료:
        for w in q["물건"]:
            말 = [x for x in (골라(q, w, g) for g in w["단점"]) if x]
            if 말:
                개 += len(말)
                문 += [보임(x) for x in 말]
                모.setdefault(w["이름"], [분야(q)]).append("".join(f'<blockquote><p class="say">{e(보임(x))}</p><footer><a href="{원(q)}">{e(곳날(x, q))}</a></footer></blockquote>' for x in 말)
                    + f'<p class="count"><a href="../../q/{짧은(q)}/">「{e(주제(q["질문"]))}」의 다른 물건과 견주기</a></p>')
    한줄 = lambda k, v: f'<li class="item small"><p class="name">{e(k)}</p>{"".join(v[1:])}</li>'
    묶 = {}
    for k, v in 모.items():
        묶.setdefault(v[0], []).append(한줄(k, v))
    순 = [n for _, n in 분야말 if n in 묶]
    if len(모) < 8 or len(순) < 2:  # 적으면 한 줄로 그냥 보인다
        return len(모), 개, f'<ol class="items">{"".join(한줄(k, v) for k, v in 모.items())}</ol>', 문
    건너 = '<nav class="jump" aria-label="분야">' + "".join(f'<a href="#c{i}">{n} <span>{len(묶[n])}</span></a>' for i, n in enumerate(순)) + "</nav>"
    몸 = "".join(f'<section id="c{i}"><h2>{n} <small>{len(묶[n])}가지</small></h2><ol class="items">{"".join(묶[n])}</ol></section>' for i, n in enumerate(순))
    return len(모), 개, 건너 + 몸, 문


def 갈래고르기(p, 뺄):
    return lambda q, w, g: None if w["이름"] in 뺄 else next((x for x in g if re.search(p, x["문장"])), None)


def 대표(문):
    """공유 그림에 크게 넣을 문장: 한눈에 읽히는 길이(38자)에 가장 가까운 것."""
    return min(문, key=lambda t: abs(len(t) - 38))


@functools.lru_cache
def 모음():
    """단점으로 찾는 쪽, 브랜드 쪽, 한 곳만 말한 단점 쪽, 분야 쪽. (종류, 주소, 이름, 개수와 단위, html, 공유 그림에 넣을 (작은 글, 큰 글))"""
    쪽 = []
    for 주소, 말, 이름, p, 뺄 in 갈래:
        n, _, 줄, 문 = 줄들(갈래고르기(p, 뺄))
        if n < 3:
            continue
        쪽.append(("con", f"con/{주소}/", 이름, f"{n}가지", 껍데기(f"con/{주소}/", f"AI가 추천하면서 {말}고 적은 물건 {n}가지 | 다만,", f"AI가 추천하면서 {말}고 적은 물건 {n}가지를 원문 그대로 모았습니다.",
            f'<article class="sheet"><h1>AI가 추천하면서 {말}고 적은 물건 {n}가지</h1><p class="lead">사려는 물건이 아래에 있는지 먼저 보세요. 여기에 없다고 그 단점이 없는 것은 아닙니다. AI의 답에서 찾은 것만 실었습니다.</p>{줄}</article>', f"og/con-{주소}.png", 2),
            (f"AI가 {말}고 적은 물건 {n}가지", 대표(문))))
    for 주소, 이름, 앞 in 상표:
        물, n, 줄, 문 = 줄들(lambda q, w, g: g[0] if w["이름"].startswith(앞) else None)
        if 물 < 3:
            continue
        쪽.append(("brand", f"brand/{주소}/", 이름, f"{n}개", 껍데기(f"brand/{주소}/", f"{이름} 살 때 알아둘 단점 {n}개 | 다만,", f"AI가 {이름} 제품을 추천하면서 작게 붙인 단점 {n}개를 원문 그대로 모았습니다.",
            f'<article class="sheet"><h1>AI가 {이름} 제품에 작게 붙인 단점 {n}개</h1><p class="lead">다른 브랜드보다 단점이 많다는 뜻이 아닙니다. AI가 추천한 물건에 붙인 말을 모았습니다.</p>{줄}</article>', f"og/brand-{주소}.png", 2),
            (f"AI가 {이름} 제품에 붙인 단점 {n}개", 대표(문))))
    # 분야 쪽: 그 분야의 질문마다 단점 한 줄을 이름을 가린 채 먼저 보여 준다
    for 키, 이름 in 분야말:
        v = [q for q in 자료 if 분야(q) == 이름]
        if len(v) < 2:
            continue
        주소, 줄, 문 = 키 or "etc", "", []
        for q in v:
            w, x = min(((짝[0][1], g[0]) for _, 짝 in 고를것([q]) for g in 짝[0][2]), key=lambda z: abs(len(z[1]["문장"]) - 38))
            문.append(보임(x))
            줄 += (f'<li class="item small"><p class="name"><a href="../../q/{짧은(q)}/">{e(주제(q["질문"]))}</a></p><blockquote><p class="say">{가림(보임(x), w, q)}</p><footer><a href="{원(q)}">{e(곳날(x, q))}</a></footer></blockquote>'
                  f'<p class="count">물건 {len(고를것([q]))}가지, 단점 {sum(len(짝[0][2]) for _, 짝 in 고를것([q]))}개. <a href="../../q/{짧은(q)}/">싫은 단점을 빼면 남은 이름이 나옵니다</a></p></li>')
        단 = sum(len(w["단점"]) for q in v for w in q["물건"])
        쪽.append(("cat", f"cat/{주소}/", 이름, f"{len(v)}", 껍데기(f"cat/{주소}/", f"{이름} 살 때 AI가 붙인 단점: 질문 {len(v)}개 | 다만,", f"{이름} 질문 {len(v)}개에서 AI가 추천하면서 작게 붙인 단점 {단}개를 원문 그대로 모았습니다. 이름을 가린 채 단점만 보고 골라 보세요.",
            f'<article class="sheet play"><h1>{이름}, 단점부터 보고 고르기</h1><p class="lead">질문 {len(v)}개에서 AI가 추천하면서 붙인 단점 {단}개가 있습니다. 질문마다 한 줄씩 먼저 보여 드립니다. <span class="if-js">이름은 가렸습니다.</span></p><ol class="items">{줄}</ol></article>', f"og/cat-{주소}.png", 2),
            (f"{이름}, AI가 추천하면서 붙인 단점 {단}개", 대표(문))))
    # 두 곳 이상이 말했는데 단점은 한 곳만 적었고, 다른 답을 넓은 잣대로 다시 읽어도 걸리는 말이 하나도 없던 물건(한곳만)
    # 2026-12-26: 네 곳 이상으로 거르던 것을 풀었다. 넓은 잣대로 다시 읽으니 네 곳 이상에서는 둘만 남았다
    곳 = lambda w: {x["AI"] for g in w["단점"] for x in g}
    고른 = sorted(((q, w) for q in 자료 for w in q["물건"] if 한곳만(q, w)), key=lambda v: -len(v[1]["말한AI"]))
    줄 = "".join(f'<li class="item small"><p class="name">{e(w["이름"])}</p><p class="count">{주글(센주(q, w))}에 AI {몇곳(len(w["말한AI"]))} 말했습니다. 단점은 {e(곳이름(w["단점"][0][0]["AI"]))}의 답에서만 찾았습니다.</p><blockquote><p class="say">{e(보임(w["단점"][0][0]))}</p>'
                 f'<footer><a href="{원(q)}">{e(곳날(w["단점"][0][0], q))}</a></footer></blockquote><p class="count"><a href="../q/{짧은(q)}/">「{e(주제(q["질문"]))}」의 다른 물건과 견주기</a></p></li>' for q, w in 고른)
    if 고른:
        쪽.append(("only", "only/", "단점을 한 곳에서만 찾은 물건", f"{len(고른)}가지", 껍데기("only/", f"다시 읽은 답에서 단점을 한 곳에서만 찾은 물건 {len(고른)}가지 | 다만,", f"AI 두 곳 이상의 답에 나왔고, 그 답을 모두 다시 읽어도 단점은 한 곳에서만 찾은 물건 {len(고른)}가지. 그 한 문장을 모았습니다.",
            f'<article class="sheet"><h1>다시 읽은 답에서 단점을 한 곳에서만 찾은 물건 {len(고른)}가지</h1><p class="lead">AI 두 곳 이상의 답에 나왔는데, 단점은 한 곳의 답에서만 찾은 물건입니다. 그 물건 이름이 나온 다른 답을 다시 읽어, 걸리거나 헷갈린 물건은 뺐습니다. 그래서 실제로는 이보다 많을 수 있습니다. <a href="../about/#only">확인한 방법</a></p><ol class="items">{줄}</ol></article>', "og/only.png", 1),
            (f"다시 읽은 답에서 단점을 한 곳에서만 찾은 물건 {len(고른)}가지", 대표([보임(w["단점"][0][0]) for _, w in 고른]))))
    else:  # 다 읽은 지 4주가 지나면 다시 읽기 전까지 비운다. 그래도 주소는 남긴다(공유된 주소가 404가 되지 않게). 첫 화면에서는 잇지 않는다
        쪽.append(("only0", "only/", "단점을 한 곳에서만 찾은 물건", "", 껍데기("only/", "다시 읽은 답에서 단점을 한 곳에서만 찾은 물건 | 다만,", "새 주 답을 받아 다시 읽는 중입니다. 그 물건 이름이 나온 다른 답을 다시 읽어 확인한 물건만 싣습니다.",
            '<article class="sheet"><h1>다시 읽은 답에서 단점을 한 곳에서만 찾은 물건</h1><p class="lead">새 주 답을 받아 다시 읽는 중입니다. 그 물건 이름이 나온 다른 답을 다시 읽어, 걸리는 말이 없는 물건만 여기에 싣습니다. 읽기 전에는 비워 둡니다. <a href="../about/#only">확인하는 방법</a></p><p class="other"><a href="../">물건 고르러 가기</a></p></article>', "og/only.png", 1),
            ("다시 읽은 답에서 단점을 한 곳에서만 찾은 물건", "새 주 답을 다시 읽는 중입니다")))
    return 쪽


@functools.lru_cache
def 첫고름():
    """첫 화면에 보일 (질문, 물건, 문장). 고른 문장이 자료에서 내려가도 빌드가 멈추지 않게, 없으면 「다만」으로 시작하는 다른 문장을 쓴다."""
    모두 = [(q, w, x) for q in 자료 for w in q["물건"] for g in w["단점"] for x in g]
    return (next((v for v in 모두 if 첫물건 in v[1]["이름"] and 첫단점 in v[2]["문장"]), None)
            or next((v for v in 모두 if v[2]["문장"].startswith("다만") and 25 < len(v[2]["문장"]) < 60 and not v[2].get("뒤")), 모두[0]))


def 읽음(q, w):
    """이 물건 이름이 나온 답을 전부 읽은 주(data 의 「확인주」)가 몇 곳이 말했는지 센 주와 같은가. 읽은 주의 일이라 새 주 답이 와도 참이고, 화면에는 그 주를 함께 적는다."""
    return w.get("확인주") == 센주(q, w)


def 다른곳단점(w):
    """화면에 실은 곳 말고, 이 물건의 아쉬운 점을 적었지만 싣지 않은 곳의 이름."""
    실 = {x["AI"] for g in w["단점"] for x in g}
    return list(dict.fromkeys(곳이름(x["AI"]) for x in w.get("안실음", []) if x["AI"] not in 실))


def 한곳만(q, w):
    """물건 이름을 들어 「단점은 한 곳의 답에서만 찾았다」고 말해도 되는가. 다른 답을 다 읽었고, 실은 곳이 하나이고, 싣지 않은 다른 곳의 아쉬운 점도 없을 때만."""
    return 읽음(q, w) and len(w["말한AI"]) > 1 and len({x["AI"] for g in w["단점"] for x in g}) == 1 and not 다른곳단점(w)


def 몇곳(n, 토="이"):
    return f"여섯 곳 모두{'가' if 토 == '이' else 토}" if n == 6 else f"여섯 곳 중 {n}곳{토}"


# 2026-12-26: 메이커스 마크가 나온 네 답(Gemini · GPT · 구글 AI 개요 · 네이버 AI 브리핑)을 두 번 따로 읽음. 아쉬운 말은 Gemini의 한 문장뿐이고 GPT는 오히려 먼저 권함.
# 앞서 골랐던 쉐프윈은 GPT가 다른 물건을 먼저 권하고 종류 전체에 주의를 이어 붙여서 내렸다. 예를 바꿀 때는 그 물건 이름이 나온 답을 끝까지 읽는다(끝의 「하나만 고르라면」까지)
첫예 = ("맛있는 버번 위스키 추천해 줘", "메이커스 마크")


def 한곳예():
    """첫 화면 숫자 바로 아래에 붙일 실제 예 하나. 자동으로 고르지 않는다: 그 물건 이름이 나온 답을 전부 읽어 정한 물건(첫예)만 쓰고,
    읽은 지 4주가 지났거나 조건이 깨지면 예를 싣지 않는다."""
    뽑 = [(q, w) for q in 자료 for w in q["물건"] if (q["질문"], w["이름"]) == 첫예 and 한곳만(q, w) and len(w["단점"]) == 1]
    if not 뽑:
        return ""
    q, w = 뽑[0]
    x = w["단점"][0][0]
    return (f'<blockquote class="eg"><p><a href="q/{짧은(q)}/">{e(w["이름"])}</a> 「{e(보임(x))}」</p>'
            f'<footer>{주글(센주(q, w))}에 AI {몇곳(len(w["말한AI"]), "의")} 답에 나왔는데, 단점은 {e(곳이름(x["AI"]))}의 답에서만 찾았습니다. <a href="{원(q)}">GenRank.com 원문</a></footer></blockquote>')


def 셈줄():
    """두 곳 이상의 답에 나온 물건의 단점을 셈에 넣은 것과 뺀 것으로 가른다: {"한곳": [(질문, 물건, 단점)…], "여러곳": …, "돌려": …}. 첫 화면의 수와 세는 법을 함께 쓴다."""
    모 = {"한곳": [], "여러곳": [], "돌려": []}
    for q in 자료:
        for w in q["물건"]:
            if len(w["말한AI"]) > 1:
                for g in w["단점"]:
                    모["여러곳" if len(g) > 1 else "돌려" if g[0].get("돌려") else "한곳"].append((q, w, g))
    return 모


def 셈쪽():
    """첫 화면의 수가 어느 물건의 어느 문장을 센 것인지 하나씩 보이는 쪽."""
    _, 물, 단, 여럿, 하나 = 셈()
    모, 문장 = 셈줄(), sum(len(g) for q in 자료 for w in q["물건"] for g in w["단점"])

    def 목록(줄, 까닭):
        나 = ""
        for _, 이름 in 분야말:
            v = [z for z in 줄 if 분야(z[0]) == 이름]
            if v:
                나 += f"<h3>{이름} <small>{len(v)}개</small></h3><ul class=\"cnt\">" + "".join(
                    f'<li><strong>{e(w["이름"])}</strong> 「{e(보임(g[0]))}」 <small><a href="{원(q)}">{e(곳날(g[0], q))}</a> · 이 물건은 {몇곳(len(w["말한AI"]), "의")} 답에 나옴{까닭(q, g)}</small></li>' for q, w, g in v) + "</ul>"
        return 나

    또 = lambda q, g: " · " + ", ".join(f'<a href="{원(q)}">{e(곳이름(x["AI"]))}</a>도 적음 「{e(보임(x))}」' for x in g[1:])
    돌 = lambda q, g: " · " + ", ".join(dict.fromkeys(e(곳이름(k)) for k in g[0]["돌려"])) + "의 답에도 비슷한 뜻의 말이 있음"
    return 껍데기("count/", f"단점 {여럿}개 가운데 {하나}개, 이렇게 셌습니다 | 다만,", f"AI 두 곳 이상의 답에 나온 물건의 단점 {여럿}개를 하나씩 적고, 한 곳에서만 찾은 {하나}개와 셈에서 뺀 {여럿 - 하나}개를 갈랐습니다.", f"""<article class="sheet"><h1>한 곳의 답에서만 찾은 단점 {하나}개</h1>
<p class="lead">AI 여섯 곳 가운데 두 곳 이상이 말한 물건인데, 여기 실은 문장으로 보면 한 곳만 적은 단점입니다. 다른 곳이 비슷한 말을 했는데 저희가 못 묶은 것이 섞여 있을 수 있습니다.</p>
<dl class="nums"><dt>{단}개</dt><dd>여기 실은 단점 전부(물건 {물}가지). 같은 뜻의 문장은 한 단점으로 묶었습니다.</dd>
<dt>{문장}개</dt><dd>그 단점들에 실은 문장 수. 한 단점을 여러 AI가 말했으면 문장도 여럿입니다.</dd>
<dt>{여럿}개</dt><dd>{단}개 가운데 두 곳 이상의 답에 나온 물건의 단점. 한 곳만 말한 물건의 단점 {단 - 여럿}개는 견줄 답이 없어 뺐습니다.</dd>
<dt>{하나}개</dt><dd>{여럿}개 가운데 한 곳의 문장만 있는 단점. 다른 곳도 적은 {len(모["여러곳"])}개와 비슷한 뜻을 돌려 말한 {len(모["돌려"])}개는 뺐습니다.</dd></dl>
<nav class="jump" aria-label="목록"><a href="#one">셈에 넣은 것 <span>{하나}</span></a><a href="#many">다른 곳도 적어 뺀 것 <span>{len(모["여러곳"])}</span></a><a href="#near">비슷한 말이 있어 뺀 것 <span>{len(모["돌려"])}</span></a></nav>
<section id="one"><h2>셈에 넣은 것 <small>{하나}개</small></h2>{목록(모["한곳"], lambda q, g: "")}</section>
<section id="many"><h2>다른 곳도 적어 뺀 것 <small>{len(모["여러곳"])}개</small></h2>{목록(모["여러곳"], 또)}</section>
<section id="near"><h2>비슷한 말이 있어 뺀 것 <small>{len(모["돌려"])}개</small></h2>{목록(모["돌려"], 돌)}</section>
<p class="src">{받은주()} <a href="../about/">문장을 고른 방법</a></p></article>""", "og/count.png", 1)


def 받은주():
    """셈에 든 문장을 받은 주. 갱신 뒤 지난주 문장이 섞이면 한 주로 적지 않는다."""
    주 = sorted({x.get("주", q["주"]) for q in 자료 for w in q["물건"] for g in w["단점"] for x in g})
    return f"{날(주[-1])} 주에 받은 답입니다." if len(주) == 1 else f"{날(주[0])} 주부터 {날(주[-1])} 주까지 받은 답입니다."


def 셈():
    단, 모 = [g for q in 자료 for w in q["물건"] for g in w["단점"]], 셈줄()
    return len(자료), len({w["이름"] for q in 자료 for w in q["물건"]}), len(단), sum(map(len, 모.values())), len(모["한곳"])  # 다른 곳이 같은 뜻을 돌려 말한 단점(돌려)은 「한 곳만」에 세지 않는다


def 첫쪽(시안="B"):
    _, 물, 단, 여럿, 하나 = 셈()
    h, hw, 말 = 첫고름()
    # 앞에 흐리게 보이는 추천 말도, 크게 보이는 단점도 원문 그대로다. 추천 말이 자료에 없으면 우리 말로 적고 AI의 말처럼 보이지 않게 한다
    앞말 = 말.get("추천") or "추천하는 까닭은 앞에 길게 적혀 있었습니다."
    다만 = 보임(말)
    묶 = {n: [] for _, n in 분야말}
    for q in 자료:
        묶[분야(q)].append(q)
    분야쪽 = {말: 주소 for 종, 주소, 말, *_ in 모음() if 종 == "cat"}
    찾을말 = lambda qs: e(" ".join([q["질문"] for q in qs] + [w["이름"] for q in qs for w in q["물건"]]))
    딴 = lambda k: f' data-a="{e(",".join(다른이름["이름"][k]))}"' if k in 다른이름["이름"] else ""
    합친 = [(키, 이름, qs) for 키, 이름, qs in 종류들() if len(qs) > 1]
    합목 = ('<section id="cm"><h2>여러 질문을 합쳐 한 번에 고르기</h2><ul>' + "".join(
        f'<li data-c="{키}" data-t="{e(이름)}"{딴(키)} data-n="{len(고를것(qs))}" data-k="{찾을말(qs)}"><a href="pick/{키}/">{e(이름)} <small>{len(고를것(qs))}개</small></a></li>' for 키, 이름, qs in 합친) + "</ul></section>") if 합친 else ""
    갈래표 = lambda q: f' data-c="{짧은(q)}" data-t="{갈래이름["q/" + 짧은(q)]}"' if "q/" + 짧은(q) in 갈래이름 else ""
    목 = "".join(f'<section id="c{i}"><h2>' + (f'<a href="{분야쪽[n]}">{n}</a>' if n in 분야쪽 else n) + '</h2><ul>' + "".join(
        f'<li{갈래표(q)}{딴(짧은(q))} data-n="{len(고를것([q]))}" data-k="{찾을말([q])}"><a href="q/{짧은(q)}/">{e(주제(q["질문"]))}</a></li>' for q in v) + "</ul></section>" for i, (n, v) in enumerate(묶.items()) if v)
    # 맨 앞: 무엇을 살 건가요 → 누가 쓸 건가요. 모두 링크라 자바스크립트 없이도 고르는 화면까지 간다
    갈래들 = []
    for 키, 이름 in 물을갈래():
        d = 고름자료(키)
        보낼 = [i for i, w in enumerate(d["물건"]) if any(not x["숨"] for x in w["단점"])]
        갈래들.append({"k": 짧은키(키), "길": 키, "이름": 이름, "n": len(d["물건"]), "v": d["v"], "선물": d["선물"], "부모": d["부모"], "보": 보낼, "그림": 물건그림(이름),
                    "예": [d["물건"][i]["단점"][0]["g"] or d["물건"][i]["단점"][0]["gm"] for i in range(len(d["물건"])) if not d["물건"][i]["단점"][0]["숨"]][:3]})
        if len(갈래들) == 1:
            예단 = [d["물건"][i]["단점"][0] for i in range(len(d["물건"])) if not d["물건"][i]["단점"][0]["숨"]][:3]
    첫 = 갈래들[0]
    표 = lambda n: f'<span class="ticket">{n}<small>번</small></span>'
    줄 = lambda 이름, 말, 주소: f'<a class="row" href="{주소}"><b>{이름}</b><span>{말} {화살}</span></a>'
    머리 = f"""<div class="home"><div class="mast"><header class="top">{로고}<a class="sub" id="help" href="about/">고르는 법 <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 1 1 5 2c-1 1-2 1-2 3m0 3h.01"/></svg></a></header>
<div class="intro"><h1>싫은 것만 빼면<br><span>살 물건이 남아요.</span></h1>
<p>AI가 추천 끝에 작게 붙인 단점만 모았어요.<br>이름은 가려 두었으니 싫은 것만 누르세요.</p>
<ul class="sample">{"".join(f'<li{" class=gone" if i == 1 else ""}>{표(i + 1)}<span>{e(t)}</span></li>' for i, t in enumerate(첫["예"]))}</ul><p class="sampleNote">2번 말이 싫으면 2번만 빠져요.<br>{보기출처(예단)}</p></div></div>
<div class="start"><div id="past"></div><h2>무엇을 살 건가요?</h2>
<div class="tabs" id="tabs" role="group" aria-label="살 물건">{"".join(f'<a href="{z["길"]}/"{" class=on" if not i else ""}>{z["그림"]}{e(z["이름"])}</a>' for i, z in enumerate(갈래들[:3]))}<a href="#all">{물건그림("전체")}전체 보기</a></div>
<div class="find" hidden><input id="f" type="search" enterkeyhint="search" aria-label="사려는 물건 직접 적기" placeholder="직접 적기 (예: 전기그릴, 유모차)" autocomplete="off"></div>
<div id="hits" role="status" hidden></div>
<h2>누가 쓸 건가요?</h2><p class="sub who">선물이면 이름과 값을 가리고 받을 분께 물어봐 드려요.</p>
<div id="rows">{줄("내가", "직접 고르기", f'{첫["길"]}/')}{줄("엄마", "엄마께 물어보기", f'ask/{첫["k"]}/')}{줄("아빠", "아빠께 물어보기", f'ask/{첫["k"]}/')}{줄("다른 분", "이름 적고 물어보기", f'ask/{첫["k"]}/')}</div></div></div>
<script type="application/json" id="kinds">{json.dumps({"갈래": 갈래들, "전체": 물건그림("전체"), "묻는말": 다른이름["여럿이라_묻는_말"]}, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>"""
    # 단점이 어디서 온 말인지는 고르는 단추 아래에서 예 하나로 보인다. 이 예의 말은 모두 data/quotes.json 에서 온다
    예 = f"""<section class="ex"><h2>단점은 어디서 오나요?</h2>
<p class="q">AI에게 물건을 추천받으면 칭찬이 길게 나오고, 단점은 끝에 작게 붙습니다. 그 단점만 모았습니다. 「{e(h["질문"])}」라고 물었을 때 {e(곳이름(말["AI"]))}의 답이 그랬습니다.</p>
<p class="fade">{e(hw["이름"])}. {e(앞말)}</p><p class="but">{e(다만)}</p>
<p class="from">{e(곳날(말, h))}. <a href="{원(h)}">GenRank.com에서 원문 보기</a></p></section>"""
    건너 = '<nav class="jump" aria-label="분야">' + "".join(f'<a href="#c{i}">{n}</a>' for i, (n, v) in enumerate(묶.items()) if v) + "</nav>"
    고리 = lambda 갈: "".join(f'<a href="{주소}">{e(말)} <span>{n}</span></a>' for 종, 주소, 말, n, *_ in 모음() if 종 == 갈)
    찾는 = f'''<div class="by"><h2>이 단점만은 싫다면</h2><p>{고리("con")}</p><h2>브랜드로 보기 <small>(단점 수)</small></h2><p>{고리("brand")}</p></div>'''
    확인수 = next((n for 종, _, _, n, *_ in 모음() if 종 == "only"), "")
    확인말 = f'<p>그 물건 이름이 나온 답을 전부 다시 읽었을 때도 단점을 한 곳에서만 찾은 물건은 {확인수}입니다. <a href="only/">{확인수} 모아 보기</a></p>' if 확인수 else ""
    # 갈래마다 그 단점이 붙은 물건이 모두 몇 가지인지(「내가 싫다고 한 것」 칸이 숫자를 그대로 적는다)
    갈수 = " ".join(f'{주소.split("/")[1]}={re.sub(r"[^0-9]", "", n)}' for 종, 주소, _, n, *_ in 모음() if 종 == "con")
    몸 = f"""{머리}
<div class="below"><section class="mine" id="mine" hidden><h2>내 각서</h2><ul></ul><p class="hint">남은 날은 인터넷으로 산 물건의 보통 기한(받은 날부터 7일)으로 셌습니다.</p></section>
<section class="mine" id="nope" hidden data-con="{갈수}"><h2>내가 싫다고 한 것</h2><ul></ul><p class="kinds"></p><p class="hint">이 기기에만 남아 있습니다. 어디로도 보내지 않습니다. 다른 물건을 고를 때 같은 종류의 단점이 나오면 알려 드립니다.</p><button type="button" class="redo">기억 지우기</button></section>
<section class="ex next"><h2>물건이 남으면</h2><ol><li><b>가격 찾아보기</b> 남은 물건마다 붙어 있습니다. 누르면 구글 검색이 새 창으로 열립니다.</li><li><b>각서 쓰기</b> 내가 쓸 물건이면 단점을 알고 산다고 서명해 그림으로 남깁니다.</li><li><b>달력에 넣기</b> 각서에 받는 날을 적으면, 반품 기한이 이틀 남는 날에 다시 보게 해 드립니다.</li></ol></section>
{예}
<div class="all" id="all"><h2 class="allh">다른 물건도 있습니다</h2>{건너}{찾는}{합목}{목}</div>
<section class="fact"><p class="big">AI 두 곳 이상의 답에 나온 물건의 단점 {여럿:,}개 가운데 <strong><a href="count/">{하나:,}개</a>는 한 곳의 답에서만</strong> 찾았습니다.</p>
<p><a href="count/">{하나:,}개에 넣은 문장과 뺀 문장 모두 보기</a></p>
<p>여기 실은 문장으로 센 수입니다. 다른 곳이 비슷한 말을 했지만 싣지 않은 것도 섞여 있습니다.</p>
{한곳예()}{확인말}
<p class="note">여기 실은 것은 물건 {물:,}가지의 단점 {단:,}개입니다. 위의 {여럿:,}개는 그 가운데 AI 여섯 곳 중 두 곳 이상이 말한 물건의 단점입니다. {받은주()} <a href="about/">세는 방법</a>. 출처: <a href="https://www.genrank.com">GenRank.com</a></p></section></div>"""
    return 껍데기("", "다만, | AI 추천에 작게 붙은 단점만 보고 물건 고르기", f"결제하기 전에 여는 곳. AI의 추천 답에 나온 물건 {물:,}가지의 단점을 모았습니다. 고를 때는 짧게 풀어 쓰고, 결과에서 원문을 보여 드립니다. 싫은 단점만 빼면 남은 물건의 이름이 나옵니다. 선물이면 이름과 값을 가리고 받을 분께 물어볼 수 있습니다.", 몸, 머리칸="", 몸꼴="front")


def 각서쪽():
    return 껍데기("memo/", "그 단점, 써 보니 어떤가요? | 다만,", "사기 전에 알았던 단점을 써 본 뒤 다시 봅니다. 못 참겠으면 반품 기한 안에 보낼 말을 만들어 드립니다.",
                '<article class="sheet" id="memo"><h1>그 단점, 써 보니 어떤가요?</h1><p id="memo-state" role="status">각서를 여는 중입니다. 몇 초가 지나도 그대로면 화면을 새로 고쳐 주세요.</p><div id="memo-body"></div><noscript><p>이 페이지는 자바스크립트를 켜야 열립니다.</p></noscript></article>', "og/memo.png", 1)


def 안내줄():
    return "".join(f"<li>{e(k)}: 「{e(v)}」</li>" for k, v in ((k, v.replace("{주}", re.sub(r"^\d+년 ", "", 날(max(q["주"] for q in 자료))))) for k, v in 알림말.items()) if k != "다시 받는 단추")


def 방법쪽():
    수, 물, 단, *_ = 셈()
    return 껍데기("about/", "단점을 모은 방법 | 다만,", "AI 여섯 곳의 추천 답에서 단점 문장을 고르고 확인한 방법, 싣지 않은 것, 반품 기한의 근거.", f"""<article class="sheet prose"><h1>문장을 고른 방법</h1>
<p>GenRank.com은 AI 여섯 곳에 매주 같은 질문을 하고 답을 남깁니다. 그중 물건을 묻는 질문 750개의 답을 읽어, 추천 뒤에 붙은 단점을 찾았습니다.</p>
<h2>실은 것</h2><p>질문 {수:,}개, 물건 {물:,}가지, 단점 {단:,}개입니다. 프로그램이 후보를 찾고, 그 문장이 어느 물건을 두고 한 말인지는 앞뒤를 읽어 정했습니다. 읽는 일에는 AI(Claude)를 썼습니다. 실은 문장은 원문과 글자가 같은지 프로그램으로 한 번 더 맞춥니다. 문장은 고쳐 쓰지 않고 이어진 그대로 잘랐습니다. 앞이나 뒤를 줄인 곳에는 말줄임표를 붙였습니다. 「다만」, 「단점은」 같은 이음말만 뗀 곳에는 붙이지 않았고, 이음말을 그대로 둔 문장도 있습니다.{" 첫 화면에 흐리게 보이는 추천 말도 같은 답에서 그 문장 바로 앞에 있던 말입니다." if 첫고름()[2].get("추천") else ""}</p>
<p>「몇 곳이 이 물건을 말했다」는 그 물건 이름이나 모델 이름이 답에 나오는지로 셉니다. 같은 브랜드의 다른 모델만 말한 답은 세지 않습니다. 물건 이름이 브랜드뿐인 줄(브랜드를 묻는 질문)은 브랜드 이름으로 셉니다.</p>
<p>첫 화면의 「단점 몇 개는 한 곳의 답에서만 찾았다」는 단점 하나하나를 센 것이고, 여기 실은 문장을 기준으로 합니다. 같은 뜻이라고 본 문장은 한 단점으로 묶었습니다. 다른 AI가 같은 단점을 돌려 말했는데 묶지 못한 것이 있으면 숫자가 달라집니다.</p>
<p>센 것과 뺀 것은 <a href="../count/">하나씩 모두 적어 두었습니다</a>.</p>
<p id="only">물건 이름을 들어 「단점은 한 곳의 답에서만 찾았다」고 적은 자리는 한 번 더 확인했습니다. 그 물건 이름이 나온 그 주의 다른 답을 전부 읽어, 아쉬운 점으로 읽힐 말이 더 없는 물건에만 적습니다. 읽은 것은 Claude입니다. 판단이 갈린 물건에는 적지 않았습니다. 읽은 주를 함께 적어 4주 동안 두고, 그 안에 새 주 답을 다시 읽지 않으면 내립니다.</p>
<p>아쉬운 점으로 친 말은 이렇습니다. 그 물건의 나쁜 점을 적은 말. 다른 물건을 먼저 권하고 그 물건을 다음 차례로 둔 말. 「예산이 허락하는 선에서」처럼 값이 부담이라는 뜻이 담긴 말. 「종합 1위였지만, … 보장하진 않습니다」, 「따로 표시되지 않아, … 확인해 보세요」처럼 그 물건 곁에 붙인 단서. 그 물건을 권한 바로 뒤에 그 종류 전체를 두고 붙인 주의.</p>
<p>「아이폰을 쓴다면」처럼 누구에게 맞는지 적은 말, 「입문용」처럼 급을 적은 말, 규격과 값만 적은 말은 치지 않았습니다. 이 가름은 읽는 사람마다 다를 수 있습니다. 그래서 넓게 잡고 한 번 더 읽었고, 걸리거나 헷갈린다는 표시가 하나라도 붙은 물건에는 한 곳에서만 찾았다고 적지 않았습니다. 다른 답 끝의 구매 요령이 그 단점과 같은 내용이면(「아무리 비싼 칼도 식기세척기에 넣거나, … 금방 무뎌집니다」) 첫 화면의 셈에서도 뺐습니다. 다른 AI가 같은 점을 반대로 말한 물건에도 적지 않았습니다(한 곳은 「이동 중 사용보다는」, 다른 곳은 「휴대가 편해」).</p>
<h2 id="skip">읽었지만 싣지 않은 것</h2><p>다른 물건 이름이 있어야 뜻이 통하는 말(이름을 가리면 읽을 수 없습니다), 다른 물건을 권하면서 돌려 한 말, 그 물건이 속한 종류 전체나 여러 물건에 함께 붙인 말, 물건이 아니라 재고나 판매처 이야기인 말, 정보가 확인되지 않는다는 말은 싣지 않았습니다. 그런 말이 있는 물건에는 「단점은 한 곳의 답에서만 찾았다」고 적지 않고, 어느 AI의 답에 그런 말이 있는지 물건 아래에 밝힙니다. 같은 뜻을 돌려 말한 것이면 첫 화면의 「한 곳의 답에서만 찾았다」 셈에서도 뺍니다. 원문은 문장마다 달린 GenRank.com 링크에서 볼 수 있습니다.</p>
<h2>고르는 화면에서만 빼는 것</h2><p>「소음은 [이름]보다 높다」처럼 이름을 가리면 무엇과 견준 말인지 알 수 없는 문장은 고르는 화면에서 빼고, 이름이 열린 결과에서 보여 드립니다. 그런 문장만 있는 물건은 고르는 화면에 나오지 않습니다.</p>
<h2 id="easy">크게 보이는 짧은 말</h2><p>고르는 화면에서 크게 보이는 말은 저희가 쉽게 줄여 적은 것이고, 그 아래 작은 글씨가 AI가 한 말 그대로입니다. 줄인 말은 원문과 글자까지 같은 문장에만 붙습니다. 새 주에 문장이 바뀌면 줄인 말은 떨어지고 AI가 한 말만 보입니다.</p>
<h2 id="same">비슷한 말</h2><p>싫다고 한 것과 뜻이 같은 단점이 다른 물건에도 있으면 결과 화면에서 알려 주고, 뺄지는 고르는 사람이 정합니다. 뜻이 같은지는 Claude가 문장을 하나씩 읽고 묶었고, 다른 AI(Codex)가 다시 확인했습니다. 받는 분은 값을 못 보고 고르시므로, 받은 답에서는 값 이야기를 비슷한 말로 치지 않습니다.</p>
<h2 id="gift">받을 분께 물어볼 때 가리는 것</h2><p>받을 분 화면에는 물건 이름과 회사 이름, 물건 값을 가립니다. 전기료, 필터 값, 캡슐처럼 쓰면서 드는 돈은 받을 분도 알아야 하는 단점이라 그대로 보입니다. 값이나 회사 이름을 가리면 남는 말이 없는 물건은 묻지 않고, 받은 답 화면에 따로 보여 드립니다.</p>
<h2>뺀 것</h2><p>건강과 안전에 관한 주장, 회사를 비난하는 말, 「자료가 오래됐다」처럼 물건의 단점이 아닌 말은 싣지 않습니다. 어느 물건 이야기인지 분명하지 않은 문장도 뺐습니다.</p>
<h2>읽는 법</h2><p>단점 문장은 저희가 골라낸 것입니다. GenRank.com의 순위나 평가가 아닙니다.</p><p>AI가 한 말이라 틀릴 수 있습니다. 단점이 적은 물건이 더 좋은 물건이라는 뜻도 아닙니다. AI가 말하지 않은 단점이 더 있을 수 있습니다.</p>
<p>AI의 답은 매주 바뀝니다. 그래서 문장마다 AI가 답한 주를 적습니다. 이번 주 답에도 같은 문장이 있으면 날짜를 새로 적고, 없으면 지난 날짜 그대로 두었다가 4주가 지나면 내립니다. 지난주 문장은 지금 GenRank.com에서 안 보일 수 있습니다.</p>
<h2 id="update">새로 받는 때</h2><p>이 사이트는 여실 때마다 GenRank.com을 부르지 않습니다. 매주 월요일 오전 10시쯤 한 번 받은 답에서 골라 저장해 둔 단점을 보여 드립니다. 그래서 그쪽이 느리거나 멈춰 있어도 이 사이트는 열립니다.</p><p>받다가 실패하면 앞서 받은 것을 그대로 둡니다. 16일 넘게 새로 받지 못하면 모든 쪽 맨 위에 「새 주 자료를 아직 못 받았습니다」라고 적습니다. 찾으시는 물건이 없으면 없다고 적고, 「전체 보기」에서 고르시라고 안내합니다.</p>
<h2 id="empty">비었거나 느리거나 안 될 때</h2><p>화면에 이렇게 적어 알려 드립니다.</p><ul>{안내줄()}</ul><p>자료를 못 받았을 때는 「{e(알림말["다시 받는 단추"])}」 단추가 함께 나옵니다.</p>
<h2>반품 기한</h2><p>인터넷으로 산 물건은 보통 받은 날부터 7일 안에 반품(청약철회)을 말할 수 있습니다. 써서 가치가 크게 줄었거나 주문 제작한 물건처럼 안 되는 때도 있습니다. 그래도 판매자가 안 된다고 미리 알리지 않았다면 되는 때가 있으니, 포기하기 전에 조건을 확인하세요. <a href="https://www.easylaw.go.kr/CSP/csp1/lifeLawDetail/getLifeLawDetail.do?csmfldSeq=835&amp;itrfldNo=4&amp;itritmNo=1&amp;itrrlNo=2">찾기쉬운 생활법령정보에서 확인하기</a></p>
<p>받은 물건이 광고나 계약 내용과 다르면 기한이 더 깁니다. 받은 날부터 3개월 안이면서, 그 사실을 안 날이나 알 수 있었던 날부터 30일 안입니다. <a href="https://www.consumer.go.kr/user/bbs/consumer/380/940/bbsDataView/3594.do">소비자24의 해석 보기</a></p>
<h2>남기지 않는 것</h2><p>서명은 저장하는 그림에만 들어갑니다. 고른 물건과 단점은 이 기기의 브라우저에만 남습니다. 「공유하기」를 누르면 그때만 각서 그림을 고른 앱으로 보냅니다. <a href="../memo/">내 각서</a>에서 지울 수 있습니다. 싫다고 한 물건과 그 단점도 이 기기에만 기억해 두고, <a href="../">첫 화면</a>의 「기억 지우기」로 지웁니다. 「가격 찾아보기」를 누르면 그 물건 이름으로 구글 검색이 새 창에서 열립니다. 누르기 전에는 어디로도 보내지 않습니다. 받을 분께 물어볼 때 부르는 이름과 고른 답은 주소의 # 뒤에만 담깁니다. 이 부분은 서버로 가지 않고, 저희는 받지도 저장하지도 않습니다. 주소를 받은 사람은 그 이름을 볼 수 있습니다. 받은 답은 그 기기의 브라우저에 남고 첫 화면에서 지울 수 있습니다. 달력에 넣는 주소에는 질문과 물건 이름, 받는 날만 들어갑니다.</p></article>""", "og/about.png", 1)


@functools.lru_cache
def 글꼴(px, w=800):
    f = ImageFont.truetype(str(글꼴길), px)
    f.set_variation_by_axes([w])
    return f


def 그림(길, 작은, 큰):
    """공유했을 때 보이는 1200×630 그림."""
    im = Image.new("RGB", (1200, 630), "#e1f6ec")
    d = ImageDraw.Draw(im)
    for px in (88, 76, 66, 56, 48, 42):
        f, 줄, 지금 = 글꼴(px), [], ""
        for 말 in 큰.split(" "):
            붙 = (지금 + " " + 말).strip()
            if 지금 and d.textlength(붙, font=f) > 1060:
                줄.append(지금)
                지금 = 말
            else:
                지금 = 붙
        줄.append(지금)
        if len(줄) * px * 1.36 < 390:
            break
    d.text((70, 52), 작은, font=글꼴(34, 500), fill="#4b6662")
    y = 126
    for l in 줄:
        d.text((70, y), l, font=f, fill="#102e2b")
        y += int(px * 1.36)
    글 = 글꼴(56, 900)
    d.text((70, 528), "다만", font=글, fill="#005c4c")
    d.text((70 + d.textlength("다만", font=글), 528), ",", font=글, fill="#b63324")
    d.text((1130, 556), "출처: GenRank.com", font=글꼴(26, 500), fill="#4b6662", anchor="ra")
    길.parent.mkdir(parents=True, exist_ok=True)
    im.quantize(32).save(길, optimize=True)


def 쓰기(p, s):
    p = 밖 / p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf8", newline="\n")


def main():
    시안 = "A" if "--시안A" in sys.argv else "B"
    그림켬 = "--그림없이" not in sys.argv
    if 밖.exists():
        for p in 밖.iterdir():
            if p.name == "og" and not 그림켬:
                continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    쪽 = {"index.html": 첫쪽(시안), "memo/index.html": 각서쪽(), "about/index.html": 방법쪽(), "count/index.html": 셈쪽()}
    for q in 자료:
        쪽[f"q/{짧은(q)}/index.html"] = 질문쪽(q)
    for 키, 이름, qs in 종류들():  # 같은 종류의 질문이 둘 이상이면 합쳐 고르는 쪽을 따로 굽는다
        if len(qs) > 1:
            쪽[f"pick/{키}/index.html"] = 종류쪽(키, 이름, qs)
    for 키, 이름 in 물을갈래():
        쪽[f"ask/{짧은키(키)}/index.html"] = 물음쪽(키, 이름)
        쪽[f"answer/{짧은키(키)}/index.html"] = 답쪽(키, 이름)
    for _, 주소, _, _, h, _ in 모음():
        쪽[주소 + "index.html"] = h
    쪽["404.html"] = 껍데기("404.html", "없는 페이지입니다 | 다만,", "주소가 바뀌었거나 없는 페이지입니다.",
                        f'<article class="sheet"><h1>이 주소에는 페이지가 없습니다.</h1><p><a class="btn" href="{URL or "."}/">물건 고르러 가기</a></p></article>')
    for p, s in 쪽.items():
        쓰기(p, s)
    쓰기("data.json", json.dumps({짧은(q): 공개(q) for q in 자료}, ensure_ascii=False))
    (밖 / "assets").mkdir(exist_ok=True)
    for f in ("style.css", "app.js", "icon.svg"):
        shutil.copy(여기 / "src" / f, 밖 / "assets" / f)
    if 그림켬:
        그림(밖 / "og/home.png", "이름을 가리고 단점만 보고 고르기", "싫은 것만 빼면 살 물건이 남아요.")
        _, 물, 단, 여럿, 하나 = 셈()
        그림(밖 / "og/about.png", "단점을 모은 방법", f"AI 여섯 곳의 답에서 물건 {물}가지의 단점 {단}개를 원문 그대로 골랐습니다")
        그림(밖 / "og/count.png", "이렇게 셌습니다", f"단점 {여럿}개 가운데 {하나}개는 AI 한 곳의 답에서만 찾았습니다")
        그림(밖 / "og/memo.png", "단점을 알고 산다는 각서", "그 단점, 써 보니 어떤가요?")
        for 키, 이름, qs in 종류들():
            if len(qs) > 1:
                그림(밖 / f"og/pick-{키}.png", f"{이름} {len(고를것(qs))}개, 이름을 가리고 고르기", 대표([보임(g[0]) for _, 짝 in 고를것(qs) for _, _, 보일, _ in 짝 for g in 보일]))
        for 키, 이름 in 물을갈래():
            그림(밖 / f"og/ask-{짧은키(키)}.png", f"{이름} 보고 있어요", "이 중에 싫은 것만 눌러 주세요. 이름과 값은 일부러 가렸어요.")
            그림(밖 / f"og/answer-{짧은키(키)}.png", f"{이름}, 물어본 답", "답이 왔어요")
        for _, 주소, *_, (작은, 큰) in 모음():  # 단점·브랜드·분야 쪽도 제 문장으로 된 공유 그림을 갖는다
            그림(밖 / f"og/{주소.strip('/').replace('/', '-')}.png", 작은, 큰)
        for q in 자료:
            긴 = min((g[0] for w in q["물건"] for g in w["단점"]), key=lambda x: abs(len(x["문장"]) - 38))
            그림(밖 / f"og/{짧은(q)}.png", 주제(q["질문"]), 보임(긴))
    if URL:
        쓰기("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
            f"<url><loc>{URL}/{p.replace('index.html', '')}</loc><lastmod>{자료[0]['잰날']}</lastmod></url>" for p in 쪽 if p not in ("404.html", "memo/index.html") and not p.startswith(("ask/", "answer/"))) + "</urlset>")
    쓰기("robots.txt", "User-agent: *\nAllow: /\n" + (f"Sitemap: {URL}/sitemap.xml\n" if URL else ""))
    쓰기(".nojekyll", "")
    print("쪽", len(쪽), "질문·물건·단점·한 곳만", 셈())


if __name__ == "__main__":
    main()
