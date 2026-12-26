"""새 주 자료로 data/quotes.json 을 맞춘다. 주 1회.

    GENRANK_API_KEY=… python update.py            실제로 받아서 맞춤(질문 수만큼 하루 한도를 씀)
    GENRANK_API_KEY=… python update.py --질문 beauty-devices-best-general   하나만 받아 봄(파일은 안 고침)
    python update.py --파일 받은답.json            이미 받아 둔 답으로 맞춤(API 를 안 부름)

하는 일
  1. 실은 문장이 새 답에도 글자 그대로 있으면 잰 주를 새로 적는다. 없으면 옛 주를 그대로 두고, 4주가 지나면 내린다.
     글자가 같아도 앞뒤의 물건 이름으로 그 물건의 말인지 본다(길이와 상관없이). 문장은 고쳐 쓰지 않는다. 모델 판 번호가 바뀌어도(claude-haiku-5.5 → 다음 판) 같은 곳의 답에서 찾는다.
  2. 새로 나온 단점 후보는 data/review.txt 에 적기만 한다. 사람이 앞뒤를 읽고 확인하기 전에는 싣지 않는다.
  3. 이번 주 답이 안 온 질문은 그대로 두고 4주를 기다린다. 물건이 둘 미만으로 남은 질문은 쪽에서 내린다.
  4. 내린 것은 data/dropped.txt 에 적는다. 질문이나 문장이 한 번에 10% 넘게 줄면 살펴볼 두 파일(review.txt · dropped.txt)은 남기고 quotes.json 은 고치지 않은 채 멈춘다(--그래도 로 넘김).
  5. 쓸 수 있는 답이 하나도 없으면(비었거나 빈칸뿐) 아무 파일도 고치지 않고 멈춘다.
"""
import json, os, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date

여기 = pathlib.Path(__file__).parent
API = "https://www.genrank.com/api/v2"
단점말 = re.compile(r"다만|단점|아쉬[운움워]|유의|고려 사항|주의할")


def 맑(t):
    """굵은 글씨 표시와 출처 링크를 떼고 빈칸을 하나로."""
    return re.sub(r"\s+", " ", re.sub(r"\*|_[A-Za-z0-9_-]{15,}_\d+|\(?\[[^\]]*\]\(https?://[^)]*\)\)?", "", t or "")).strip()


# 이름 바로 뒤에 붙으면 다른 모델이 되는 말(「갤럭시 버즈4」 뒤의 「프로」). 제 이름에 그 말이 들어 있으면 다른 모델이 아니다
급말 = [("프로", "pro"), ("플러스", "plus", "+"), ("울트라", "ultra"), ("맥스", "max"), ("미니", "mini"), ("라이트", "lite"), ("에어", "air"), ("SE", "se"), ("FE", "fe")]


def 자리들(z, v, 이름=""):
    """낱말이 글에 나오는 자리. 띄어쓰기·하이픈은 무시한다. 영문·숫자의 앞이나 뒤에 영문·숫자가 더 붙어 있으면(「LP60X」와 「LP60XBT」) 다른 이름으로 본다.
    같은 물건인데 뒤에 색이나 나라 글자가 붙는 모델은 그 이름을 data/quotes.json 의 찾기말에 통째로 적는다. 숫자가 든 모델 이름(「버즈4」)이나 「프로」로 끝나는 이름은 뒤에 「프로」 같은 말이 붙은 것도 다른 모델로 본다."""
    z = z.strip()
    꼴 = (r"(?<![A-Za-z0-9])" if re.match(r"[A-Za-z0-9]", z) else "") + r"[\s-]*".join(re.escape(c) for c in re.sub(r"[\s-]", "", z)) + (r"(?![A-Za-z0-9])" if re.search(r"[A-Za-z0-9]$", z) else "")
    if re.search(r"\d", z) or z.lower().endswith(("프로", "pro")):
        제 = 이름.lower()
        남 = [re.escape(t) + (r"(?![A-Za-z])" if t.isascii() and t != "+" else "") for 묶 in 급말 if not any(t.lower() in 제 for t in 묶) for t in 묶]
        꼴 += r"(?!\s?(?:" + "|".join(남) + "))" if 남 else ""
    return [m.start() for m in re.finditer(꼴, v, re.I)]


def 나옴(z, v, 이름=""):
    return bool(자리들(z, v, 이름))


def 문장들(글):
    return [문 for 문 in re.split(r"(?<=[.!?])\s", 글) if len(문) < 260]


def 받기(slugs):
    return 묻기("/questions/results", slugs=",".join(slugs))["results"]


def 묻기(길, **값):
    # 실은 질문의 답만 받는다. 다른 길이나 싣지 않은 질문은 받지 않고 멈춘다(끝값 4). data/hold.txt 가 있으면 아무것도 받지 않는다(끝값 3)
    실은 = {q["slug"] for q in json.loads((여기 / "data/quotes.json").read_text(encoding="utf8"))}
    달라는 = set(filter(None, str(값.get("slugs", "")).split(",")))
    if (여기 / "data/hold.txt").exists():
        print("data/hold.txt 가 있어 새로 받지 않습니다. 아무 파일도 고치지 않았습니다.", file=sys.stderr)
        sys.exit(3)
    if 길 != "/questions/results" or not 달라는 or 달라는 - 실은:
        print(f"실은 질문 {len(실은)}개의 답만 받습니다. 받지 않고 멈춥니다: {길} · 실은 질문 밖 {len(달라는 - 실은)}개", file=sys.stderr)
        sys.exit(4)
    열쇠 = os.environ.get("GENRANK_API_KEY") or sys.exit("GENRANK_API_KEY 가 없습니다. https://www.genrank.com/data 에서 무료로 받으세요.")
    요청 = urllib.request.Request(API + 길 + "?" + urllib.parse.urlencode({"language": "ko", **값}), headers={"Authorization": "Bearer " + 열쇠, "User-Agent": "daman-update"})
    for 쉼 in (5, 30, 0):
        try:
            with urllib.request.urlopen(요청, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as x:
            if x.code == 429:  # 하루 몫이 끝났으면 다시 두드리지 않는다
                sys.exit("API 한도에 닿았습니다. 아무 파일도 고치지 않았습니다. 다음 날 다시 돌리세요.")
            if x.code < 500 or not 쉼:
                raise
        except (urllib.error.URLError, TimeoutError):
            if not 쉼:
                raise
        time.sleep(쉼)


def 답모음(새):
    return {q["question"]["slug"]: (q, {r["model_id"].split("/")[-1]: 글 for r in q["responses"] if (글 := 맑(r.get("response_text")))}) for q in 새}


def 집안(k):
    """claude-haiku-5.5 → claude. 모델 판 번호가 바뀐 주에도 같은 곳의 답에서 문장을 찾으려고."""
    return next((p for p in ("claude", "gemini", "gpt") if k.startswith(p)), k)


def 임자(문장, 글, w, 남들):
    """이 문장이 이 물건을 두고 한 말인지 이름의 자리로 본다. 문장이 나온 곳마다 (이름이 있는 쪽, 사이에 낀 다른 물건)을 준다.
    쪽: 「앞」 = 문장 안이나 앞 500자 안에 이름이 있음 · 「뒤」 = 뒤 500자 안에만 있음 · 「없음」."""
    def 가장뒤(물, i, 끝):
        앞 = max(0, i - 500)
        return max((앞 + p for z in 물["찾기"] for p in 자리들(z, 글[앞:끝], 물["이름"])), default=-1)

    나 = []
    for m in re.finditer(re.escape(문장), 글):
        i, 끝 = m.span()
        내 = 가장뒤(w, i, 끝)
        if 내 >= 0:  # 문장 안에 제 이름이 있으면 견줄 물건 이름이 함께 있어도 제 말이다
            나.append(("앞", [] if 내 >= i else [x["이름"] for x in 남들 if 내 < 가장뒤(x, i, 끝) < i]))
        else:
            나.append(("뒤" if any(자리들(z, 글[끝:끝 + 500], w["이름"]) for z in w["찾기"]) else "없음", []))
    return 나


def 있나(x, 글, w, 남들=()):
    """새 답에 이 물건의 이 문장이 있나. 문장이 길어도 물건 이름을 확인한다. 이름이 앞에 없거나 사이에 다른 물건 이름이 끼어 있으면 다른 물건의 말일 수 있어 세지 않는다.
    처음 앞뒤를 읽고 확인한 때에도 그 이름이 끼어 있었으면(「사이」), 또는 이름이 뒤에만 있었으면(「이름뒤」) 그만큼만 봐준다."""
    return any((쪽 == "앞" and set(낀) <= set(x.get("사이", []))) or (쪽 == "뒤" and bool(x.get("이름뒤"))) for 쪽, 낀 in 임자(x["문장"], 글, w, 남들))


def 맞추기(자료, 새):
    답, 남긴, 내린, 후보, 미룬 = 답모음(새), [], [], [], []
    이번주 = max((원["week_start"] for 원, 글 in 답.values() if 글), default=None)
    if not any(답.get(q["slug"], (None, {}))[1] for q in 자료):  # 빈 답뿐인데 성공으로 끝나면 새 주를 받은 것처럼 보인다
        sys.exit("쓸 수 있는 답이 하나도 없습니다(비었거나 빈칸뿐). 아무 파일도 고치지 않았습니다.")
    지남 = lambda 새주, 옛주: (date.fromisoformat(새주) - date.fromisoformat(옛주)).days > 28
    for q in 자료:
        원, 글 = 답.get(q["slug"], (None, {}))
        if not 글:  # 질문이 한 주 빠졌거나 답이 비어 왔다. 바로 내리지 않고 문장과 똑같이 4주를 기다린다
            if 이번주 and 지남(이번주, q["주"]):
                내린.append((q["질문"], "(질문)", "4주째 새 답이 없음"))
            else:
                미룬.append(q["질문"])
                남긴.append(q)
            continue
        같은곳 = {집안(k): k for k in 글}
        물건 = []
        for w in q["물건"]:
            단점 = []
            for g in w["단점"]:
                산 = []
                for x in g:
                    곳 = x["AI"] if x["AI"] in 글 else 같은곳.get(집안(x["AI"]))
                    있음 = bool(곳) and 있나(x, 글[곳], w, [v for v in q["물건"] if v is not w])
                    주 = 원["week_start"] if 있음 else x.get("주", q["주"])
                    if 지남(원["week_start"], 주):
                        내린.append((q["질문"], w["이름"], x["문장"]))
                        continue
                    y = {**x, "주": 주}
                    if 있음:
                        y["AI"] = 곳  # 모델 판이 바뀌었으면 새 이름으로
                        if y.get("추천") and y["추천"] + " " + x["문장"] not in 글[곳]:
                            del y["추천"]  # 앞에 있던 추천 말이 바뀌었으면 첫 화면에 쓰지 않는다
                    산.append(y)
                if 산:
                    단점.append(산)
            if 단점:
                # 몇 곳이 이 물건을 말했는지는 「셈」 낱말로 센다(없으면 찾기말). 브랜드 이름만으로 세면 다른 모델을 말한 곳까지 들어가서다
                # 이 수는 실은 문장이 나온 주의 수라야 맞다. 이번 주 답에서 문장을 모두 다시 찾았을 때만 새로 세고, 아니면 앞 주의 수를 그 주(「말한주」)와 함께 둔다.
                # 다 읽고 적은 물건(확인주)도 읽은 주의 수를 4주 동안 둔다. 이번 주 답을 다시 읽어 확인주를 이번 주로 적고 한 번 더 돌리면 이번 주 수로 바뀐다
                이번, 센주, 확인 = 원["week_start"], w.get("말한주", q["주"]), w.get("확인주")
                다찾음 = all(x["주"] == 이번 for g in 단점 for x in g)
                if 확인 == 이번 or 지남(이번, 센주) or (다찾음 and 확인 != 센주):
                    센것 = {"말한주": 이번, "말한AI": [k for k, v in 글.items() if any(나옴(z, v, w["이름"]) for z in w.get("셈") or w["찾기"])]}
                else:
                    센것 = {"말한주": 센주, "말한AI": w["말한AI"]}
                물건.append({**w, **센것, "단점": 단점})
        실은 = [x["문장"] for w in q["물건"] for g in w["단점"] for x in g]
        for ai, v in 글.items():
            for 문 in 문장들(v):
                if 단점말.search(문) and not any(t in 문 or 문 in t for t in 실은):
                    후보.append(f"#{q['질문']}\n{ai}| {문}")
        if len(물건) >= 2:
            잰날 = max(r["measured_at"] for r in 원["responses"] if 맑(r.get("response_text")))[:10]
            남긴.append({**q, "주": 원["week_start"], "잰날": 잰날, "AI수": len(글), "물건": 물건})
        else:
            내린.append((q["질문"], "(질문)", "물건이 둘 미만으로 남음"))
    return 남긴, 내린, 후보, 미룬


def 찾은말(남긴, 내린):
    """「내린 문장 0」만 적으면 다 확인한 것처럼 읽힌다. 이번 주 답에서 다시 찾은 것과, 못 찾았지만 4주가 안 되어 옛 주 그대로 둔 것을 갈라 적는다."""
    이번 = max((q["주"] for q in 남긴), default="")
    v = [x.get("주", q["주"]) for q in 남긴 for w in q["물건"] for g in w["단점"] for x in g]
    찾 = sum(주 == 이번 for 주 in v)
    return f"{이번} 주 답에서 다시 찾은 문장 {찾} · 못 찾아 옛 주로 둔 문장 {len(v) - 찾}(새 답에 없거나 어느 물건 말인지 확인되지 않음) · 내린 것 {len(내린)}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    길 = 여기 / "data/quotes.json"
    자료 = json.loads(길.read_text(encoding="utf8"))
    값 = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    if 값("--질문"):
        하나 = [q for q in 자료 if q["slug"].startswith(값("--질문"))][:1]
        남긴, 내린, *_ = 맞추기(하나, 받기([하나[0]["slug"]]))
        print("받음", 하나[0]["질문"], "·", 찾은말(남긴, 내린))
        return
    if 값("--파일"):
        새 = json.loads(pathlib.Path(값("--파일")).read_text(encoding="utf8"))
    else:
        s, 새 = [q["slug"] for q in 자료], []
        for i in range(0, len(s), 50):
            새 += 받기(s[i:i + 50])
            time.sleep(7)
    남긴, 내린, 후보, 미룬 = 맞추기(자료, 새)
    문장수 = lambda v: sum(len(g) for q in v for w in q["물건"] for g in w["단점"])
    전, 후 = 문장수(자료), 문장수(남긴)
    (여기 / "data/review.txt").write_text("\n".join(후보), encoding="utf8")
    (여기 / "data/dropped.txt").write_text("\n".join(" / ".join(x) for x in 내린) + ("\n\n이번 주 답이 없어 그대로 둔 질문\n" + "\n".join(미룬) if 미룬 else ""), encoding="utf8")
    # 한 번에 열에 하나 넘게 줄면 받은 자료가 이상한 것일 수 있다(모델 이름이 바뀜, 질문이 통째로 빠짐). 사람이 보고 --그래도 를 붙여야 넘어간다
    if len(남긴) < 10 or ((len(남긴) < len(자료) * .9 or 후 < 전 * .9) and "--그래도" not in sys.argv):
        sys.exit(f"질문 {len(자료)} → {len(남긴)}, 문장 {전} → {후}. 너무 많이 줄어 data/quotes.json 은 고치지 않았습니다. 내린 것은 data/dropped.txt 에 있습니다. 맞다면 --그래도 를 붙여 다시 돌리세요.")
    임시 = 길.with_suffix(".tmp")
    임시.write_text(json.dumps(남긴, ensure_ascii=False, indent=1), encoding="utf8")
    임시.replace(길)
    print(f"주 {sorted({q['주'] for q in 남긴})} · 질문 {len(자료)} → {len(남긴)} · 문장 {전} → {후} · {찾은말(남긴, 내린)} · 답이 없어 그대로 둔 질문 {len(미룬)} · 확인할 후보 {len(후보)}")
    for x in 내린[:20]:
        print("  내림:", " / ".join(x))


if __name__ == "__main__":
    main()
