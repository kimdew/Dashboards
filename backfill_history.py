#!/usr/bin/env python3
"""최저가 이력 1회 백필 스크립트 (2026-12-05 실행).

소스
  1) git: `index.html`을 건드린 커밋들의 `Last updated` + 58개 행(단지·평형·최저가).
     같은 타임스탬프 커밋(문구만 바꾼 커밋)은 한 스냅샷으로 합치고, 행이 많은 커밋을 쓴다.
  2) scan: 점검 실행이 남긴 handoffs/*/data 스캔 원자료(09·12·15시).
  3) chat: 같은 대화창에 남은 최저가 언급(2026-11-27 12:28 대시보드 제작 보고 표,
     그리고 점검 보고의 '기존 → 새 최저가' 문장들).

병합 규칙
  - 같은 평형·같은 시각(±10분)이면 git/scan(실측) 우선, 대화 값은 버린다.
  - 대화에만 있는 시점은 추가한다. 단, 60분 안의 실측 포인트와 값이 같으면 중복이므로 넣지 않는다.
  - 값이 어긋나면 git을 채택하고 목록으로 출력한다.

실행:  python3 backfill_history.py
결과:  price-history.json + index.html 인라인 #price-history + 정적 사본 3개 동기화
"""
from __future__ import annotations

import collections
import datetime
import re
import subprocess
import sys
from pathlib import Path

from record_history import (
    HIST_FILE,
    INDEX,
    parse_dashboard,
    parse_price,
    sync_copies,
    write_history,
)

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent.parent
SCAN_09 = WORKSPACE / "handoffs/🏢-09시-아파트-27개-단지-최저-매물-점검/data/scan-2026-12-05-09.md"
SCAN_12 = WORKSPACE / "handoffs/🏢-12시-아파트-27개-단지-최저-매물-점검/data/scan.tsv"
SCAN_15 = WORKSPACE / "handoffs/🏢-15시-아파트-27개-단지-최저-매물-점검-2/data"
SCAN_15_PREV = WORKSPACE / "handoffs/🏢-15시-아파트-27개-단지-최저-매물-점검/data"

# ── 대화 기록에서 확인한 최저가 ────────────────────────────────────────────────
# 2026-11-27 12:28 대시보드 제작 보고 표(아직 git 커밋이 없던 시점, 16개 평형).
CHAT_SNAPSHOTS = [
    (
        "11-27 12:28",
        {
            ("641", 21): 195000,
            ("2493", 21): 163000,
            ("2493", 27): 180000,
            ("2493", 32): 195000,
            ("2510", 23): 172000,
            ("2510", 31): 189000,
            ("2198", 23): 139000,
            ("2198", 26): 150000,
            ("2198", 32): 150000,
            ("2217", 23): 140000,
            ("2217", 27): 150000,
            ("2217", 32): 159000,
            ("11491", 22): 158000,
            ("3745", 25): 125000,
            ("11231", 24): 122000,
            ("11231", 33): 148500,
        },
    ),
]

# 점검 보고에 남은 '기존 → 새 최저가' 문장(단지, 평형, 새 최저가). 모두 git 커밋에도 반영된 건.
CHAT_EVENTS = [
    ("11-28 04:52", "2591", 21, 140000),
    ("11-28 04:52", "2392", 30, 175000),
    ("11-30 13:52", "2591", 27, 177000),
    ("12-01 09:03", "3748", 25, 115000),
    ("12-01 12:03", "2229", 27, 147000),
    ("12-01 12:03", "2392", 30, 176000),
    ("12-02 12:05", "2510", 31, 185000),
    ("12-03 15:02", "2198", 32, 147000),
    ("12-03 15:02", "2229", 27, 145000),
    ("12-03 15:02", "11231", 33, 145000),
    ("12-04 09:05", "2217", 23, 143000),
    ("12-04 15:23", "1525", 37, 230000),
    ("12-05 09:19", "2493", 27, 185000),
    ("12-05 12:18", "2537", 23, 160000),
    ("12-05 12:18", "2198", 32, 150000),
    ("12-05 15:20", "2493", 27, 180000),
]

SRC_PRIORITY = {"git": 3, "scan": 2, "chat": 1}


def mm(ts: str) -> int:
    """'11-27 12:28' → 분 단위 정수 (연도 없이 11~12월만 다룬다)."""
    md, hm = ts.split(" ")
    mo, d = md.split("-")
    h, mi = hm.split(":")
    return ((int(mo) * 31) + int(d)) * 1440 + int(h) * 60 + int(mi)


def canon_rows(html: str) -> list[dict]:
    _, rows = parse_dashboard(html)
    return [r for r in rows if r["cid"] and r["py"] and r["area"]]


def git_snapshots(canon: list[dict]) -> dict[str, dict[tuple[str, int], int]]:
    commits = subprocess.run(
        ["git", "log", "--format=%h", "--", "index.html"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split()
    name_to_cid = {r["name"]: r["cid"] for r in canon}
    py_by_cid = collections.defaultdict(set)
    for r in canon:
        py_by_cid[r["cid"]].add(r["py"])

    per_ts: dict[str, list[tuple[int, dict]]] = collections.defaultdict(list)
    for i, c in enumerate(commits):
        html = subprocess.run(
            ["git", "show", f"{c}:index.html"], cwd=ROOT,
            capture_output=True, text=True,
        ).stdout
        ts, rows = parse_dashboard(html)
        if not ts:
            continue  # 마크업 없는 최초 커밋
        snap = {}
        for r in rows:
            cid = name_to_cid.get(r["name"])
            if not cid or r["price"] is None or r["py"] not in py_by_cid[cid]:
                continue
            snap[(cid, r["py"])] = r["price"]
        if snap:
            per_ts[ts].append((len(snap), i, snap))

    out = {}
    for ts, cands in per_ts.items():
        cands.sort(key=lambda x: (-x[0], x[1]))  # 행이 많은 것 → 최신 커밋
        out[ts] = cands[0][2]
    return out


def area_int(key: str) -> int | None:
    m = re.match(r"\s*([\d.]+)", key)
    return int(float(m.group(1))) if m else None


def map_by_order(cid: str, area_key: str, canon: list[dict]) -> tuple[str, int] | None:
    """스캔 파일의 ㎡ 표기(82A/82B, 68.99/69.2 등)를 표의 행에 순서로 맞춘다."""
    rows = sorted([r for r in canon if r["cid"] == cid], key=lambda r: r["area"])
    target = area_int(area_key)
    if target is None or not rows:
        return None
    best = min(rows, key=lambda r: abs(r["area"] - target))
    return (cid, best["py"])


def scan_snapshots(canon: list[dict]) -> list[tuple[str, dict[tuple[str, int], int]]]:
    snaps: list[tuple[str, dict[tuple[str, int], int]]] = []

    # 09시 점검: 마크다운 표 (43개 평형)
    if SCAN_09.exists():
        snap = {}
        for line in SCAN_09.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|") or "---" in line or "단지(단지번호)" in line:
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            m = re.match(r".*\((\d+)\)$", cells[0])
            if not m or len(cells) < 3:
                continue
            price = parse_price(cells[2])
            if price is None:
                continue
            key = map_by_order(m.group(1), cells[1], canon)
            if key:
                snap[key] = price
        snaps.append(("12-05 09:05", snap))

    # 12시 점검: tsv (id, 단지명, ㎡, 매물수, 최저, 평균, 직전최저)
    if SCAN_12.exists():
        snap = {}
        for line in SCAN_12.read_text(encoding="utf-8").splitlines():
            p = line.split("\t")
            if len(p) < 5 or not p[0].strip():
                continue
            try:
                price = int(p[4])
            except ValueError:
                continue
            key = map_by_order(p[0].strip(), p[2], canon)
            if key:
                snap[key] = price
        snaps.append(("12-05 12:40", snap))

    # 15시 점검(당일, 단지별 tsv: id·단지명·㎡·매물수·최저·평균·직전)
    # 15시 점검(전날, pipe 형식: id|㎡|최저(억 표기)|매물수|articleNo)
    for folder, ts, sep in ((SCAN_15, "12-05 15:15", "\t"), (SCAN_15_PREV, "12-04 15:25", "|")):
        if not folder.exists():
            continue
        snap = {}
        for f in sorted(folder.glob("*.tsv")):
            cid = f.stem
            for line in f.read_text(encoding="utf-8").splitlines():
                p = line.split(sep)
                if len(p) < 5:
                    continue
                if sep == "|":
                    area_key, price = p[1], parse_price(p[2])
                else:
                    area_key = p[2]
                    try:
                        price = int(p[4])
                    except ValueError:
                        price = None
                if price is None:
                    continue
                key = map_by_order(cid, area_key, canon)
                if key:
                    snap[key] = price
        snaps.append((ts, snap))

    return snaps


def build() -> dict:
    text = INDEX.read_text(encoding="utf-8")
    canon = canon_rows(text)
    key_meta = {(r["cid"], r["py"]): r for r in canon}

    git = git_snapshots(canon)
    scans = scan_snapshots(canon)
    print(f"git 스냅샷 {len(git)}개 / 스캔 {len(scans)}회 / 표준 평형 {len(canon)}개")

    # 후보 수집: key → {'git': [(ts, price)], 'scan': ..., 'chat': ...}
    cands: dict[tuple[str, int], dict[str, list[tuple[str, int]]]] = collections.defaultdict(
        lambda: {"git": [], "scan": [], "chat": []}
    )
    for ts, snap in git.items():
        for k, v in snap.items():
            cands[k]["git"].append((ts, v))
    for ts, snap in scans:
        for k, v in snap.items():
            cands[k]["scan"].append((ts, v))
    chat_event_count = len(CHAT_EVENTS)
    for ts, cid, py, price in CHAT_EVENTS:
        cands[(cid, py)]["chat"].append((ts, price))
    for ts, snap in CHAT_SNAPSHOTS:
        for (cid, py), price in snap.items():
            cands[(cid, py)]["chat"].append((ts, price))

    hist = {"v": 1, "complexes": {}, "series": {}}
    for r in canon:
        hist["complexes"].setdefault(r["cid"], {"n": r["name"], "rg": r["rg"]})

    stats = collections.Counter()
    mismatches = []
    for key, srcs in cands.items():
        cid, py = key
        rows = key_meta[key]
        accepted: list[tuple[str, int, str]] = []

        def nearest(window: int):
            if not accepted:
                return None, 10 ** 9
            a = min(accepted, key=lambda x: abs(mm(x[0]) - mm(ts)))
            return a, abs(mm(a[0]) - mm(ts))

        # 1) git(실측) — 같은 시각이면 하나만
        for ts, price in sorted(set(srcs["git"]), key=lambda x: mm(x[0])):
            accepted.append((ts, price, "git"))

        # 2) scan — git과 20분 안이면 버리고 값만 대조
        for ts, price in sorted(srcs["scan"], key=lambda x: mm(x[0])):
            near, dist = nearest(20)
            if near and dist <= 20:
                stats["scan_covered"] += 1
                if near[1] != price:
                    mismatches.append((key, rows["name"], py, "scan", ts, price, near[2], near[0], near[1]))
                continue
            stats["scan_added"] += 1
            accepted.append((ts, price, "scan"))

        # 3) chat — ±10분 실측이 있으면 버리고, 60분 안 같은 값이면 중복으로 버린다
        for ts, price in sorted(srcs["chat"], key=lambda x: mm(x[0])):
            near, dist = nearest(10)
            if near and dist <= 10:
                stats["chat_covered"] += 1
                if near[1] != price:
                    mismatches.append((key, rows["name"], py, "chat", ts, price, near[2], near[0], near[1]))
                continue
            close, cdist = nearest(60)
            if close and cdist <= 60 and close[1] == price:
                stats["chat_redundant"] += 1
                continue
            if close and cdist <= 60 and close[1] != price:
                mismatches.append((key, rows["name"], py, "chat", ts, price, close[2], close[0], close[1]))
            stats["chat_added"] += 1
            accepted.append((ts, price, "chat"))

        if not accepted:
            continue
        accepted.sort(key=lambda x: mm(x[0]))
        hist["series"][f"{cid}|{rows['area']}"] = {
            "py": py,
            "a": rows["area"],
            "d": rows["deal"],
            "s": [[t, p, "c" if s == "chat" else ("s" if s == "scan" else "g")] for t, p, s in accepted],
        }

    # 마지막 점검 값은 현재 표와 같아야 한다(검증).
    for k, s in hist["series"].items():
        cid, _ = k.split("|")
        py = s["py"]
        cur = key_meta.get((cid, py))
        if cur and cur["price"] is not None and s["s"][-1][1] != cur["price"]:
            print(f"  ! 현재 값 불일치: {cur['name']} {py}평 이력 {s['s'][-1][1]} vs 표 {cur['price']}")

    hist["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    total = sum(len(s["s"]) for s in hist["series"].values())
    print(f"총 {len(hist['series'])}개 평형 / {total}개 포인트")
    print(f"대화: 변동 언급 {chat_event_count}건 + 11-27 스냅샷, 추가 {stats['chat_added']}건, "
          f"실측과 중복 {stats['chat_redundant']}건, ±10분 내 실측 있음 {stats['chat_covered']}건")
    print(f"스캔: 추가 {stats['scan_added']}건, git과 겹침 {stats['scan_covered']}건")
    if mismatches:
        print("값이 어긋난 사례(커밋 채택):")
        for m in mismatches:
            print(f"  - {m[1]} {m[2]}평: {m[3]} {m[4]}={m[5]} vs {m[6]} {m[7]}={m[8]}")
    else:
        print("값이 어긋난 사례 없음")
    return hist


def main() -> int:
    hist = build()
    text = INDEX.read_text(encoding="utf-8")
    new_text = write_history(text, hist)
    INDEX.write_text(new_text, encoding="utf-8")
    sync_copies(new_text)
    print(f"저장: {HIST_FILE.name} ({HIST_FILE.stat().st_size:,} bytes) + index.html 인라인 블록 + 정적 사본 2개")
    return 0


if __name__ == "__main__":
    sys.exit(main())
