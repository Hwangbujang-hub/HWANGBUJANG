#!/usr/bin/env python3
"""수시 예비번호 조회 페이지의 충원 발표 점검 도우미.
기준 자료는 susi-yebi-lookup.html 안의 CW_SCHED/CW_ACT 이고, 저장할 때 data/*.json 도 함께 맞춘다.

  python3 -I tools/cw.py due [--now 2026-12-24T12:00]    지금 확인할 (대학, 차수) 목록(밀린 것 모두)
  python3 -I tools/cw.py slot [--now 2026-12-26T10:10]   이 시간에 발표한 대학만(+한 시간 전 발표 중 아직 못 넣은 대학)
  python3 -I tools/cw.py units "대학명"                    페이지의 전형유형|전형명|모집단위 표기
  python3 -I tools/cw.py save "대학명" "차수" 파일.json    {"유형|전형명|모집단위": 인원, "예비 12번까지", 또는 세부전공별 "컴퓨터과학과 7명 · 인공지능학과 6명"}
                                                          (2차 이후를 저장할 때 1차 숫자가 없으면 1차는 저절로 지워지고, 1차를 저장하면 되살아난다)
  python3 -I tools/cw.py none "대학명" "차수"              확인했으나 공개된 학과별 자료 없음(이 차수만)
  python3 -I tools/cw.py closed "대학명"                   개별 조회만 하는 대학(남은 차수 모두 점검 제외)
  python3 -I tools/cw.py fail "대학명" "차수"              브라우저로도 못 읽음 기록(5번이면 목록에서 빠짐)
  python3 -I tools/cw.py why "대학명" open|block|wait|-     결과를 볼 수 없는 이유(open 현황글은 있으나 못 옮김, block 자동접속 불가, wait 현황글 아직 없음, - 지움)
  python3 -I tools/cw.py rounds "대학명" 파일.json 공지URL  공지로 확인한 일정 교체
  python3 -I tools/cw.py drop "대학명" "차수"              일정에서 이 차수를 지움(인원이 기록된 차수는 지우지 않음)
  python3 -I tools/cw.py pc                                PC 크롬으로 볼 목록(실패한 차수, 일정이 빈 대학)
  python3 -I tools/cw.py table                             발표 시각 순 일정표 data/cw_timetable.csv 다시 만들기(기록할 때마다 저절로 갱신)
  python3 -I tools/cw.py verify                            페이지 자료가 깨지지 않았는지 확인
"""
import csv, io, json, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "susi-yebi-lookup.html"
KST = timezone(timedelta(hours=9))
START = datetime(2026, 12, 23, 17, 0, tzinfo=KST)
END = datetime(2026, 12, 31, 0, 0, tzinfo=KST)

def find(h, name):
    key = f"const {name} = "
    if h.count(key) != 1: sys.exit(f"{name} 위치를 찾지 못했습니다")
    i = h.index(key) + len(key)
    v, n = json.JSONDecoder().raw_decode(h[i:])
    return v, i, i + n

def load():
    h = PAGE.read_text(encoding="utf-8")
    return h, find(h, "D")[0], find(h, "CW_SCHED")[0], find(h, "CW_ACT")[0]

def store(h, S, A):
    (ROOT / "data" / "cw_timetable.csv").write_text(table(S, A, count(find(h, "D")[0])), encoding="utf-8")
    for name, v in (("CW_SCHED", S), ("CW_ACT", A)):
        _, a, b = find(h, name)
        h = h[:a] + json.dumps(v, ensure_ascii=False).replace("</", "<\\/") + h[b:]
    now = datetime.now(KST)  # 화면의 "충원 발표 확인일"을 저장한 날짜로 맞춘다
    h = re.sub(r"(충원 발표 확인일 )\d{4}년 \d{1,2}월 \d{1,2}일", lambda m: f"{m[1]}{now.year}년 {now.month}월 {now.day}일", h)
    PAGE.write_text(h, encoding="utf-8")
    for f, v in (("cw_schedule", S), ("cw_actual", A)):
        (ROOT / "data" / f"{f}.json").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")

def when(r):  # 시각이 없는 차수는 그날 18시에 확인
    return datetime.fromisoformat(f"{r['d']}T{r['t'] or '18:00'}:00+09:00")

def table(S, A, rows):  # 발표 시각 순서로 펼친 일정표(엑셀로 열 수 있는 CSV)
    f = io.StringIO(); w = csv.writer(f, lineterminator="\n")
    w.writerow(["발표일", "요일", "발표시각", "점검시각", "대학", "차수", "발표방법", "상태"])
    L = []
    for u, s in S.items():
        if u not in rows: continue
        for r in s["rounds"]:
            if "마감" in r["r"]: continue
            k = f"{u}|{r['r']}"; t = when(r); web = r["m"] != "phone"
            st = ("숫자 입력" if any(r["r"] in v for x, v in A.items() if x.startswith(u + "|")) else "확인함(숫자 공개 없음)" if k in A.get("_done", [])
                  else "개별 조회만" if u in A.get("_closed", []) else "전화 통보" if not web else f"못 읽음 {A['_fail'][k]}회" if k in A.get("_fail", {}) else "")
            L.append((t, -rows[u], u, [r["d"], "월화수목금토일"[t.weekday()], r["t"] or "미정", f"{t + timedelta(minutes=10):%H:%M}" if web else "", u, r["r"], "홈페이지" if web else "전화", st]))
    for x in sorted(L, key=lambda x: x[:3]): w.writerow(x[3])
    return "\ufeff" + f.getvalue()

def count(D):
    n = {}
    for r in D["rows"]: n[r[0]] = n.get(r[0], 0) + 1
    return n

def need(S, u, r=None):
    if u not in S: sys.exit(f"일정에 없는 대학: {u}")
    if r is not None and r not in [x["r"] for x in S[u]["rounds"]]:
        sys.exit(f"{u}에 없는 차수: {r} / 있는 차수: {[x['r'] for x in S[u]['rounds']]}")

def done(A, u, r):
    L = A.setdefault("_done", [])
    if f"{u}|{r}" not in L: L.append(f"{u}|{r}")

FIRST = re.compile(r"(?<!\d)1차")

def drop_empty_first(S, A, u, r):
    """2차 이후 숫자를 넣을 때 1차 숫자가 없으면 1차를 일정에서 뺀다(사용자 요청). 뺀 차수는 _dropped 에 두고, 나중에 1차 숫자를 저장하면 되살린다."""
    L = S[u]["rounds"]; i = [x["r"] for x in L].index(r)
    if FIRST.search(r): return
    for x in L[:i]:
        if FIRST.search(x["r"]) and not any(x["r"] in v for k, v in A.items() if k.startswith(u + "|")):
            L.remove(x); S[u].setdefault("_dropped", []).append(x); print("숫자가 없는 1차를 지움:", u, x["r"])
            A.get("_fail", {}).pop(f"{u}|{x['r']}", None); A["_done"] = [d for d in A.get("_done", []) if d != f"{u}|{x['r']}"]
            return

def restore(S, u, r):
    for x in S.get(u, {}).get("_dropped", []):
        if x["r"] == r:
            S[u]["_dropped"].remove(x); S[u]["rounds"].insert(0, x)
            if not S[u]["_dropped"]: del S[u]["_dropped"]
            return

def main(a):
    if not a: sys.exit(__doc__)
    h, D, S, A = load()
    c = a[0]
    if c == "due":
        now = datetime.now(KST)
        if "--now" in a: now = datetime.fromisoformat(a[a.index("--now") + 1]).replace(tzinfo=KST)
        out = []
        if START <= now < END:
            rows = {}
            for r in D["rows"]: rows[r[0]] = rows.get(r[0], 0) + 1
            for u, s in S.items():
                if u not in rows or u in A.get("_closed", []): continue
                L = [r["r"] for r in s["rounds"] if r["m"] != "phone" and "마감" not in r["r"]
                     and when(r) + timedelta(minutes=20) <= now
                     and f"{u}|{r['r']}" not in A.get("_done", []) and A.get("_fail", {}).get(f"{u}|{r['r']}", 0) < 5]
                if L: out.append({"대학": u, "차수": L, "학과수": rows[u], "kind": s.get("kind"), "board": s.get("board"), "source": s.get("source")})
            out.sort(key=lambda x: -x["학과수"])
        print(json.dumps({"지금": now.strftime("%Y-%m-%d %H:%M"), "대학수": len(out), "목록": out}, ensure_ascii=False, indent=1))
        return
    if c == "slot":
        # 발표 5분 뒤부터 2시간 10분까지. 매시 10분에 돌면 방금 발표한 대학(신규)과 한 시간 전 발표 중 남은 대학(재확인)만 나온다.
        now = datetime.now(KST)
        if "--now" in a: now = datetime.fromisoformat(a[a.index("--now") + 1]).replace(tzinfo=KST)
        rows, out = count(D), []
        for u, s in S.items():
            if u not in rows or u in A.get("_closed", []): continue
            L = [r for r in s["rounds"] if r["m"] != "phone" and "마감" not in r["r"] and when(r) + timedelta(minutes=5) <= now
                 and f"{u}|{r['r']}" not in A.get("_done", []) and A.get("_fail", {}).get(f"{u}|{r['r']}", 0) < 5]
            ages = [now - when(r) for r in L if now - when(r) < timedelta(minutes=130)]
            if START <= now < END and ages:
                out.append({"대학": u, "구분": "신규" if min(ages) < timedelta(minutes=65) else "재확인", "차수": [r["r"] for r in L], "학과수": rows[u],
                            "kind": s.get("kind"), "board": s.get("board"), "source": s.get("source")})
        out.sort(key=lambda x: (x["구분"] != "신규", -x["학과수"]))
        print(json.dumps({"지금": now.strftime("%Y-%m-%d %H:%M"), "대학수": len(out), "목록": out}, ensure_ascii=False, indent=1))
        return
    if c == "table":
        (ROOT / "data" / "cw_timetable.csv").write_text(table(S, A, count(D)), encoding="utf-8"); print("저장됨: data/cw_timetable.csv")
        return
    if c == "pc":
        rows = {}
        for r in D["rows"]: rows[r[0]] = rows.get(r[0], 0) + 1
        now = datetime.now(KST); F, M = {}, []
        if START <= now < END or "--force" in a:
            for k in A.get("_fail", {}):
                u, r = k.split("|", 1)
                if k not in A.get("_done", []) and u in S and u not in A.get("_closed", []) and r in [x["r"] for x in S[u]["rounds"]]:
                    F.setdefault(u, []).append(r)
            M = sorted(({"대학": d["n"], "학과수": rows[d["n"]], "입학처": d["u"]} for d in D["dirs"] if d["n"] in rows and d["n"] not in S), key=lambda x: -x["학과수"])
        print(json.dumps({"읽지못한결과": [{"대학": u, "차수": L, "board": S[u].get("board"), "source": S[u].get("source")} for u, L in F.items()], "일정없는대학": M}, ensure_ascii=False, indent=1))
        return
    if c == "units":
        need(S, a[1])
        print("\n".join(sorted({f"{r[1]}|{r[2]}|{r[3]}" for r in D["rows"] if r[0] == a[1]})))
        return
    if c == "verify":
        bad = [k for k in A if not k.startswith("_") and len(k.split("|")) != 4]
        for u, s in S.items():
            for r in s["rounds"]:
                if not re.fullmatch(r"202[67]-\d\d-\d\d", r["d"]) or not re.fullmatch(r"(\d\d:\d\d)?", r["t"]) or r["m"] not in ("web", "phone", ""): bad.append(u)
        print("errors", bad, "| 대학", len(S), "| 인원 기록", len([k for k in A if not k.startswith('_')]))
        sys.exit(1 if bad else 0)
    if c in ("none", "fail") and len(a) > 2 and any(x["r"] == a[2] for x in S.get(a[1], {}).get("_dropped", [])):
        print("이미 지운 1차라 기록하지 않음:", a[1], a[2]); return
    if c == "save":
        u, r = a[1], a[2]; restore(S, u, r); need(S, u, r)
        new = json.loads(Path(a[3]).read_text(encoding="utf-8"))
        ok = {f"{x[1]}|{x[2]}|{x[3]}" for x in D["rows"] if x[0] == u}
        if not new: sys.exit("내용이 없습니다. 자료가 없으면 none 을 쓰세요")
        for k, v in new.items():
            if k not in ok: sys.exit(f"페이지에 없는 표기: {k} (아무것도 저장하지 않음)")
            # 세부전공별 인원(학부 통합모집 단위): "컴퓨터과학과 7명 · 인공지능학과 6명"
            if not (type(v) is int and 0 <= v <= 500 or isinstance(v, str) and (re.fullmatch(r"예비 \d{1,3}번까지", v)
                    or re.fullmatch(r"[가-힣A-Za-z]+ \d{1,3}명( · [가-힣A-Za-z]+ \d{1,3}명)+", v)
                    or re.fullmatch(r"[가-힣A-Za-z()]+ (예비 \d{1,3}번까지|충원 없음)( · [가-힣A-Za-z()]+ (예비 \d{1,3}번까지|충원 없음))*", v))):
                sys.exit(f"값이 잘못됨: {k} = {v!r}")
        for k, v in new.items(): A.setdefault(f"{u}|{k}", {})[r] = v
        drop_empty_first(S, A, u, r)
        done(A, u, r); A.get("_why", {}).pop(u, None)
    elif c == "none":
        need(S, a[1], a[2]); done(A, a[1], a[2]); A.get("_why", {}).pop(a[1], None)
    elif c == "why":
        need(S, a[1]); W = A.setdefault("_why", {})
        if a[2] not in ("open", "block", "wait", "-"): sys.exit("이유는 open, block, wait, - 중 하나")
        if a[2] == "-": W.pop(a[1], None)
        else: W[a[1]] = a[2]
    elif c == "closed":
        need(S, a[1]); L = A.setdefault("_closed", []); a[1] in L or L.append(a[1])
    elif c == "fail":
        need(S, a[1], a[2]); F = A.setdefault("_fail", {}); k = f"{a[1]}|{a[2]}"; F[k] = F.get(k, 0) + 1
    elif c == "drop":
        u, r = a[1], a[2]; need(S, u, r)
        if any(r in v for k, v in A.items() if k.startswith(u + "|")): sys.exit("인원이 기록된 차수라 지우지 않습니다")
        if len(S[u]["rounds"]) < 2: sys.exit("하나뿐인 차수는 지우지 않습니다")
        S[u].setdefault("_dropped", []).extend(x for x in S[u]["rounds"] if x["r"] == r)
        S[u]["rounds"] = [x for x in S[u]["rounds"] if x["r"] != r]
        A.get("_fail", {}).pop(f"{u}|{r}", None); A["_done"] = [x for x in A.get("_done", []) if x != f"{u}|{r}"]
    elif c == "rounds":
        if a[1] not in {d["n"] for d in D["dirs"]}: sys.exit(f"페이지에 없는 대학: {a[1]}")
        S.setdefault(a[1], {"board": None}); rs = json.loads(Path(a[2]).read_text(encoding="utf-8"))
        if not rs or len({r["r"] for r in rs}) != len(rs): sys.exit("차수가 없거나 겹칩니다")
        for r in rs:
            if set(r) != set("rdtm") or not re.fullmatch(r"2026-12-(2[3-9]|3[01])", r["d"]) or not re.fullmatch(r"(\d\d:\d\d)?", r["t"]) or r["m"] not in ("web", "phone", ""):
                sys.exit(f"일정 형식 오류: {r}")
        S[a[1]].pop("_dropped", None); S[a[1]].update(rounds=rs, source=a[3], kind="ok", basis="공지", checked=datetime.now(KST).strftime("%Y-%m-%d"))
    else: sys.exit(__doc__)
    store(h, S, A); print("저장됨:", *a[:3])

main(sys.argv[1:])
