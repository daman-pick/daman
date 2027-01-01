// 고른 것, 싫다고 한 단점, 서명은 이 기기(localStorage)에만 남는다. 이 파일이 바깥으로 보내는 요청은 하나도 없다(「가격 찾아보기」는 손님이 누르는 링크다).
(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const 만들 = (t, 속 = {}, ...안) => {
  const n = document.createElement(t);
  for (const k in 속) k in n ? n[k] = 속[k] : n.setAttribute(k, 속[k]);
  n.append(...안); return n;
};
// 빈 결과, 느림, 오류를 알리는 글. src/messages.json 한 곳에 있고 build.py 가 쪽마다 머리에 넣는다
const 알림말 = JSON.parse($("#messages").textContent);
const root = document.body.dataset.root, 하루 = 864e5;
const 틀 = d => d.toISOString().slice(0, 10);
const 오늘 = () => { const d = new Date(); return new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate())); };
const 더 = (d, n) => new Date(+d + n * 하루), 읽 = d => `${d.getUTCMonth() + 1}월 ${d.getUTCDate()}일`;
const 내리 = (b, 이름) => { const u = URL.createObjectURL(b); 만들("a", { href: u, download: 이름 }).click(); setTimeout(() => URL.revokeObjectURL(u), 6e4); };
$$(".play .ink").forEach(x => { x.setAttribute("role", "img"); x.setAttribute("aria-label", "가린 이름"); });
// 문장마다 어느 AI의 몇째 주 답인지, 어느 물음인지, 그 물음의 원문. 단점 하나 = [누구·주, 문장, 물음, 원문 주소]
const 출처 = ([a, t, 물, 원], 밑) => 만들("small", {}, 물 ? `${a} · 물음: 「${물}」 ` : `${a} `, 만들("a", { href: 원 || 밑, target: "_blank", rel: "noopener", "aria-label": `「${t.slice(0, 20)}」 원문 보기`, textContent: "원문" }));
const 초점 = n => { n.tabIndex = -1; n.focus({ preventScroll: true }); };
// 「본문으로」: 주소의 # 뒤가 곧 화면이라, 주소는 그대로 두고 본문으로 초점만 옮긴다
$("a.skip")?.addEventListener("click", ev => { ev.preventDefault(); const 본문 = $("#main"); 본문.focus({ preventScroll: true }); 본문.scrollIntoView(); });
// 이 기기에 남은 값은 목록이고 줄마다 꼴이 맞을 때만 쓴다. 아니면 없는 것으로 친다
const 저장목록 = (키, 옳) => { try { const v = JSON.parse(localStorage.getItem(키)); return Array.isArray(v) ? v.filter(m => m && 옳(m)) : []; } catch { return []; } };
const 글임 = (...v) => v.every(x => typeof x === "string" && x), 없거나 = (v, 옳) => v == null || Array.isArray(v) && v.every(옳);
const 옛 = () => 저장목록("daman", m => 글임(m.s, m.이름) && (!m.받 || !isNaN(new Date(m.받))) && Array.isArray(m.단점) && m.단점.every(d => Array.isArray(d) && 글임(d[0], d[1])));
const 쓰기 = v => { try { localStorage.setItem("daman", JSON.stringify(v.slice(0, 30))); return true; } catch { return false; } };
const 각주소 = m => `${root}memo/#${m.s}/${encodeURIComponent(m.이름)}/${m.받 || ""}`;
const 며칠 = 받 => Math.round((+new Date(받) + 7 * 하루 - 오늘()) / 하루);
const 남말 = m => { if (!m.받) return "받는 날을 아직 안 정했습니다"; const n = 며칠(m.받); return n > 7 ? `${읽(new Date(m.받))}에 받을 물건` : n > 0 ? `반품을 신청할 수 있는 날이 ${n}일 남았습니다` : n === 0 ? "오늘까지 반품을 신청할 수 있습니다" : "7일이 지났습니다"; };

/* 주마다 받는 자료가 16일 넘게 새로 오지 않았으면 알린다 */
const 주 = document.body.dataset.week;
if (주 && (오늘() - new Date(주)) / 하루 > 16) $("main").prepend(만들("p", { className: "stale", role: "status", textContent: 알림말["새 주 자료가 16일 넘게 안 왔을 때"].replace("{주}", 읽(new Date(주))) }));

/* 첫 쪽: 내가 쓴 각서 */
const 내 = $("#mine");
if (내) { const v = 옛(); if (v.length) { 내.hidden = false; $("ul", 내).append(...v.map(m => 만들("li", {}, 만들("a", { href: 각주소(m) }, 만들("strong", { textContent: m.이름 }), ` ${남말(m)}`)))); } }
/* 싫다고 한 단점: 이 기기에만 남기고, 다른 물건을 고를 때 같은 종류가 나오면 알린다 */
const 못읽 = () => 저장목록("daman-no", m => 글임(m.s, m.이름) && 없거나(m.ts, t => 글임(t)) && 없거나(m.갈, Array.isArray));
const 못쓰 = v => { try { v.length ? localStorage.setItem("daman-no", JSON.stringify(v.slice(0, 40))) : localStorage.removeItem("daman-no"); return true; } catch { return false; } };
const 못칸 = $("#nope");
if (못칸) {
  const 전체 = Object.fromEntries(못칸.dataset.con.split(" ").filter(Boolean).map(x => x.split("=")));
  const 그리 = () => {
    const v = 못읽(), 센 = {}; 못칸.hidden = !v.length; if (!v.length) return;
    // 물건을 싫다고 했을 뿐 어느 단점 때문인지는 고르지 않았으므로, 그 물건에 붙어 있던 문장을 모두 보인다
    $("ul", 못칸).replaceChildren(...v.slice(0, 5).map(m => 만들("li", {}, 만들("a", { href: `${root}q/${m.s}/` }, 만들("strong", { textContent: m.이름 })), ...(m.ts || [m.t]).flatMap((t, k) => [` 「${t}」 `, ...(m.출 && m.출[k] ? [출처([m.출[k][0], t, "", m.출[k][1]])] : [])]))), ...(v.length > 5 ? [만들("li", { className: "hint", textContent: `그 밖에 ${v.length - 5}개` })] : []));
    v.forEach(m => (m.갈 || []).forEach(([k, n]) => (센[k] = 센[k] || [n, 0])[1]++));
    const 많 = Object.entries(센).filter(([k]) => k in 전체).sort((a, b) => b[1][1] - a[1][1]).slice(0, 3);
    // 숫자 둘을 갈라 적는다: 내가 뺀 물건 몇 개에 있었는지, 그 종류의 단점이 붙은 물건이 모두 몇 가지인지
    $(".kinds", 못칸).replaceChildren(...많.map(([k, [n, c]]) => 만들("span", {}, `싫다고 한 물건 ${c}개에 「${n}」이 있었습니다. `, 만들("a", { href: `${root}con/${k}/`, textContent: `그런 단점이 붙은 물건 ${전체[k]}가지 보기` }))));
  };
  $("button", 못칸).onclick = () => 지울까("싫다고 한 말을 지울까요?", "이 기기에 기억해 둔 말을 모두 지워요.", "싫다고 한 말 지우기", () => { 못쓰([]); 그리(); });
  그리();
}
/* ── 고르기 · 받을 분께 물어보기 · 받은 답 ──
   한 화면의 상태는 주소의 # 뒤에만 있다: #<화면>.<자료 확인 값>.<보인 물건>.<싫다고 한 것>.<부르는 이름>.<끝 확인 값>
   화면  s 내가 고르기 · d 내 결과 · x 남이 보낸 결과 | e 보낼 물건 · p 받을 분 화면 · r 보낼 답 | n 번호로 넣기 · m 번호로 받은 결과 · a 받은 답 */
const esc = v => String(v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const 이름10 = v => Array.from(v.replace(/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g, "")).slice(0, 10).join("");
const 받침 = n => /[가-힣]$/.test(n) && (n.charCodeAt(n.length - 1) - 44032) % 28;
const 가 = n => esc(n) + (받침(n) ? "이" : "가"), 와 = n => n + (받침(n) ? "과" : "와"), 식구 = n => n === "엄마" || n === "아빠";
const 선 = (길, 크 = 22, 꼴 = "") => `<svg aria-hidden="true" class="${꼴}" width="${크}" height="${크}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">${길}</svg>`;
const 화살 = 선('<path d="M4 12h16m-7-7 7 7-7 7"/>', 19), 다음 = 선('<path d="m9 5 7 7-7 7"/>', 18), 뒤 = 선('<path d="M20 12H4m7-7-7 7 7 7"/>', 21, "back"), 닫 = 선('<path d="M5 5l14 14M5 19 19 5"/>'), 표시 = 선('<path d="m5 12 5 5L20 6"/>', 18), 밖 = 선('<path d="M5 19 19 5M6 5h13v13"/>', 16);
const 단추 = (할, 글, 꼴 = "", 속 = "") => `<button type="button" class="${꼴}" data-act="${할}" ${속}>${글}</button>`;
const 눌림 = b => `aria-pressed="${!!b}"`, 표 = n => `<span class="ticket">${n}<small>번</small></span>`;

const 창 = 만들("dialog"); 창.id = "sheet"; 창.setAttribute("aria-labelledby", "sheetTitle"); document.body.append(창);
const 띄움 = (제목, 몸) => { 창.innerHTML = `<div class="sheet-in"><div class="between"><h2 id="sheetTitle">${제목}</h2>${단추("close", 닫, "close", 'aria-label="닫기"')}</div>${몸}</div>`; if (!창.open) 창.showModal(); 창.scrollTop = 0; };
// 되살릴 수 없는 것은 한 번 더 묻는다
const 지울까 = (제목, 말, 글, 할) => { 띄움(제목, `<p>${말}</p><button type="button" id="really" class="primary mt">${글}</button>${단추("close", "그대로 두기", "link mt")}`); $("#really").onclick = () => { 창.close(); 할(); }; };
창.addEventListener("click", ev => { if (ev.target === 창 || ev.target.closest('[data-act="close"]')) 창.close(); });

const 섞은값 = t => { let v = 2166136261; for (let i = 0; i < t.length; i++) v = Math.imul(v ^ t.charCodeAt(i), 16777619); return (v >>> 0).toString(36); };
const 싸 = t => btoa(String.fromCharCode(...new TextEncoder().encode(t))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const 풀 = t => new TextDecoder("utf-8", { fatal: true }).decode(Uint8Array.from(atob(t.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0)));
const 새김 = s => { const 몸 = [s.p, s.v, s.ids.join("-"), s.no ? "no" : s.say || s.cut.join("-"), s.who ? 싸(s.who + "\t" + (s.by || "")) : ""].join("."); return `#${몸}.${섞은값(몸)}`; };

/* 받은 답은 이 기기에만 남긴다 */
let 못남김 = null;
const 답들 = () => { if (못남김) return 못남김; return 저장목록("daman-gift", m => 글임(m.k, m.who, m.h) && 없거나(m.갈, g => 글임(g))); };
const 답쓰기 = v => { try { v.length ? localStorage.setItem("daman-gift", JSON.stringify(v.slice(0, 30))) : localStorage.removeItem("daman-gift"); 못남김 = null; return true; } catch { 못남김 = v; return false; } };
const 부탁말 = (who, 종) => 식구(who) ? `${who}, ${종} 보고 있는데 이 중에 싫은 것만 눌러 줘. 이름이랑 값은 일부러 가렸어.` : `${who}, ${종} 보고 있는데 이 중에 싫은 것만 눌러 주세요. 이름이랑 값은 일부러 가렸어요.`;
const 물을상태 = (who, v, ids) => ({ p: "e", v, ids, cut: [], who, by: 식구(who) ? "딸" : "보낸 사람" });
const 누구창 = 열기 => {
  띄움("누구께 여쭤볼까요?", `<form id="person"><label for="who">부르는 이름</label><input id="who" type="text" maxlength="10" autocomplete="off" required aria-describedby="nameHelp"><p id="nameHelp" class="note mt">열 글자까지 적어 주세요. 이 이름은 주소에 담겨요.</p><button class="primary mt" type="submit">이분께 여쭤보기 ${화살}</button></form>`);
  const 칸 = $("#who"); 칸.focus();
  $("#person").onsubmit = ev => { ev.preventDefault(); const who = 이름10(칸.value).trim(); if (who) 열기(who); else { 칸.value = ""; 칸.focus(); 칸.reportValidity(); } };
};

/* 첫 화면: 무엇을 살 건가요 → 누가 쓸 건가요 */
const 갈칸 = $("#kinds");
if (갈칸) {
  const { 갈래, 전체, 묻는말 } = JSON.parse(갈칸.textContent), 탭 = $("#tabs"), 줄칸 = $("#rows"), 찾 = $("#hits");
  let k = 0;
  try { k = Math.max(0, 갈래.findIndex(z => z.k === sessionStorage.getItem("daman-k"))); } catch {}
  const 줄 = (이름, 말, 할) => 단추(할, `<b>${이름}</b><span>${말} ${화살}</span>`, "row");
  const 그리 = () => {
    const z = 갈래[k], 보일 = k < 3 ? [0, 1, 2] : [0, 1, k];
    탭.innerHTML = 보일.map(i => 단추("cat", 갈래[i].그림 + esc(갈래[i].이름), 갈래[i].이름.length > 4 ? "long" : "", `data-i="${i}" ${눌림(i === k)}`)).join("") + 단추("all", 전체 + "전체 보기");
    줄칸.innerHTML = 줄("내가", "직접 고르기", "self") + (z.선물 ? (z.부모 ? 줄("엄마", "엄마께 물어보기", "mom") + 줄("아빠", "아빠께 물어보기", "dad") : "") + 줄("다른 분", "이름 적고 물어보기", "other") : '<p class="soloNote">이 물건은 내가 쓸 때만 고를 수 있어요.</p>');
    $(".sample").innerHTML = z.예.map((t, i) => `<li class="${i === 1 ? "gone" : ""}">${표(i + 1)}<span>${esc(t)}</span></li>`).join("");
  };
  // 칸에 적어 둔 말이 있으면 위에서 고른 물건보다 먼저 따른다. 맞는 갈래가 하나가 아니면 넘어가지 않고 묻는다
  const 적은갈래 = () => { const 맞 = 찾기(f.value), 갈 = [...new Set(맞.filter(x => x.c).map(x => x.c))]; return 갈.length === 1 && (맞.length === 1 || !여럿(f.value)) ? 갈래.findIndex(z => z.k === 갈[0]) : -1; };
  const 적은대로 = (선물, 가) => {
    if (!f.value.trim()) return 가();
    const 맞 = 찾기(f.value), i = 적은갈래(), 멈 = t => { f.oninput(); $("p", 찾).textContent = t; f.focus(); };
    if (i < 0) return !선물 && 맞.length === 1 ? void (location.href = 맞[0].href) : 멈(맞.length === 1 ? "이 물건은 내가 쓸 때만 고를 수 있어요. 선물할 물건은 위에서 먼저 골라 주세요." : 맞.length ? "이 가운데 어느 것인지 먼저 눌러 주세요." : 알림말["찾는 물건이 없을 때"]);
    if (선물 && !갈래[i].선물) return 멈("이 물건은 내가 쓸 때만 고를 수 있어요. 선물할 물건은 위에서 먼저 골라 주세요.");
    고름(i); 비움(); 가();
  };
  const 비움 = () => { f.value = ""; 찾.hidden = true; };
  const 고름 = i => { k = i; try { sessionStorage.setItem("daman-k", 갈래[k].k); } catch {} 그리(); };
  const 묻기 = who => { const z = 갈래[k]; location.href = `ask/${z.k}/${새김(물을상태(who, z.v, z.보))}`; };
  // 자료가 바뀐 답은 다시 볼 수 없으니 잇지 않는다
  const 산답 = () => 답들().filter(m => 갈래.some(z => z.k === m.k && z.v === m.v));
  const 지난 = () => { const m = 산답()[0]; $("#past").innerHTML = m ? 단추("past", `<span>${가(m.who)} 고른 ${esc(m.종)} 다시 보기</span>${다음}`, "memo") : ""; };
  const 할일 = {
    cat: b => { 고름(+b.dataset.i); 비움(); if (창.open) 창.close(); const n = $(`#tabs [data-i="${k}"]`); if (n) n.focus({ preventScroll: true }); },
    all: () => 띄움("무엇을 살 건가요?", `<div class="kindGrid">${갈래.map((z, i) => 단추("cat", `${z.그림}<span>${esc(z.이름)}</span>${z.선물 ? "" : "<small>내가 쓸 때만</small>"}`, "", `data-i="${i}" ${눌림(i === k)}`)).join("")}</div>` + `<p class="note mt">여기 없는 물건은 첫 화면의 칸에 직접 적어 찾아 보세요.</p>`),
    self: () => 적은대로(false, () => { location.href = `${갈래[k].길}/`; }), mom: () => 적은대로(true, () => 묻기("엄마")), dad: () => 적은대로(true, () => 묻기("아빠")), other: () => 적은대로(true, () => 누구창(묻기)),
    past: () => 띄움("이 폰에 남긴 답", 산답().map(m => `<a class="row" href="answer/${m.k}/${esc(m.h)}">${esc(m.who)}께 여쭌 것<span>${esc(m.종)} ${다음}</span></a>`).join("") + 단추("erase", "받은 답 지우기", "link mt")),
    erase: () => 지울까("받은 답을 지울까요?", "이 폰에 남긴 받은 답을 모두 지워요. 첫 화면의 「내가 싫다고 한 것」은 그대로 남아요.", "받은 답 지우기", () => { 답쓰기([]); 못남김 = null; 지난(); }),
    help: () => 띄움("다만, 이렇게 골라요", `<h3>내가 쓸 때</h3><p>인공지능의 추천 끝에 작게 붙던 단점만 모았어요. 이름을 가리고 싫은 것만 빼면 남은 물건의 이름이 열려요.</p><h3>선물할 때</h3><p>이름과 값을 가리고 받을 분께 여쭤보세요. 번호만 답하셔도 같은 물건을 찾을 수 있어요.</p><p class="mt"><a class="link" href="about/">단점을 모은 방법</a></p>`),
  };
  document.addEventListener("click", ev => { const b = ev.target.closest("[data-act]"); if (b && 할일[b.dataset.act]) 할일[b.dataset.act](b); });
  $("#help").onclick = ev => { ev.preventDefault(); 할일.help(); };
  그리(); 지난();
  addEventListener("pageshow", ev => { if (ev.persisted) 지난(); });

  /* 직접 적어 찾기: 열여섯 갈래면 그 물건을 고르고, 나머지는 그 질문 쪽으로 간다 */
  const f = $("#f"), 줄임 = s => s.replace(/\s/g, "").toLowerCase();
  $(".find").hidden = false;
  const 찾을 = $$(".all li").filter(l => $("a", l)).map(l => ({ 글: (l.dataset.t || $("a", l).firstChild.textContent).trim(), 이름: [(l.dataset.t || $("a", l).firstChild.textContent), ...(l.dataset.a || "").split(",")].map(줄임).filter(Boolean), k: l.dataset.k || "", n: l.dataset.n, c: l.dataset.c, href: $("a", l).getAttribute("href") }));
  // 이름이 꼭 같은 것(다른 이름까지) → 그 말이 든 이름 → 물건 이름. 꼭 같은 것 가운데 갈래가 있으면 갈래만 남긴다
  const 여럿 = 말 => 묻는말.some(x => 줄임(x) === 줄임(말));
  const 찾기 = 말 => {
    const v = 줄임(말); if (!v) return [];
    const 꼭 = 찾을.filter(x => x.이름.includes(v)), 갈 = 꼭.filter(x => x.c); if (꼭.length) return 갈.length && !여럿(말) ? 갈 : 꼭;
    const 든 = 찾을.filter(x => x.이름.some(n => n.includes(v))); return 든.length ? 든 : 찾을.filter(x => 줄임(x.k).includes(v));
  };
  const 가기 = x => { if (!x.c) return void (location.href = x.href); 고름(갈래.findIndex(z => z.k === x.c)); 비움(); $("#rows button").focus({ preventScroll: true }); };
  f.oninput = () => {
    const 맞 = 찾기(f.value); 찾.hidden = !f.value.trim(); if (찾.hidden) return;
    찾.replaceChildren(만들("p", { textContent: 맞.length > 1 ? "이 가운데 어느 것인가요?" : 맞.length ? "이 물건이 있어요." : "그 물건은 아직 없어요. 「전체 보기」에서 골라 보세요." }),
      ...맞.slice(0, 6).map(x => { const 끝 = 만들("small", { textContent: x.c ? `후보 ${x.n}개` : `내가 고르기 · ${x.n}개` }); return x.c ? 만들("button", { type: "button", onclick: () => 가기(x) }, x.글, 끝) : 만들("a", { href: x.href }, x.글, 끝); }));
  };
  // 막지 않으면 같은 엔터가 초점이 옮겨 간 「내가」 단추까지 눌러 버린다. 한글을 조합하는 중의 엔터는 글자를 끝맺는 것이라 넘긴다
  f.onkeydown = ev => { if (ev.key !== "Enter" || ev.isComposing) return; ev.preventDefault(); const 맞 = 찾기(f.value), i = 적은갈래(), x = i >= 0 ? 맞.find(y => y.c === 갈래[i].k) : 맞.length === 1 ? 맞[0] : null; if (x) 가기(x); };
}

/* 고르는 화면 · 물어보는 화면 · 답이 열리는 화면 */
const 앱 = $("#app"), 자칸 = $("#q");
if (앱 && 자칸) {
  const q = JSON.parse(자칸.textContent), 물 = q.물건, 덧줄 = $(".static .merge"), 원문줄 = $(".static .src"), 이웃 = $(".near"), 머리 = $("header.top"), 로고 = $(".logo", 머리).outerHTML;
  const 집 = /\/ask\/[^/]*\/(index\.html)?$/.test(location.pathname) ? "ask" : /\/answer\/[^/]*\/(index\.html)?$/.test(location.pathname) ? "answer" : "self";
  const 첫제목 = document.title, 짧은키 = q.k.split("/")[1];
  const 모두 = 물.map((_, i) => i), 받줄 = i => 물[i].단점.map((_, j) => j).filter(j => !물[i].단점[j].숨), 내줄 = i => 물[i].단점.map((_, j) => j).filter(j => !물[i].단점[j].겹);
  const 보낼 = 모두.filter(i => 받줄(i).length);
  const 번호꼴 = s => s.p === "n" || s.p === "m", 내꼴 = s => "sdx".includes(s.p);
  const 뺌 = (s, i) => 번호꼴(s) ? s.cut.includes(String(i)) : s.cut.some(x => x.startsWith(i + "_")), 남 = s => s.ids.filter(i => !뺌(s, i));
  // 싫다고 누른 줄과 뜻이 같은 줄이 든 다른 물건: [[물건, 줄]…]. 비슷해서 뺀 것은 cut 에 "물건_s" 로 적어 누른 것과 섞지 않는다
  const 누른줄 = s => s.cut.filter(x => /^\d+_\d+$/.test(x)).map(x => x.split("_").map(Number)).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const 비슷 = s => {
    const 줄 = 누른줄(s), 싫 = new Set(줄.map(x => x[0])), 나 = new Map();
    for (const t of new Set(줄.flatMap(([i, j]) => 물[i].단점[j].묶))) {
      if (!내꼴(s) && q.값묶.includes(t)) continue; // 받는 분은 값을 못 보고 고르셨다
      for (const i of s.ids) { const j = 싫.has(i) || 나.has(i) ? -1 : 물[i].단점.findIndex(d => d.묶.includes(t) && (내꼴(s) || !d.숨)); if (j >= 0) 나.set(i, j); }
    }
    return [...나];
  };
  const 누른것만 = s => s.cut.filter(x => !x.endsWith("_s"));
  const 뺀줄 = (s, i) => s.cut.includes(i + "_s") ? [물[i].단점[new Map(비슷(s)).get(i)]] : 물[i].단점.filter((_, j) => s.cut.includes(i + "_" + j));
  const 받말 = d => d.g || d.gm; // 받을 분께 보인 말: 짧은 말, 없으면 AI가 한 말
  const 길 = (어디, s) => `${root}${어디}/${짧은키}/${새김(s)}`, 온주소 = (어디, s) => new URL(길(어디, s), location.href).href;
  const 처음 = () => 집 === "self" ? { p: "s", v: q.v, ids: 모두, cut: [] } : { p: 집 === "ask" ? "who" : "none" };

  const 읽기 = h => {
    h = h && h.replace(/^(#[^.]*(?:\.[^.]*){4}\.[0-9a-z]+)[^0-9a-z].*$/i, "$1"); // 대화방에서 주소 끝에 붙은 마침표·괄호·빈칸·&from=… 은 떼고 본다. 끝 확인 값은 숫자와 영문뿐이다
    if (!h || h === "#" || h === "#main") return 처음();
    if (/^#r=/.test(h)) return { p: "stale" }; // 2026년 판의 결과 주소
    try {
      const v = h.slice(1).split("."); if (v.length !== 6 || h.length > 1500) throw 0;
      const [p, 판, ids글, cut글, 이름글, 끝] = v;
      if (섞은값(v.slice(0, 5).join(".")) !== 끝) throw 0;
      if (판 !== q.v) return { p: "stale" };
      if (!{ self: "sdx", ask: "epr", answer: "nma" }[집].includes(p)) throw 0;
      const ids = ids글 ? ids글.split("-").map(Number) : [], no = cut글 === "no", say = cut글 === "ok" || cut글 === "pick" ? cut글 : "", cut = no || say || !cut글 ? [] : cut글.split("-"), s = { p, v: 판, ids, cut, no, say };
      if (new Set(cut).size !== cut.length) throw 0;
      if (집 === "self") { if (이름글 || no || say || ids.join() !== 모두.join()) throw 0; }
      else {
        const 둘 = 풀(이름글).split("\t"); [s.who, s.by] = 둘;
        const 옳 = n => n === 이름10(n) && n.trim();
        if (!q.선물 || 둘.length !== 2 || !옳(s.who) || !(옳(s.by) || p === "e" && s.by === 이름10(s.by))) throw 0;
        if (ids.some((i, x) => !모두.includes(i) || x && i <= ids[x - 1]) || !ids.length && p !== "e" || (no || say) && !"ra".includes(p) || p === "e" && cut.length) throw 0;
      }
      const 결 = "dxa".includes(p), 될 = 번호꼴(s) ? ids.map(String) : ids.flatMap(i => 물[i].단점.map((_, j) => i + "_" + j));
      if (!cut.every(x => 될.includes(x) || 결 && /^\d+_s$/.test(x) && ids.includes(+x.slice(0, -2)))) throw 0;
      // 물건과 문장은 그대로인데 가리는 말이나 묶음만 바뀐 뒤: 답은 그대로 열고, 이제 비슷하지 않은 것은 뺀 데서 도로 넣는다. 고르는 화면은 새로 여쭙게 한다
      if (결) { const 비 = 비슷(s).map(([i]) => i + "_s"); s.cut = cut.filter(x => !x.endsWith("_s") || 비.includes(x)); }
      else if ("epr".includes(p) && ids.some(i => !보낼.includes(i)) || "spr".includes(p) && !cut.every(x => { const [i, j] = x.split("_").map(Number); return (집 === "self" ? 내줄 : 받줄)(i).includes(j); })) return { p: "stale" };
      return s;
    } catch { return { p: "broken" }; }
  };

  let s, 본 = "", 재는이, 원말 = false, 공유막힘 = false;
  // 미리 보기: 보내기 전에 받는 분 화면을 따라가 보는 것. 주소에는 넣지 않고 이 창의 기록 칸마다 표시한다.
  // 그래서 같은 탭에서 진짜 답을 열면 새 칸이라 미리 보기로 열리지 않는다. 다른 쪽으로 넘어갈 때만 세션 저장소로 한 번 건넨다
  let 미 = false;
  const 미칸 = "daman-pre", 미될 = (() => { try { sessionStorage.setItem(미칸 + "?", "1"); sessionStorage.removeItem(미칸 + "?"); return true; } catch { return false; } })();
  const 미읽기 = () => {
    if (history.state && history.state.미) return true;
    try { const h = sessionStorage.getItem(미칸); sessionStorage.removeItem(미칸); if (h && h === location.hash) { history.replaceState({ 미: 1 }, ""); return true; } } catch {}
    return false;
  };
  const 미줄 = () => {
    if (!미 || !"pra".includes(s.p)) return "";
    const who = esc(s.who);
    return `<div class="preBar"><p>${s.p === "a" ? `미리 보기예요. 진짜 답은 ${가(s.who)} 보내 주셔야 와요.` : `미리 보기예요. ${who}께 이렇게 보여요.`}</p>${단추("preBack", s.p === "a" ? `${who}께 보내러 가기` : "돌아가기", "link")}</div>`;
  };
  const 감 = (새, 미새 = 미) => { const h = 새김(새); 미 = 미새; history.pushState(미 ? { 미: 1 } : null, "", h); 본 = h; s = 새; 그리(); };
  const 맞춤 = () => { const h = 새김(s); history.replaceState(미 ? { 미: 1 } : null, "", h); 본 = h; };
  const 말열쇠 = () => `daman-msg:${q.k}:${s.who}`;
  const 쓴말 = () => { try { return sessionStorage.getItem(말열쇠()) ?? 부탁말(s.who, q.주제); } catch { return s.msg ?? 부탁말(s.who, q.주제); } };
  const 말쓰기 = t => { s.msg = t; try { sessionStorage.setItem(말열쇠(), t); } catch {} };

  /* 문장마다: 짧은 말 · AI가 한 말 그대로 · 어느 AI의 몇째 주 답 · 원문 */
  const 근거 = (d, 짧은 = d.겹 ? "" : d.e, 딱지 = "") => `<div class="evidence">${딱지 ? `<span class="tag">${딱지}</span>` : ""}${짧은 ? `<b>${esc(짧은)}</b>` : ""}<p>${esc(d.t)}</p>
<div class="source"><span>${esc(d.a)}의 답, ${esc(d.주)}${d.물 ? `<br>물음 「${esc(d.물)}」` : ""}</span><a href="${esc(d.원)}" target="_blank" rel="noopener" aria-label="${esc(d.a)}의 답 원문 보기: ${esc(d.t.slice(0, 20))}">답 원문 ${밖}</a></div>${d.또.map(([a, 주, t, 원]) => `<p class="also">${esc(a)}도 말했습니다(${esc(주)}). 「${esc(t)}」 <a href="${esc(원)}" target="_blank" rel="noopener" aria-label="${esc(a)}의 답 원문 보기">답 원문 ${밖}</a></p>`).join("")}</div>`;
  const 뺀말 = "이름을 가리면 뜻이 안 통해, 고를 때는 빼 두었던 말";
  const 꼴 = w => w.꼴 ? ` <span class="kindTag">${w.꼴 === "회사" ? "회사 전체" : "모델"}</span>` : "";
  const 머리글 = (옆 = "", 할 = "home", 글 = "처음으로") => { 머리.innerHTML = (할 ? 할 === "home" ? `<a class="sub" href="${root}">${뒤}${글}</a>` : 단추(할, 뒤 + 글, "sub") : 로고) + (옆 || 로고); };

  /* 받을 분께 물어보기: 보낼 물건 보기 */
  const 지난갈 = who => new Set(답들().filter(m => m.who === who && m.k !== 짧은키).flatMap(m => m.갈 || []));
  // 목록에 보이는 단점들의 주. 섞였으면 모두 적는다
  const 보낸주 = () => { const v = [...new Set(보낼.flatMap(i => 받줄(i).map(j => 물[i].단점[j].주)))], 날 = x => x.match(/\d+/g).reduce((a, n) => a * 100 + +n, 0), 글 = v.sort((a, b) => 날(a) - 날(b)).map(x => x.replace(/^\d+년 /, "")); return 글.slice(0, -1).map(x => x + "와 ").join("") + 글.at(-1); };
  const 보낼목록 = () => {
    const 전 = 지난갈(s.who);
    return 보낼.map(i => {
      const w = 물[i], n = s.ids.indexOf(i) + 1;
      return `<article class="${n ? "" : "out"}"><div class="between"><span class="n">${n ? n + "번" : "—"}</span><h3>${esc(w.이름)}</h3>${단추("include", n ? "빼기" : "다시 넣기", "switch", `data-i="${i}" aria-label="${esc(w.이름)} ${n ? "빼기" : "다시 넣기"}"`)}</div>${받줄(i).map(j => {
        const d = w.단점[j], g = d.받갈.find(t => 전.has(t));
        return `<p class="note">${esc(받말(d))} <a class="srcLink" href="${esc(d.원)}" target="_blank" rel="noopener" aria-label="${esc(d.a)}의 답 원문 보기: ${esc(받말(d).slice(0, 20))}">원문</a></p>${g ? `<p class="past">지난번에 ${가(s.who)} ${esc(g)}을 싫다고 하셨어요.</p>` : ""}`;
      }).join("")}</article>`;
    }).join("");
  };
  const 카톡안 = /KAKAOTALK/i.test(navigator.userAgent);
  const 보낼수있나 = () => !공유막힘 && typeof navigator.share === "function" && !카톡안;
  const 보낼글 = (to = "") => 보낼수있나() ? "카톡으로 보내기" : to ? to + "에게 보낼 말 복사하기" : "카톡에 보낼 말 복사하기";
  const 보낼안내 = () => 보낼수있나() ? "보낼 곳에서 카카오톡을 골라 주세요." : "주소까지 함께 복사돼요. 카톡 대화창에 붙여 넣어 주세요.";
  const 보낼물건 = () => { const who = esc(s.who); 머리글(단추("manual", "번호로 답 넣기", "link")); return `<div class="prep"><h1>${who}께 여쭤보기</h1>${단추("person", "받을 분 바꾸기", "link")}
<div class="group letter"><label for="msg">카톡으로 보낼 말 <span class="fine">눌러서 고칠 수 있어요</span></label><textarea id="msg" maxlength="320" rows="3">${esc(쓴말())}</textarea></div>
<p>${esc(q.주제)} 중에서 보낼 것만 남겨 주세요.<br>${who}께는 이름과 값 대신 번호가 보여요.</p>
${미될 ? 단추("preview", `${who} 화면 미리 보기`, "link") : ""}
<div class="book" id="list">${보낼목록()}</div>
<p class="note mt" id="weeks">단점은 ${보낸주()}에 AI가 한 답에서 가져왔어요.</p>
${물.length > 보낼.length ? '<p class="note mt">받는 분이 답하기 어려운 말만 있는 물건은 따로 두었어요.</p>' : ""}
<div class="group"><label for="by">나는 ${who}께 누구인가요?</label><input type="text" id="by" maxlength="10" autocomplete="off" value="${esc(s.by)}" aria-describedby="byHint"><p class="note" id="byHint">받는 분께 ‘<b id="sample">${esc(s.by)}</b>의 부탁’으로 보여요. 부르는 이름은 주소에 담겨요. 열 글자까지 쓸 수 있어요.</p></div>
<div class="dock">${단추("share", 보낼글(), "primary", 'id="share"')}<p id="status" role="status"></p></div></div>`; };
  const 보낼맞춤 = () => {
    const 됨 = s.ids.length > 0 && !!s.by.trim();
    $$('[data-act="manual"],[data-act="share"],[data-act="preview"]').forEach(b => b.disabled = !됨);
    $("#sample").textContent = s.by.trim() || "…";
    $("#status").textContent = !s.ids.length ? "한 가지 이상 남겨 주세요." : !됨 ? "답을 받을 이름을 적어 주세요." : 보낼안내();
    $("#share").classList.remove("done"); $("#share").textContent = `${보낼글()} · ${s.ids.length}개`;
  };

  /* 싫은 것만 누르는 화면: 내가(s) · 받을 분(p) */
  const 끝글 = () => s.p === "p" ? "다 봤어요" : 남(s).length ? `남은 물건 ${남(s).length}개 보기` : "모두 뺀 결과 보기";
  const 센글 = () => { const 다 = s.ids.length, 뺀수 = 다 - 남(s).length; return 뺀수 ? `${다}개 가운데 ${뺀수}개를 뺐어요.` : `모두 ${다}개예요. 다 보셨으면 눌러 주세요.`; };
  const 더말 = (n, 뺐) => `${n}번은 ${뺐 ? "이미 뺐어요" : "단점이 하나 더 있어요"}`;
  const 전것 = 집 === "self" ? 못읽().filter(m => !물.some(w => w.s === m.s)) : [];
  const 줄 = (i, j, n, 째) => {
    const 받 = s.p === "p", w = 물[i], d = w.단점[j], 키 = i + "_" + j, 켬 = s.cut.includes(키), 큰 = 받 ? d.g : d.e, 작 = 받 ? d.gm : d.m;
    const 또 = d.또.map(([a, 주]) => ` ${a}도 말했습니다(${주.replace(/^\d+년 /, "")}).`).join("");
    const 다시 = 받 ? null : (d.갈.map(([k, 말]) => [말, 전것.find(m => (m.갈 || []).some(([x]) => x === k))]).find(x => x[1]));
    return 단추("choose", `${째 ? `<span class="more">${더말(n, 뺌(s, i))}</span>` : ""}<span class="big${큰 ? "" : " raw"}">${째 ? "" : 표(n)}<span class="words">${esc(큰 || 작)}</span></span>${큰 ? `<span class="quote">${esc(작)}</span>` : ""}<span class="by-ai">${받 ? "" : w.꼴 ? (w.꼴 === "회사" ? "회사 전체 · " : "모델 · ") : ""}${esc(d.a)}의 답, ${esc(d.주.replace(/^\d+년 /, ""))}.${esc(또)}</span>${다시 ? `<span class="again">「${esc(다시[0])}」, 지난번 「${esc(다시[1].주제)}」에서도 싫다고 하셨어요.</span>` : ""}<span class="cut">${켬 ? "되돌리기" : "싫어"}</span>`,
      "choice", `data-key="${키}" ${눌림(켬)} aria-label="${n}번, ${esc(큰 || 작)}. ${큰 && (!받 || 원말) ? esc(작) : ""} ${켬 ? "되돌리기" : "싫어"}"`);
  };
  const 고르기 = () => {
    const 받 = s.p === "p"; 머리글(받 ? `<span>${esc(s.by)}의 부탁</span>` : "", 받 ? null : "home");
    return `<div class="pickHead"><h1>${받 ? `${esc(q.주제)} 중에서 <span>싫은 것만 눌러 주세요</span>` : `${esc(q.주제)}, 싫은 것만 골라요`}</h1>
<p>${받 ? "이름과 값은 일부러 가렸어요. 괜찮으면 그냥 두세요." : "이름은 가렸어요. 괜찮으면 그냥 두세요."}</p>
<p class="sub">${받 ? `누르기 어려우면 카톡이나 전화로 <span>“${s.ids.length >= 3 ? 3 : 1}번 싫어”라고만</span> 하셔도 돼요.` : "한 줄이라도 싫으면 그 번호가 빠져요. 다시 누르면 돌아와요."}</p></div>
${!받 && 덧줄 ? 덧줄.outerHTML : ""}<div class="book picks${받 && !원말 ? " plain" : ""}">${s.ids.map((i, x) => `<article aria-label="${x + 1}번" data-i="${i}" class="${뺌(s, i) ? "gone" : ""}">${(받 ? 받줄(i) : 내줄(i)).map((j, 째) => 줄(i, j, x + 1, 째)).join("")}</article>`).join("")}</div>
<p class="explain">${받 ? `인공지능이 한 말을 저희가 쉽게 줄여 적었어요. ${단추("quotes", 원말 ? "원래 말 접기" : "원래 말 보기", "link", `aria-expanded="${원말}"`)}` : 물.some(w => w.단점.some(d => d.e)) ? "큰 글씨는 저희가 쉽게 줄인 말이고, 작은 글씨가 AI가 한 말 그대로예요. 이름이 나오는 곳만 가렸어요." : "AI가 한 말 그대로예요. 이름이 나오는 곳만 가렸어요."}</p>
${받 ? 단추("decline", `선물은 안 사도 된다고 답하기 ${다음}`, "link declineLink") : 원문줄 ? 원문줄.outerHTML : ""}
<div class="dock">${단추("finish", 끝글(), "primary", 'id="finish"')}${받 ? `<p role="status" id="count">${센글()}</p>` : '<p class="skip" role="status" id="count"></p>'}</div>`;
  };
  const 고른뒤 = () => {
    for (const b of $$(".choice,.number", 앱)) {
      const 켬 = s.cut.includes(b.dataset.key); b.setAttribute("aria-pressed", 켬);
      if (b.matches(".number")) $(".tick", b).innerHTML = 켬 ? 표시 : "";
      else { $(".cut", b).textContent = 켬 ? "되돌리기" : "싫어"; b.setAttribute("aria-label", b.getAttribute("aria-label").replace(/ (되돌리기|싫어)$/, 켬 ? " 되돌리기" : " 싫어")); }
    }
    for (const a of $$(".picks article", 앱)) { const 나감 = 뺌(s, +a.dataset.i); a.classList.toggle("gone", 나감); $$(".more", a).forEach(m => m.textContent = 더말(parseInt(a.getAttribute("aria-label")), 나감)); }
    $("#finish").textContent = 끝글(); const c = $("#count"); if (c) c.textContent = 센글();
  };

  /* 받을 분이 보낼 말. 주소가 안 열려도 뜻이 전해지게 사람 말로 적는다. 부모님은 반말, 다른 분은 존댓말 */
  const 답글 = () => {
    const 집안 = 식구(s.who);
    if (s.no) return 집안 ? "선물은 안 사도 돼. 물어봐 줘서 고마워." : "선물은 안 사셔도 돼요. 물어봐 주셔서 고마워요.";
    if (s.say === "ok") return 집안 ? "다 봤어. 다 괜찮아." : "다 봤어요. 다 괜찮아요.";
    if (s.say === "pick") return 집안 ? "봐도 잘 모르겠어. 골라 줘." : "봐도 잘 모르겠어요. 골라 주세요.";
    if (!s.cut.length) return 집안 ? "다 봤어. 싫다고 누른 건 없어." : "다 봤어요. 싫다고 누른 건 없어요.";
    return [집안 ? "이건 싫어." : "이건 싫어요.", ...s.ids.flatMap((i, x) => 받줄(i).filter(j => s.cut.includes(i + "_" + j)).map(j => `${x + 1}번 ${받말(물[i].단점[j])}`)), 남(s).length ? 집안 ? "나머지는 그냥 뒀어." : "나머지는 그냥 뒀어요." : ""].filter(Boolean).join("\n");
  };
  const 보낼답 = () => { 머리글("<span id=\"sent\">아직 안 보냈어요</span>", null); return `<div class="receipt"><h1>${esc(s.by)}에게 이 말을<br>보내 주세요</h1>
<p class="bubble">${답글().split("\n").map(t => `<span>${esc(t)}</span>`).join("")}</p>
${미 ? `${단추("preAnswer", "답이 오면 이렇게 보여요", "primary mt")}<p class="note mt">${esc(s.who)}${받침(s.who) ? "은" : "는"} 여기서 카톡으로 답을 보내요.</p>` : `${단추("share", 보낼글(esc(s.by)), "primary mt", 'id="share"')}<p class="note mt" id="status" role="status">${보낼수있나() ? `${esc(와(s.by))}의 대화방을 골라 주세요.` : `복사한 뒤 ${esc(와(s.by))}의 카톡에 붙여 넣어 주세요.`} 전화로 말씀하셔도 돼요.</p>`}
${단추("revise", "다시 고르기", "link")}</div>`; };

  /* 번호로만 답을 들었을 때 */
  const 번호로 = () => { 머리글("", "editAgain", "보낼 물건"); return `<h1>${가(s.who)} 말한 번호를<br>눌러 주세요</h1><p class="sub">번호만 들으셨으면 이유는 비워 둘게요.</p>
<div class="book mt">${s.ids.map((i, x) => { const 켬 = s.cut.includes(String(i)); return 단추("number", `${표(x + 1)}<span><b>${esc(물[i].이름)}</b><span class="note">${받줄(i).map(j => esc(받말(물[i].단점[j]))).join("<br>")}</span></span><span class="tick">${켬 ? 표시 : ""}</span>`, "number", `data-key="${i}" ${눌림(켬)}`); }).join("")}</div>
<div class="dock">${단추("finish", 끝글(), "primary", 'id="finish"')}</div>`; };

  /* 결과: 내가 고른 것(d) · 남이 보낸 결과(x) · 받은 답(a · m) */
  const 값주소 = w => "https://www.google.com/search?q=" + encodeURIComponent(`${w.이름} ${w.브 ? w.주제.replace(/ ?브랜드$/, "") + " " : ""}가격`);
  const 물음 = h => h.split(".").filter((_, i) => i < 3 || i === 4).join(".");
  const 남기기 = () => {
    const h = 새김(s), b = 새김({ ...s, cut: 누른것만(s) }); if (history.state && history.state.남김 === h) return true;
    const 됨 = 답쓰기([{ k: 짧은키, 종: q.주제, who: s.who, v: q.v, h: 새김(s), b, 갈: s.p === "a" ? [...new Set(누른줄(s).flatMap(([i, j]) => 물[i].단점[j].받갈))] : [] }, ...답들().filter(m => (m.b || m.h) !== b && !(s.p === "m" && 물음(m.h) === 물음(h)))]);
    if (됨) history.replaceState({ ...history.state, 남김: h }, "", location.hash); // 못 남겼으면 새로 고쳐도 다시 알린다
    return 됨;
  };
  // 고른 말만 기억한다. 물건마다 한 줄, 갈래는 싫다고 누른 그 문장에서만 온다
  const 기억 = 나간 => 못쓰([...나간.map(i => { const w = 물[i], v = w.단점.filter((_, j) => s.cut.includes(i + "_" + j)); return { s: w.s, 주제: w.주제, 이름: w.이름, ts: v.map(d => d.t), 출: v.map(d => [`${d.a}의 답, ${d.주.replace(/^\d+년 /, "")}`, d.원]), 갈: [...new Map(v.flatMap(d => d.갈)).entries()] }; }), ...못읽().filter(m => !물.some(w => w.s === m.s))]);
  const 결과 = (적기) => {
    const 선물 = !내꼴(s), 번 = s.p === "m", 받음 = s.p === "x", 남은 = 남(s), 나간 = s.ids.filter(i => 뺌(s, i) && !s.cut.includes(i + "_s")), 비 = 비슷(s), 더뺀 = 비.filter(([i]) => s.cut.includes(i + "_s")), 후보 = 받음 ? [] : 비.filter(([i]) => !s.cut.includes(i + "_s")), who = 선물 ? esc(s.who) : "", 이가 = 선물 ? 가(s.who) : "내가";
    const 남겼나 = 선물 && !미 ? 남기기() : true; const 기억됨 = s.p === "d" && 적기 ? 기억(나간) : true;
    머리글(선물 ? `<span class="strong">${who}께 받은 답</span>` : "");
    if (s.no) return `<div class="empty"><h1>“선물은 안 사도 ${식구(s.who) ? "돼" : "돼요"}”</h1><p>${이가} 이렇게 답하셨어요.<br>이번엔 고맙다는 말만 건네 보는 건 어떨까요?</p><div class="notice">${who}, 마음 알려 주셔서 고마워요.</div><a class="primary" href="${root}">처음으로 돌아가기</a></div>`;
    const 다뺌 = !남은.length, 안뺌 = !나간.length;
    const 첫말 = 다뺌 && !(선물 && 더뺀.length) ? 선물 ? "이번엔 모두 빼셨어요" : "모두 뺐어요" : 안뺌 && 선물 ? s.say === "ok" ? `${이가} 다 괜찮다고 하셨어요` : s.say === "pick" ? `${이가} 골라 달라고 하셨어요` : "싫다고 하신 것은 없어요" : 선물 ? `${이가} ${esc(q.주제)} ${나간.length}개를 뺐어요` : `${esc(q.주제)} ${남은.length}개가 남았어요`;
    const 한말 = 선물 && 나간.length ? `<section class="said" aria-label="${who}의 답">${나간.map(i => `<p>${표(s.ids.indexOf(i) + 1)}<span>${번 ? "번호로만 답하셨어요" : 물[i].단점.filter((_, j) => s.cut.includes(i + "_" + j)).map(d => `<span class="remark">“${esc(받말(d))}”</span>`).join("")}<small class="product">${esc(물[i].이름)}</small></span></p>`).join("")}</section>` : "";
    const 알림 = 받음 ? '<p class="notice">보낸 분이 이름을 가리고 단점만 보고 고른 결과예요.</p>' : 다뺌 ? "" : s.say === "ok" ? '<p class="notice">이제 이름이 열렸으니 마음에 드는 것으로 고르시면 돼요.</p>' : s.say === "pick" ? `<p class="notice">같은 물건을 보고 대신 골라 보세요. 싫은 것을 빼면 살 것이 남아요.</p>${단추("self", "내가 대신 고르기", "primary mt")}` : 안뺌 ? `<p class="notice">${선물 ? "그냥 두신 것일 수도 있으니 한 번 더 여쭤보세요." : "싫다고 누른 말이 없어 모두 그대로 두었어요."}</p>` : "";
    const 비줄 = ([i, j], 할, 말, 덧 = "") => `<div class="likeRow">${표(s.ids.indexOf(i) + 1)}<b>${esc(물[i].이름)}</b>${단추(할, 말, "switch", `data-i="${i}" aria-label="${esc(물[i].이름)} ${말}"`)}<p>「${esc(선물 ? 받말(물[i].단점[j]) : 물[i].단점[j].e || 물[i].단점[j].t)}」${덧}</p></div>`;
    const 비상자 = (더뺀.length && !받음 ? `<section class="like out" aria-label="비슷해서 뺀 것">${더뺀.map(x => 비줄(x, "like-undo", "되돌리기", '<span class="tag">비슷해서 뺐어요</span>')).join("")}</section>` : "")
      + (후보.length ? `<section class="like" id="like"><h2>${후보.length}개에도 비슷한 말이 있어요</h2><p>${선물 ? `${이가} 누르지는 않으셨어요. 뺄지는 직접 정하세요.` : "싫다고 하신 것과 같은 뜻이에요."}</p>${후보.map(x => 비줄(x, "like-one", "빼기")).join("")}${후보.length > 1 && 후보.length < 남은.length ? 단추("like-all", `이 ${후보.length}개도 빼기`, "primary") : ""}</section>` : "");
    const 없음 = 다뺌 ? `<p>${선물 && 더뺀.length ? 알림말["싫은 것을 다 빼서 남은 것이 없을 때"] : 선물 ? "이번에는 고르지 않아도 괜찮아요. 다른 물건으로 여쭤볼까요?" : 받음 ? "" : "뺀 것은 그대로 보여 드려요. 아까운 것만 되돌리면 돼요."}</p>${s.p === "d" ? 단추("revise", "다시 고르기", "primary mt") : ""}<a class="${s.p === "d" ? "link" : "primary"} mt" href="${root}">다른 물건 고르기</a>` : "";
    const 가린까닭 = d => d.숨 === "값" ? `값 이야기라 ${who}께는 가린 말` : d.숨 === "이름" ? `이름이 들어 있어 ${who}께는 가린 말` : d.숨 === "폰" ? `폰에 따라 달라요. ${who} 폰이 어느 회사 것인지 확인하세요` : "";
    const 남은것 = 남은.map(i => { const w = 물[i]; return `<article><h3 class="${선물 ? "kept" : "reveal"}">${표(s.ids.indexOf(i) + 1)}<span>${esc(w.이름)}${꼴(w)}</span></h3>
${선물 ? 받줄(i).map(j => 근거(w.단점[j], w.단점[j].g)).join("") + w.단점.filter(d => d.숨).map(d => 근거(d, d.숨 === "겹침" ? "" : d.e, 가린까닭(d))).join("") : w.단점.map(d => 근거(d)).join("")}${w.뺀.map(d => 근거(d, "", 뺀말)).join("")}${w.한곳 && !선물 ? `<p class="only">${esc(w.한곳)}</p>` : ""}
<div class="shop"><a class="search" href="${esc(값주소(w))}" target="_blank" rel="noopener">가격 찾아보기 ${밖}</a></div></article>`; }).join("");
    const 뺀글 = v => v.map(i => { const 비 = s.cut.includes(i + "_s"); return `<article><h3>${표(s.ids.indexOf(i) + 1)}<span>${esc(물[i].이름)}${꼴(물[i])}</span></h3>${뺀줄(s, i).map(d => 근거(d, 선물 ? d.g : d.e, 비 ? "비슷해서 뺐어요" : "")).join("")}</article>`; }).join("");
    const 비뺀 = 더뺀.map(x => x[0]).sort((a, b) => a - b), 나간것 = 번 ? "" : 뺀글(선물 ? 나간 : s.ids.filter(i => 뺌(s, i)));
    const 안물은 = 선물 ? 모두.filter(i => !보낼.includes(i)) : [];
    const 갈 = 선물 ? [] : [...new Map(나간.flatMap(i => 물[i].단점.filter((_, j) => s.cut.includes(i + "_" + j)).flatMap(d => d.갈)))];
    return `<div class="result"><h1${한말 ? ' class="summary"' : ""}>${첫말}</h1>${한말}${알림}${비상자}${없음}${한말 && 남은.length ? `<h2 class="sectionHead">남은 ${esc(q.주제)} ${남은.length}개</h2>` : ""}
${남은것 ? `<section class="book" aria-label="남은 물건">${남은것}</section>` : ""}
${나간것 ? `<h2 class="sectionHead">${선물 ? 이가 + " 뺀 물건의 원래 말" : 받음 ? "보낸 분이 뺀 물건" : "내가 뺀 물건"}</h2><section class="book muted">${나간것}</section>` : ""}
${선물 && 비뺀.length ? `<h2 class="sectionHead">비슷해서 뺀 물건의 원래 말</h2><section class="book muted">${뺀글(비뺀)}</section>` : ""}
${안물은.length ? `<section class="buyer"><h2>여쭤보지 않은 물건 ${안물은.length}개</h2><p>${who}께서 답하시기 어려운 말만 있어서 뺐어요.</p>${안물은.map(i => `<article><h3>${esc(물[i].이름)}${꼴(물[i])}</h3>${[...물[i].단점, ...물[i].뺀].map(d => 근거(d, undefined, 가린까닭(d))).join("")}</article>`).join("")}</section>` : ""}
${갈.length ? `<p class="hint kinds">같은 종류의 단점이 붙은 다른 물건: ${갈.map(([k, n]) => `<a href="${root}con/${k}/">${esc(n)}</a>`).join(" · ")}</p>` : ""}
<p class="end">AI가 한 말이라 틀릴 수 ${남은.length ? "있고, 남은 물건에도 AI가 말하지 않은 단점이 있을 수 " : ""}있어요. 사기 전에 상품 설명에서 한 번 더 확인해 주세요.${주 && (오늘() - new Date(주)) / 하루 >= 7 ? " AI의 답은 매주 바뀌어서, 「답 원문」을 열면 새 주 답이 나와 이 문장이 안 보일 수 있어요." : ""}</p>
${남겼나 ? "" : '<p class="note">이 기기에서 기록을 저장할 수 없어요. 다시 보려면 이 주소를 보관해 주세요.</p>'}
<div class="actions">${선물 && 미 ? "" : 선물 ? 단추("editAgain", "다시 여쭤보기", "link") + (번 ? 단추("revise", "번호 다시 고르기", "link") : 단추("manual", "번호로 답 넣기", "link")) : 받음 ? 단추("mine", "나도 골라 보기", "link") : 단추("revise", "다시 고르기", "link") + 단추("send", "이 결과 보내기", "link") + 단추("save", "그림으로 저장", "link")}<a class="link" href="${root}">처음으로</a></div>
<p class="note" id="status" role="status">${s.p !== "d" || !나간.length ? "" : 기억됨 ? "싫다고 한 말은 이 기기에만 기억해 둬요. 첫 화면에서 지울 수 있어요." : "이 기기에 저장할 수 없어요. 다시 보려면 이 주소를 보관해 주세요."}</p>
${!선물 && 남은.length ? `<section class="keep"><h2>단점을 알고 산다는 각서</h2><p class="sub">살 물건을 정했으면 눌러 주세요. 서명해서 남기고, 반품 기한이 끝나기 이틀 전에 다시 볼 수 있어요.</p>${남은.map(i => 단추("vow", `<b>${esc(물[i].이름)}</b><span>각서 쓰기 ${다음}</span>`, "row", `data-i="${i}"`)).join("")}</section><section id="done" class="done" hidden aria-live="polite"></section>` : ""}</div>`;
  };

  const 안내 = () => {
    머리글();
    if (s.p === "who") return q.선물 ? `<h1>누구께 여쭤볼까요?</h1><p class="sub">${esc(q.주제)}의 단점만 보여 드리고 싫은 것을 여쭤봐요. 이름과 값은 가려요.</p><div class="mt">${(q.부모 ? [["mom", "엄마"], ["dad", "아빠"]] : []).map(([할, n]) => 단추(할, `<b>${n}</b><span>${n}께 물어보기 ${화살}</span>`, "row")).join("")}${단추("other", `<b>다른 분</b><span>이름 적고 물어보기 ${화살}</span>`, "row")}</div>` : `<div class="empty"><h1>이 물건은 내가 쓸 때만 고를 수 있어요</h1><a class="primary" href="${root}${q.k}/">직접 고르기</a></div>`;
    if (s.p === "none") return `<div class="empty"><h1>받은 답이 여기서 열려요</h1><p>카톡으로 받은 주소를 끝까지 눌러 열어 주세요.</p><a class="primary" href="${root}">처음부터 고르기</a></div>`;
    const 옛 = s.p === "stale";
    return `<div class="empty"><h1>${옛 ? 알림말["주소가 옛것일 때"] : 알림말["주소가 잘렸을 때"]}</h1><p>${옛 ? 집 === "self" ? "전에 본 문장이나 번호가 지금과 다를 수 있어요. 새로 골라 주세요." : "지금 번호와 전에 본 물건이 다를 수 있어요. 새 주소로 다시 여쭤보세요." : "받은 주소를 끝까지 복사해 열어 주세요."}</p>${집 === "self" ? 단추("mine", "여기서 다시 고르기", "primary") : `<a class="primary" href="${root}">처음부터 고르기</a>`}</div>`;
  };

  const 그리 = (그대로 = false, 적기 = true) => {
    if (창.open) 창.close();
    const 자리 = scrollY, 화면 = { s: 고르기, p: 고르기, e: 보낼물건, r: 보낼답, n: 번호로, d: 결과, x: 결과, a: 결과, m: 결과 }[s.p] || 안내;
    앱.classList.toggle("still", 그대로); 앱.innerHTML = 화면(적기); 앱.insertAdjacentHTML("afterbegin", 미줄());
    document.title = ({ e: "선물할 분께 여쭤보기", p: "싫은 것만 눌러 주세요", r: "답 보내기", n: "번호로 답 넣기", d: "고른 결과", x: "받은 결과", a: "답이 왔어요", m: "답이 왔어요", stale: "주소 확인", broken: "주소 확인" }[s.p] || "") + " | 다만,";
    if (s.p === "s" || s.p === "who" || s.p === "none") document.title = 첫제목;
    document.body.classList.toggle("picking", "sp".includes(s.p));
    if (이웃) 이웃.hidden = s.p !== "s";
    if (s.p === "e") 보낼맞춤();
    if (재는이) 재는이.disconnect();
    const 붙 = $(".dock", 앱), 재기 = () => document.documentElement.style.setProperty("--room", 붙 && getComputedStyle(붙).position === "fixed" ? 붙.offsetHeight + 8 + "px" : "0px");
    재기(); if (붙 && typeof ResizeObserver !== "undefined") { 재는이 = new ResizeObserver(재기); 재는이.observe(붙); }
    if (!그대로) $("main").focus({ preventScroll: true });
    scrollTo(0, 그대로 ? 자리 : 0);
  };

  // 새 복사 기능이 막힌 곳(카톡 안 브라우저)에서 쓰는 옛 방법
  const 옛복사 = 글 => { const t = 만들("textarea", { value: 글, readOnly: true }); t.style.cssText = "position:fixed;top:0;left:0;opacity:0"; document.body.append(t); t.focus({ preventScroll: true }); t.select(); t.setSelectionRange(0, 글.length); let 됨 = false; try { 됨 = document.execCommand("copy"); } catch {} t.remove(); return 됨; };
  const 보내기 = async () => {
    const 내 = s.p === "d", 답 = s.p === "r", 알 = $("#status"), 누른 = $("#share") || $('[data-act="send"]');
    const url = 내 ? 온주소0({ ...s, p: "x" }) : 답 ? 온주소("answer", { ...s, p: "a" }) : 온주소("ask", { ...s, p: "p", by: s.by.trim() });
    const 글 = 내 ? `${q.주제} ${물.length}개를 이름을 가리고 단점만 보고 골랐어요. ${남(s).length ? `${남(s).length}개가 남았어요.` : "하나도 안 남았어요."}` : 답 ? [답글(), s.no ? "" : 식구(s.who) ? "물건 이름은 여기서 열려" : "물건 이름은 여기서 열려요"].filter(Boolean).join("\n") : 쓴말().trim();
    const 온 = [글, url].filter(Boolean).join("\n"); // 나눠 넘기면 받는 앱이 말이나 주소 하나만 가져갈 수 있어 글 하나로 넘긴다. 주소는 맨 끝
    if (보낼수있나()) {
      try { await navigator.share({ text: 온 }); 알.textContent = "다시 보내려면 위 단추를 눌러 주세요."; const 옆 = $("#sent"); if (옆) 옆.textContent = ""; return; }
      catch (x) {
        if (x.name === "AbortError") return;
        공유막힘 = true; if (!내) 누른.textContent = 보낼글(답 ? s.by : ""); 알.textContent = "공유가 어려워요. 복사한 뒤 카톡에 붙여 넣어 주세요."; if (!내) return;
      }
    }
    let 됨 = false;
    try { await navigator.clipboard.writeText(온); 됨 = true; } catch { 됨 = 옛복사(온); 누른.focus({ preventScroll: true }); }
    if (됨 && !내) { 누른.classList.add("done"); 누른.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.6 4.6L19 7.6"/></svg>복사했어요'; }
    if (됨) 알.textContent = 카톡안 ? "복사했어요. 이 창을 닫고 대화방에 길게 눌러 붙여 넣어 주세요." : 답 ? `복사했어요. 이제 ${와(s.by)}의 카톡에 붙여 넣어 주세요.` : "복사했어요. 카톡 대화창에 붙여 넣어 주세요.";
    else { 띄움("직접 복사해 주세요", '<p>아래 글을 길게 눌러 모두 복사한 뒤 카톡에 붙여 넣어 주세요.</p><textarea readonly class="mt" id="copy" rows="6" aria-label="복사할 말과 주소"></textarea>'); const 칸 = $("#copy"); 칸.value = 온; 칸.focus(); 칸.select(); }
  };
  const 온주소0 = 새 => location.href.split("#")[0] + 새김(새);
  const 저장 = async () => { const 알 = $("#status"); try { 내리(await 한장그림(q.주제, s.ids.filter(i => 뺌(s, i)).map(i => ({ ...물[i], 단점: 뺀줄(s, i), 뺀: [] })), 남(s).map(i => 물[i])), "고른-결과.png"); 알.textContent = "그림을 저장했어요."; } catch { 알.textContent = "그림을 만들지 못했어요. 화면을 캡처해 두세요."; } };
  const 옮김 = (어디, 새, 미리) => { try { if (미리) sessionStorage.setItem(미칸, 새김(새)); } catch {} location.href = 길(어디, 새); };
  const 묻기 = who => 감({ ...물을상태(who, q.v, s.p === "e" ? s.ids : 보낼), ...(s.p === "e" && 식구(who) === 식구(s.who) ? { by: s.by } : {}) });
  const 비바꿈 = (cut, 갈곳) => { s.cut = cut; 맞춤(); 그리(true); const v = $$(갈곳, 앱); (v.find(x => x.dataset.act === "like-one") || v[0]).focus({ preventScroll: true }); };
  const 할일 = {
    preview: () => 감({ ...s, p: "p", by: s.by.trim(), cut: [], no: false, say: "" }, true),
    preAnswer: () => 옮김("answer", { ...s, p: "a" }, true),
    preBack: () => { const 새 = { ...s, p: "e", cut: [], no: false, say: "" }; 집 === "ask" ? 감(새, false) : 옮김("ask", 새); },
    include: b => { const i = +b.dataset.i; s.ids = s.ids.includes(i) ? s.ids.filter(x => x !== i) : [...s.ids, i].sort((a, c) => a - c); 맞춤(); $("#list").innerHTML = 보낼목록(); 보낼맞춤(); $(`#list [data-i="${i}"]`).focus({ preventScroll: true }); },
    share: 보내기, send: 보내기, save: 저장,
    manual: () => 옮김("answer", { ...s, p: "n", by: s.by.trim(), cut: [], no: false, say: "" }),
    editAgain: () => 옮김("ask", { ...s, p: "e", cut: [], no: false, say: "" }),
    choose: b => { const k = b.dataset.key; s.cut = s.cut.includes(k) ? s.cut.filter(x => x !== k) : [...s.cut, k]; 맞춤(); 고른뒤(); }, number: b => 할일.choose(b),
    quotes: () => { 원말 = !원말; 그리(true); $('[data-act="quotes"]').focus({ preventScroll: true }); },
    decline: () => 감({ ...s, p: "r", no: true }),
    finish: () => s.p === "p" && !s.cut.length ? 띄움("싫은 것이 하나도 없으세요?", 단추("sayOk", `<b>네, 다 괜찮아요</b>${다음}`, "row") + 단추("sayPick", `<b>잘 모르겠으니 골라 주세요</b>${다음}`, "row") + 단추("close", "조금 더 볼게요", "link mt")) : 감({ ...s, p: { s: "d", p: "r", n: "m" }[s.p] }),
    sayOk: () => { 창.close(); 감({ ...s, p: "r", say: "ok" }); }, sayPick: () => { 창.close(); 감({ ...s, p: "r", say: "pick" }); },
    self: () => { location.href = `${root}${q.k}/`; },
    "like-one": b => 비바꿈([...s.cut, b.dataset.i + "_s"], `[data-act="like-one"], [data-act="like-undo"][data-i="${b.dataset.i}"]`),
    "like-all": () => 비바꿈([...s.cut, ...비슷(s).map(([i]) => i + "_s").filter(x => !s.cut.includes(x))], '[data-act="like-undo"]'),
    "like-undo": b => 비바꿈(s.cut.filter(x => x !== b.dataset.i + "_s"), `[data-act="like-one"][data-i="${b.dataset.i}"]`),
    revise: () => 감({ ...s, p: 집 === "self" ? "s" : s.p === "m" ? "n" : "p", cut: 누른것만(s), no: false, say: "" }),
    mine: () => 감({ p: "s", v: q.v, ids: 모두, cut: [] }),
    person: () => 띄움("누구께 여쭤볼까요?", (q.부모 ? 단추("mom", `<b>엄마</b>${다음}`, "row") + 단추("dad", `<b>아빠</b>${다음}`, "row") : "") + 단추("other", `<b>다른 분</b>${다음}`, "row") + '<p class="note mt">빼 둔 물건은 그대로 남아요.</p>'),
    mom: () => 묻기("엄마"), dad: () => 묻기("아빠"), other: () => 누구창(묻기),
    vow: b => { const w = 물[+b.dataset.i]; 각서({ ...w, 단점: [...w.단점, ...w.뺀].map(d => [`${d.a}의 답, ${d.주.replace(/^\d+년 /, "")}`, d.t, d.물, d.원]) }); },
  };
  document.addEventListener("click", ev => { const b = ev.target.closest("[data-act]"); if (b && !b.disabled && 할일[b.dataset.act]) 할일[b.dataset.act](b); });
  document.addEventListener("input", ev => { const t = ev.target; if (t.id === "who" || t.id === "by") { if (t.value !== 이름10(t.value)) t.value = 이름10(t.value); } if (s.p === "e" && t.id === "by") { s.by = t.value; 맞춤(); 보낼맞춤(); } if (s.p === "e" && t.id === "msg") { 말쓰기(t.value); 보낼맞춤(); } });

  // 각서는 누른 사람에게만 연다
  const 각서 = w => {
    const 끝 = $("#done"), 날 = 틀(오늘()), 손 = 만들("canvas", { className: "sign", role: "img", "aria-label": "서명하는 자리" });
    const 단점들 = w.단점; // 고를 때 빼 두었던 말도 알고 사는 단점이라 함께 들어 있다
    const 이름줄 = 만들("p", { className: "vow", textContent: `살 물건: ${w.이름}` });
    const 모델 = w.브 && 만들("input", { type: "text", id: "model", maxLength: 40, placeholder: "예: 상품 화면에 적힌 이름", oninput() { 이름줄.textContent = `살 물건: ${온이름()}`; } });
    const 온이름 = () => 모델 && 모델.value.trim() ? `${w.이름} ${모델.value.trim()}` : w.이름;
    const 종이 = 만들("div", { className: "paper" }, 만들("h3", { textContent: "각서" }), 이름줄, 만들("p", { className: "vow", textContent: "사기 전에 아래 단점을 알았습니다." }),
      ...단점들.map(d => 만들("p", {}, `「${d[1]}」`, 출처(d, w.원))),
      만들("p", { textContent: 날.replace(/-/g, ". ") }));
    let 썼 = false;
    const 알림 = 만들("p", { className: "hint", role: "status", textContent: "위 칸에 손가락으로 서명하세요. 서명은 저장하는 그림에만 들어가고, 고른 물건과 단점은 이 기기에만 남습니다." });
    const 받 = 만들("input", { type: "date", id: "got" }); // 손님이 넣지 않은 날짜를 사실처럼 남기지 않으려고 비워 둔다
    const 장 = () => ({ s: w.s, 이름: 온이름(), 주제: w.주제, 원: w.원, 단점: 단점들.map(([a, t, , 원]) => [a, t, 원]), 뜯: w.뜯, 쓴: 날, 받: 받.value });
    const 남기기 = () => { const m = 장(); return 쓰기([m, ...옛().filter(x => x.s !== m.s || x.이름 !== m.이름)]); };
    const 주소 = () => new URL(각주소(장()), location.href).href;
    const 여기 = location.href.split("#")[0], 그림 = () => 굽기(온이름(), 단점들, 날, 썼 ? 손 : null, w.원);
    const 저장 = async () => { try { 내리(await 그림(), "각서.png"); 알림.textContent = 남기기() ? "그림을 저장했습니다. 이 기기의 첫 화면에도 각서를 남겼습니다." : "그림을 저장했습니다."; } catch { 알림.textContent = "그림을 만들지 못했습니다. 화면을 캡처해 두세요."; } };
    const 공유 = async () => {
      남기기();
      try {
        const d = { files: [new File([await 그림()], "각서.png", { type: "image/png" })], text: `${온이름()}의 단점, 알고 삽니다. ${여기}` };
        if (navigator.canShare && navigator.canShare(d)) await navigator.share(d);
        else { await navigator.clipboard.writeText(여기); 알림.textContent = "이 기기에서는 그림을 바로 보낼 수 없어 이 페이지 주소를 복사했습니다."; }
      } catch (x) { if (x.name !== "AbortError") 알림.textContent = "공유하지 못했습니다. 그림으로 저장해서 보내세요."; }
    };
    const 달말 = 만들("p", { className: "hint", role: "status", textContent: "받은 날부터 7일로 잡은 참고 일정입니다. 판매처의 기한을 확인하세요. 이틀 남는 날에 다시 보도록 달력 일정을 만들어 드립니다." + (w.뜯 ? " 이런 물건은 뜯거나 쓰면 안 될 수 있으니 뜯기 전에 한 번 더 생각하세요." : "") });
    const 달력 = () => {
      if (!받.value) { 받.focus(); 달말.textContent = "물건을 받는 날을 먼저 골라 주세요."; return; }
      if (며칠(받.value) < 3) { 달말.textContent = "받은 날부터 5일이 지났습니다. 아래 「그날 볼 페이지 열기」로 지금 바로 다시 보세요."; return; }
      남기기(); const d = 더(new Date(받.value), 5), s = 틀(d).replace(/-/g, ""), 글 = t => t.replace(/([\\,;])/g, "\\$1");
      내리(new Blob([["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//daman//KO", "BEGIN:VEVENT", `UID:${w.s}-${섞은값(w.이름)}-${s}@daman`, `DTSTAMP:${s}T000000Z`, `DTSTART:${s}T200000`, `DTEND:${s}T201500`, `SUMMARY:${글(온이름())} 단점, 참을 만한가`, `DESCRIPTION:${글(`반품을 신청할 수 있는 날이 이틀 남았습니다. ${주소()}`)}`, `URL:${주소()}`, "BEGIN:VALARM", "TRIGGER:PT0M", "ACTION:DISPLAY", "DESCRIPTION:단점 다시 보기", "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""].join("\r\n")], { type: "text/calendar" }), "단점-다시-보기.ics");
      달말.textContent = `${읽(d)} 저녁 8시 일정 파일을 만들었습니다. 7일로 잡은 참고 일정이니 판매처의 기한을 확인하세요. 받은 파일을 열면 달력에 들어갑니다. 파일이 안 보이면 「그날 볼 페이지 열기」를 눌러 그 주소를 남겨 두세요.`;
    };
    const 머리 = 만들("h2", { textContent: "단점을 알고 산다는 각서입니다." });
    끝.hidden = false;
    끝.replaceChildren(머리, ...(모델 ? [만들("label", { htmlFor: "model", textContent: "살 모델 이름 (안 적어도 됩니다)" }), 모델] : []), 종이, 손, 알림,
      만들("div", { className: "btns" }, 만들("button", { type: "button", className: "main", textContent: "그림으로 저장", onclick: 저장 }), 만들("button", { type: "button", textContent: "공유하기", onclick: 공유 }), 만들("button", { type: "button", textContent: "서명 지우기", onclick() { 붓.clearRect(0, 0, 손.width, 손.height); 썼 = false; } })),
      만들("h2", { textContent: "써 보고도 괜찮은지 다시 보기" }), 만들("label", { htmlFor: "got", textContent: "물건을 받는 날 (아직 모르면 비워 두세요)" }), 받, 달말,
      만들("div", { className: "btns" }, 만들("button", { type: "button", className: "main", textContent: "달력에 넣기", onclick: 달력 }), 만들("button", { type: "button", textContent: "그날 볼 페이지 열기", onclick() { 남기기(); location.href = 주소(); } })));
    const 붓 = 손.getContext("2d");
    const 재기 = () => { // 화면을 돌리면 서명 칸을 다시 잰다
      const r = 손.getBoundingClientRect(), 배 = Math.min(3, devicePixelRatio || 1), 폭 = Math.round(r.width * 배); if (폭 === 손.width) return;
      손.width = 폭; 손.height = Math.round(r.height * 배); 붓.scale(배, 배); 붓.lineWidth = 3.2; 붓.lineCap = 붓.lineJoin = "round"; 붓.strokeStyle = "#102e2b";
      if (썼) { 썼 = false; 알림.textContent = "화면 넓이가 바뀌어 서명이 지워졌습니다. 다시 서명해 주세요."; }
    };
    재기(); addEventListener("resize", 재기);
    let 앞 = null; const 자 = ev => { const b = 손.getBoundingClientRect(); return [ev.clientX - b.left, ev.clientY - b.top]; };
    손.onpointerdown = ev => { 손.setPointerCapture(ev.pointerId); 앞 = 자(ev); };
    손.onpointermove = ev => { if (!앞) return; const p = 자(ev); 붓.beginPath(); 붓.moveTo(...앞); 붓.lineTo(...p); 붓.stroke(); 앞 = p; 썼 = true; };
    // 서명만 하고 나가도 각서가 사라지지 않게, 서명한 때 이 기기에 남긴다
    손.onpointerup = 손.onpointercancel = () => { 앞 = null; if (썼 && 남기기()) 알림.textContent = "서명했습니다. 고른 물건과 단점을 이 기기의 첫 화면에 남겼습니다. 서명은 그림으로 저장할 때만 남습니다."; };
    초점(머리); 끝.scrollIntoView({ block: "start" });
  };
  const 다시읽기 = 적기 => { const 앞 = 미; 미 = 미읽기(); if (location.hash === 본 && s && 앞 === 미) return; 본 = location.hash; s = 읽기(본); 그리(false, 적기); };
  addEventListener("popstate", () => 다시읽기(false)); addEventListener("hashchange", () => 다시읽기(false));
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  다시읽기(false); // 주소로 연 결과는 기억에 다시 적지 않는다(그 사이 지운 것을 되살리지 않는다)
}
const 접 = (g, t, 폭) => { const o = []; let l = ""; for (const s of t.split(" ")) { const n = l ? l + " " + s : s; if (g.measureText(n).width > 폭 && l) { o.push(l); l = s; } else l = n; } return [...o, l]; };
const 짧주소 = 원 => (원 || "").replace("https://www.", "");
/* 고른 결과 한 장을 그림으로: 남은 물건이 먼저, 크게 */
async function 한장그림(주제, 못, 남) {
  const c = document.createElement("canvas"), g = c.getContext("2d"), F = n => g.font = `800 ${n}px "Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",system-ui,sans-serif`, 줄 = []; c.width = 1080;
  const 넣 = (n, 색, t) => { F(n); 접(g, t, 940).forEach(x => 줄.push([n, 색, x])); };
  넣(34, "#4b6662", 주제); 넣(60, "#102e2b", "이름을 가리고 단점만 보고 골랐습니다"); 줄.push([50]);
  // 문장마다 어느 AI의 몇째 주 답인지 작게 적는다(화면과 같게)
  const 묶 = (머리, v, 색, 크) => { if (!v.length) return; 넣(32, "#b63324", 머리); v.forEach(w => { 넣(크, 색, w.이름); [...w.단점, ...w.뺀].forEach(d => { 넣(36, "#102e2b", `「${d.t}」`); 넣(24, "#4b6662", `${d.a}의 답, ${d.주}` + (d.물 ? ` · 물음: 「${d.물}」` : "")); 넣(22, "#4b6662", 짧주소(d.원)); }); if (w.한곳) 넣(28, "#b63324", w.한곳); 줄.push([30]); }); 줄.push([20]); };
  묶("남은 것", 남, "#102e2b", 64); 묶("싫어서 뺀 것", 못, "#4b6662", 46);
  c.height = Math.max(1350, Math.ceil(줄.reduce((a, [n, 색]) => a + (색 ? n * 1.5 : n), 0)) + 280);
  g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height);
  let y = 110; 줄.forEach(([n, 색, t]) => { if (!색) return y += n; F(n); g.fillStyle = 색; y += n * 1.5; g.fillText(t, 70, y - n * .4); });
  F(40); g.fillStyle = "#b63324"; g.fillText("다만,", 60, c.height - 28); F(26); g.fillStyle = "#4b6662"; g.textAlign = "right"; g.fillText("출처: GenRank.com", 1020, c.height - 30, 760);
  return new Promise(r => c.toBlob(r, "image/png"));
}
async function 굽기(이름, 단점, 날, 손, 원) {
  const c = document.createElement("canvas"), g = c.getContext("2d"), F = n => g.font = `800 ${n}px "Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",system-ui,sans-serif`; c.width = 1080;
  F(44); const 앞 = [...접(g, `살 물건: ${이름}`, 900), "사기 전에 아래 단점을 알았습니다."], 말 = [];
  단점.forEach(([a, t, , 제원]) => { F(50); 말.push(...접(g, `「${t}」`, 900).map(x => [50, "#102e2b", x]), [30, "#4b6662", a], [24, "#4b6662", 짧주소(제원 || 원)]); });
  const 칸 = 84; c.height = Math.max(1350, 칸 * (앞.length + 말.length + 9));
  g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height); g.strokeStyle = "#ccdcd6"; g.lineWidth = 2;
  for (let y = 칸 * 3; y < c.height - 90; y += 칸) { g.beginPath(); g.moveTo(60, y); g.lineTo(1020, y); g.stroke(); }
  g.fillStyle = "#102e2b"; g.textAlign = "center"; F(76); g.fillText("각  서", 540, 150); g.textAlign = "left";
  let y = 칸 * 4 - 22; F(44); 앞.forEach(l => { g.fillText(l, 90, y); y += 칸; }); y += 칸;
  말.forEach(([n, s, l]) => { F(n); g.fillStyle = s; g.fillText(l, 90, y); y += 칸; });
  const 밑 = 칸 * Math.floor((c.height - 90) / 칸) - 22; g.fillStyle = "#102e2b"; F(38); g.fillText(날.replace(/-/g, ". "), 90, 밑);
  if (손) { const h = Math.min(230, 560 * 손.height / 손.width), b = h * 손.width / 손.height; g.drawImage(손, 1020 - b, 밑 - h + 30, b, h); }
  F(40); g.fillStyle = "#b63324"; g.fillText("다만,", 60, c.height - 28); F(26); g.fillStyle = "#4b6662"; g.textAlign = "right"; g.fillText("출처: GenRank.com", 1020, c.height - 30, 760);
  return new Promise(r => c.toBlob(r, "image/png"));
}

/* 각서 다시 보기: 쓴 그대로 이 기기에 남은 것을 먼저 열고, 없으면 지금 자료에서 찾는다 */
const 메 = $("#memo");
if (메) {
  const 상 = $("#memo-state"), 칸 = $("#memo-body");
  const 목록 = () => {
    const v = 옛(); 칸.replaceChildren(); $("h1", 메).textContent = "그 단점, 써 보니 어떤가요?";
    if (!v.length) return 상.replaceChildren("이 기기에 남은 각서가 없습니다. ", 만들("a", { href: root, textContent: "물건 고르러 가기" }));
    상.textContent = "이 기기에 남은 각서입니다. 물건을 누르면 다시 봅니다.";
    칸.append(만들("ul", { className: "memos" }, ...v.map(m => 만들("li", {}, 만들("a", { href: 각주소(m) }, 만들("strong", { textContent: m.이름 }), ` ${남말(m)}`),
      만들("button", { type: "button", className: "redo", textContent: "지우기", "aria-label": `${m.이름} 각서 지우기`, onclick() { 지울까("각서를 지울까요?", `「${esc(m.이름)}」 각서를 이 기기에서 지워요.`, "각서 지우기", () => { 쓰기(옛().filter(x => x.s !== m.s || x.이름 !== m.이름)); 목록(); 초점(상); }); } })))));
  };
  const 보이기 = async () => {
    const [s, 이름, d] = location.hash.slice(1).split("/").map(x => { try { return decodeURIComponent(x); } catch { return ""; } });
    if (!s || !이름) return 목록();
    칸.replaceChildren(); 상.textContent = "각서를 불러오는 중입니다.";
    let m = 옛().find(x => x.s === s && x.이름 === 이름); const 내것 = !!m;
    if (!m) {
      const 늦 = setTimeout(() => 상.textContent = 알림말["자료가 4초 넘게 안 올 때"], 4000);
      try { const r = await fetch(root + "data.json"); if (!r.ok) throw 0; const q = (await r.json())[s], w = q && q.물건.filter(x => 이름.startsWith(x.이름)).sort((a, b) => b.이름.length - a.이름.length)[0]; if (w) m = { s, 이름, 원: q.원, 단점: w.단점, 뜯: q.뜯 }; }
      catch { return 상.replaceChildren(알림말["자료를 못 받았을 때"] + " ", 만들("button", { type: "button", textContent: 알림말["다시 받는 단추"], onclick: 보이기 })); }
      finally { clearTimeout(늦); }
      if (!m) return 상.replaceChildren("이 기기에 남은 각서가 아니고, 지금 자료에도 없는 물건입니다. ", 만들("a", { href: root, textContent: "물건 고르러 가기" }));
    }
    // 받은 날은 손님이 넣은 것만 쓴다. 아직 오지 않은 날이면 「받은」이라고 말하지 않는다
    const 날 = [d, m.받].find(x => x && !isNaN(new Date(x))), 받 = 날 ? new Date(날) : null, 남 = 받 ? 며칠(날) : null, 전 = 남 !== null && 남 > 7, 답 = {};
    상.textContent = `${m.이름}. ` + (!받 ? "받은 날을 아래에 넣으면 반품을 신청할 수 있는 날을 세어 드립니다."
      : 전 ? `아직 받기 전입니다. ${읽(받)}에 받는다면, 인터넷으로 산 물건은 보통 ${읽(더(받, 7))}까지 반품을 신청할 수 있습니다.`
      : 남 < 0 ? `받은 날부터 7일이 지났습니다. 인터넷으로 산 물건의 보통 기한은 ${읽(더(받, 7))}까지였습니다.`
      : `${읽(받)}에 받았다면, 인터넷으로 산 물건은 보통 ${읽(더(받, 7))}까지 반품을 신청할 수 있습니다.`)
      + (m.뜯 ? " 뜯거나 쓴 뒤에는 거절될 수 있습니다." : "") + (내것 ? "" : " 이 기기에서 쓴 각서가 아니어서, 지금 실려 있는 문장을 보여 드립니다.");
    const 날칸 = 만들("input", { type: "date", id: "got", value: 날 || "", onchange() {
      const v = 날칸.value; if (내것) 쓰기(옛().map(x => x.s === s && x.이름 === 이름 ? { ...x, 받: v } : x));
      history.replaceState(null, "", `#${s}/${encodeURIComponent(이름)}/${v}`); 보이기();
    } });
    칸.append(만들("p", { className: "when" }, 만들("label", { htmlFor: "got", textContent: 전 ? "물건을 받는 날 (다르면 고치세요)" : 받 ? "물건을 받은 날 (다르면 고치세요)" : "물건을 받은 날 (받기 전이면 받을 날)" }), 날칸));
    $("h1", 메).textContent = 전 || m.뜯 ? "그 단점, 다시 봐도 괜찮은가요?" : "그 단점, 써 보니 어떤가요?";
    const 결 = 만들("section", { className: "done", hidden: true, "aria-live": "polite" });
    m.단점.forEach(([a, t, 원], k) => {
      const 단 = 만들("div", { className: "act" });
      [[전 || m.뜯 ? "다시 봐도 참을 만해요" : "써 보니 참을 만해요", 1], ["못 참겠어요", 0]].forEach(([x, v]) => 단.append(만들("button", { type: "button", textContent: x, "aria-pressed": "false", onclick() { 답[k] = v; [...단.children].forEach(b => { b.classList.toggle("main", b === this); b.setAttribute("aria-pressed", b === this); }); 정리(); } })));
      칸.append(만들("div", { className: "item" }, 만들("blockquote", {}, 만들("p", { className: "say", textContent: t }), 만들("footer", {}, 출처([내것 ? `사기 전에 본 ${a}` : a, t, "", 원], m.원))), 단));
    });
    칸.append(결);
    const 정리 = () => {
      if (Object.keys(답).length < m.단점.length) return; 결.hidden = false;
      if (m.단점.every((_, k) => 답[k])) return 결.replaceChildren(만들("h2", { textContent: "잘 고르셨습니다." }), 만들("p", { textContent: 전 ? "다시 봐도 참을 만한 단점입니다. 물건을 받으면 한 번 더 보세요." : m.뜯 ? "알고 산 단점이고, 다시 봐도 참을 만했습니다. 편하게 쓰세요." : "알고 산 단점이고, 써 보니 참을 만했습니다. 편하게 쓰세요." }));
      const 글 = 만들("textarea", { "aria-label": "판매자에게 보낼 말", value: 전 ? `안녕하세요. 아직 받기 전인 ${m.이름} 주문을 취소하고 싶습니다.\n주문번호: \n사유: 단순 변심\n이미 보내셨다면 반품(청약철회) 방법을 알려 주세요.`
        : `안녕하세요. ${받 ? 읽(받) + "에 받은 " : ""}${m.이름} 반품(청약철회)을 신청합니다.\n주문번호: \n사유: 단순 변심\n보낼 주소와 배송비를 알려 주세요.` });
      const 말 = 만들("p", { className: "hint", role: "status", textContent: 전 ? "판매자가 보내기 전인지에 따라 취소나 반품으로 갈립니다. 이미 받았다면 위에서 받은 날을 고치세요." : "단순 변심이면 돌려보내는 배송비는 보통 산 사람이 냅니다. 많이 쓰면 거절될 수 있으니 지금부터는 쓰지 말고 포장을 챙겨 두세요." });
      결.replaceChildren(만들("h2", { textContent: 남 === null || 남 >= 0 ? "판매자에게 이렇게 보내세요." : "7일이 지나 거절될 수 있지만 물어볼 수는 있습니다." }), 글,
        만들("div", { className: "btns" }, 만들("button", { type: "button", className: "main", textContent: "복사하기", async onclick() {
          try { await navigator.clipboard.writeText(글.value); 말.textContent = "복사했습니다. 물건을 산 곳의 문의 칸에 붙여 넣으세요."; } catch { 글.select(); 말.textContent = "글을 골라 두었습니다. 길게 눌러 복사하세요."; }
        } })), 말);
      결.scrollIntoView({ block: "nearest" });
    };
  };
  addEventListener("hashchange", 보이기); 보이기();
}
})();
