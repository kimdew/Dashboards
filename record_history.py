#!/usr/bin/env python3
"""대시보드 최저가 이력 누적 스크립트.

`index.html`의 `Last updated` 시각과 58개 `tr.row`(단지·평형별 최저 매물가)를 읽어,
같은 내용의 최저가 시계열을 ① `price-history.json` 파일과 ② `index.html` 안의
`<script type="application/json" id="price-history">` 블록에 똑같이 기록한다.
(정적 HTML 사본을 file:// 로 열어도 차트가 보이도록 fetch 대신 인라인 임베드)

사용법:
    python3 record_history.py            # 현재 index.html 기준으로 1포인트 추가
    python3 record_history.py --dry-run  # 파일은 쓰지 않고 결과만 확인

점검 실행(action.md 5단계)에서 대시보드를 갱신한 뒤 한 번 돌리면 자동 누적된다.
이 스크립트는 대화 기록을 다시 긁지 않고 index.html(및 price-history.json)만 본다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "index.html"
HIST_FILE = ROOT / "price-history.json"
COPIES = [
    ROOT / "real-estate-dashboard-2026-11-27.html",
    ROOT.parent.parent / "real-estate-dashboard-2026-11-27.html",
]
KST = ZoneInfo("Asia/Seoul")

INLINE_RE = re.compile(
    r'(<script type="application/json" id="price-history">)(.*?)(</script>)', re.S
)

REGION_LABEL = {
    "suseo": "강남 수서",
    "gangnam-suseo": "강남 수서",
    "gangnam-ilwon": "강남 일원",
    "songpa-munjeong": "송파 문정",
    "bundang-imae": "분당 이매",
    "bundang-yatap": "분당 야탑",
    "bundang-migeum": "분당 미금",
    "suji": "용인 수지",
}


def parse_price(txt: str | None) -> int | None:
    """'19억 5,000' → 195000(만원). '매물 없음' → None."""
    if not txt:
        return None
    m = re.search(r"(\d+)억(?:\s*([\d,]+))?", txt)
    if not m:
        return None
    man = int(m.group(2).replace(",", "")) if m.group(2) else 0
    return int(m.group(1)) * 10000 + man


def parse_area(ty: str | None) -> int | None:
    """'아파트 · 27개동 · 91 / 73.25㎡' → 91 (공급면적 정수부).

    '90·91 / 74·75㎡'처럼 ㎡ 표기 안에 '·'가 있어도 되도록 마지막 ' · ' 뒤만 본다.
    """
    if not ty:
        return None
    part = ty.rsplit(" · ", 1)[-1]
    m = re.search(r"([\d.]+)", part)
    if not m:
        return None
    return int(float(m.group(1)))


def parse_deal(txt: str | None) -> int | None:
    """최근 실거래 첫 건('16억 5,000')을 만원 단위로."""
    return parse_price(txt)


def parse_dashboard(html: str) -> tuple[str | None, list[dict]]:
    """index.html 한 장에서 (Last updated 'MM-DD HH:MM', rows 목록)을 뽑는다."""
    ts = None
    m = re.search(r"Last updated:\s*\d{4}-(\d{2}-\d{2}) (\d{2}:\d{2}) KST", html)
    if m:
        ts = f"{m.group(1)} {m.group(2)}"

    rows: list[dict] = []
    starts = [mm.start() for mm in re.finditer(r'<tr class="row"', html)]
    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(html)
        block = html[start:end]
        head = re.match(r'<tr class="row"([^>]*)>', block)
        if not head:
            continue
        attrs = head.group(1)
        body = block[head.end():]
        cell = re.search(r'<td class="name">(.*?)</td>', body, re.S)
        name = None
        if cell:
            nm = re.match(r"\s*([^<]+)", cell.group(1))
            name = nm.group(1).strip() if nm else None
        py_m = re.search(r'<span class="py[^"]*">\s*(\d+)평', body)
        ty_m = re.search(r'<span class="ty">(.*?)</span>', body)
        price_m = re.search(r'<td class="price min[^"]*">(.*?)</td>', body, re.S)
        deal_m = re.search(r'<td class="deals3">.*?<b>(.*?)</b>', body, re.S)
        cid_m = re.search(r"complexes/(\d+)", body)
        rg_m = re.search(r'data-rg="([^"]*)"', attrs)

        def first_text(fragment: str | None) -> str:
            """셀 안의 첫 텍스트만. ('23억 12/17층' → '23억 ')"""
            if not fragment:
                return ""
            return re.split(r"<", fragment)[0]

        rows.append(
            {
                "name": name,
                "py": int(py_m.group(1)) if py_m else None,
                "area": parse_area(re.sub(r"<[^>]+>", "", ty_m.group(1)) if ty_m else None),
                "price": parse_price(first_text(price_m.group(1)) if price_m else None),
                "deal": parse_deal(first_text(deal_m.group(1)) if deal_m else None),
                "cid": cid_m.group(1) if cid_m else None,
                "rg": REGION_LABEL.get(rg_m.group(1) if rg_m else "", ""),
            }
        )
    return ts, rows


def merge_current(hist: dict, ts: str | None, rows: list[dict]) -> tuple[int, int]:
    """현재 표 값을 이력에 반영한다. (추가된 포인트 수, 갱신된 포인트 수)"""
    if not ts:
        raise SystemExit("index.html에서 'Last updated: YYYY-MM-DD HH:MM KST'를 찾지 못했습니다.")
    added = updated = 0
    complexes = hist.setdefault("complexes", {})
    series = hist.setdefault("series", {})
    for r in rows:
        if not r["cid"] or r["py"] is None or r["price"] is None:
            continue  # 매물 없음·식별 불가 행은 이력에서 건너뛴다
        key = f'{r["cid"]}|{r["area"]}'
        complexes.setdefault(r["cid"], {"n": r["name"], "rg": r["rg"]})
        s = series.get(key)
        if s is None:
            s = series[key] = {"py": r["py"], "a": r["area"], "d": r["deal"], "s": []}
        s["py"] = r["py"]
        s["a"] = r["area"]
        if r["deal"] is not None:
            s["d"] = r["deal"]
        pts = s["s"]
        if pts and pts[-1][0] == ts:
            if pts[-1][1] != r["price"]:
                pts[-1][1] = r["price"]
                updated += 1
            continue
        pts.append([ts, r["price"]])
        added += 1
    hist["v"] = 1
    hist["updated"] = datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    for s in hist["series"].values():
        s["s"].sort(key=lambda p: p[0])
    return added, updated


def dumps(hist: dict) -> str:
    return json.dumps(hist, ensure_ascii=False, separators=(",", ":"))


def load_history(index_text: str) -> dict:
    m = INLINE_RE.search(index_text)
    if m and m.group(2).strip():
        try:
            return json.loads(m.group(2))
        except json.JSONDecodeError:
            pass
    if HIST_FILE.exists():
        return json.loads(HIST_FILE.read_text(encoding="utf-8"))
    return {"v": 1, "complexes": {}, "series": {}}


def write_history(index_text: str, hist: dict) -> str:
    payload = dumps(hist)
    HIST_FILE.write_text(payload, encoding="utf-8")
    if not INLINE_RE.search(index_text):
        raise SystemExit('index.html에 <script type="application/json" id="price-history"> 블록이 없습니다.')
    return INLINE_RE.sub(lambda m: m.group(1) + payload + m.group(3), index_text, count=1)


def sync_copies(index_text: str) -> None:
    """정적 사본 2개도 index.html과 같은 내용으로 맞춘다."""
    for p in COPIES:
        if p.exists() and p.read_text(encoding="utf-8") != index_text:
            p.write_text(index_text, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="대시보드 최저가 이력 누적")
    ap.add_argument("--dry-run", action="store_true", help="파일을 쓰지 않고 결과만 출력")
    args = ap.parse_args()

    text = INDEX.read_text(encoding="utf-8")
    ts, rows = parse_dashboard(text)
    hist = load_history(text)
    before = sum(len(s["s"]) for s in hist["series"].values())
    added, updated = merge_current(hist, ts, rows)
    total = sum(len(s["s"]) for s in hist["series"].values())
    keys = len(hist["series"])
    if added or updated:
        if not args.dry_run:
            new_text = write_history(text, hist)
            INDEX.write_text(new_text, encoding="utf-8")
            sync_copies(new_text)
    elif not args.dry_run:
        # 값이 그대로여도 파일과 인라인 블록이 어긋나 있으면 맞춰 둔다.
        new_text = write_history(text, hist)
        INDEX.write_text(new_text, encoding="utf-8")
        sync_copies(new_text)

    print(
        f"최저가 이력: {ts} 기준 {keys}개 평형 / {total}개 포인트 "
        f"(추가 {added}건, 갱신 {updated}건, 이전 {before}건)"
        + (" [dry-run]" if args.dry_run else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
