"""새 분야를 더할 때 단점 후보를 모은다. 골라 싣는 일은 앞뒤를 읽은 다음에 한다.

지금은 멈춰 있다: update.py 의 묻기() 가 실은 질문 밖의 답을 받지 않는다(끝값 4).
실은 질문의 답만 API 로 받기로 했다. 새 질문은 GenRank.com 의 그 질문 쪽에서 읽는다.

    GENRANK_API_KEY=… python collect.py products-electronics [더 볼 분야 …]

분야의 질문 목록을 받고, 아직 싣지 않은 질문 50개까지의 답에서 단점 후보를 data/review.txt 에 적는다.
후보마다 바로 앞 문장을 같이 적는다(어느 물건 이야기인지 읽으려고). 그래도 모자라면 GenRank.com 의 그 질문 쪽에서 답 전체를 본다.
답 전체는 저장하지 않는다. 한 번에 50개를 넘게 받지 않는다(하루 한도와 자료 이용 조건 때문).
고른 문장을 data/quotes.json 에 넣는 꼴은 README 의 「새 문장을 싣는 순서」에 있다.
"""
import json, sys
from update import 단점말, 답모음, 받기, 여기, 묻기, 문장들


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    분야 = sys.argv[1:] or sys.exit("분야 키를 적어 주세요. 예: products-electronics")
    있는 = {q["slug"] for q in json.loads((여기 / "data/quotes.json").read_text(encoding="utf8"))}
    질문 = []
    for k in 분야:
        질문 += [q["slug"] for q in 묻기(f"/categories/{k}/questions", limit=200)["questions"] if q["status"] == "active" and q["slug"] not in 있는]
    질문 = list(dict.fromkeys(질문))[:50]
    if not 질문:
        sys.exit("새 질문이 없습니다.")
    줄 = []
    for 원, 글 in 답모음(받기(질문)).values():
        for ai, v in 글.items():  # 어느 물건을 두고 한 말인지 읽을 수 있게 앞 문장을 같이 적는다
            문 = 문장들(v)
            줄 += [f"#{원['question']['text']} ({원['question']['slug']})\n{ai}| {문[i]}\n   앞: {문[i - 1] if i else '(답의 첫 문장)'}" for i in range(len(문)) if 단점말.search(문[i])]
    (여기 / "data/review.txt").write_text("\n".join(줄), encoding="utf8")
    print(f"질문 {len(질문)} · 확인할 후보 {len(줄)} → data/review.txt")


if __name__ == "__main__":
    main()
