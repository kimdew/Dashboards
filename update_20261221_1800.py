import re

p = 'index.html'
h = open(p, encoding='utf-8').read()
orig_len = len(h)


def sub1(old, new):
    global h
    n = h.count(old)
    assert n == 1, (n, old[:120])
    h = h.replace(old, new)


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m.group(0)


def set_row(rid, old, new):
    global h
    b = rowblock(rid)
    assert b.count(old) == 1, (rid, b.count(old), old[:100])
    h = h.replace(b, b.replace(old, new, 1), 1)


def detail_span(rid):
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    return i, j


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new, 1) + h[j:]


# ---------- global header / KPI ----------
sub1('Last updated: 2026-12-21 15:00 KST', 'Last updated: 2026-12-21 18:00 KST')
sub1('<b id="c-total">690</b>', '<b id="c-total">691</b>')
sub1('id="k-avg">21억 2,363<', 'id="k-avg">21억 2,404<')
sub1('개 평형 · 690건', '개 평형 · 691건')
sub1('<span class="chg-badge">직전 점검(12-21 12:00) 대비 최저가 하락 1건</span>',
     '<span class="chg-badge">직전 점검(12-21 15:00) 대비 최저가 하락 3건</span>')

# ---------- chg-list (newest first) ----------
anchor = '      <ul class="chg-list">\n'
assert h.count(anchor) == 1
new_items = (
    '<li class="chg-item"><a class="nm" href="#row-5">이매삼환 31평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">18억 5,000 → <b>18억</b> · 1102동 1/17층 동향 103㎡ (삼성공인중개사사무소, 확인 26.12.21)</span>'
    '<span class="chg-diff down">-5,000만</span><span class="chg-time">12-21 18:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-57">탑경남 27평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">14억 5,000 → <b>14억 2,000</b> · 702동 3/16층 남향 90㎡ (르네상스공인중개사사무소, 확인 26.12.21)</span>'
    '<span class="chg-diff down">-3,000만</span><span class="chg-time">12-21 18:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-112">가람 30평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">29억 6,000 → <b>29억 5,000</b> · 108동 1/5층 남향 100㎡ (샘터공인중개사사무소, 확인 26.12.21)</span>'
    '<span class="chg-diff down">-1,000만</span><span class="chg-time">12-21 18:00 점검</span></li>\n'
)
h = h.replace(anchor, anchor + new_items, 1)

# ---------- row-5 이매삼환 31평: 최저가 하락 18억 5,000 → 18억 ----------
set_row('row-5', '<td class="price min">18억 5,000 <span class="flr">7/20층</span></td>',
        '<td class="price min">18억 <span class="flr warn-flr">1/17층</span></td>')
set_row('row-5', '<td class="price avg">19억 5,222</td>', '<td class="price avg">19억 4,111</td>')
set_row('row-5', '<td class="gap up">+2.2%</td>', '<td class="gap down">-0.6%</td>')
detail_sub1('row-5', '<span class="v">4,000만 원 (+2.2%)</span>', '<span class="v">-1,000만 원 (-0.6%)</span>')

# ---------- row-57 탑경남 27평: 최저가 하락 14억 5,000 → 14억 2,000 ----------
set_row('row-57', '<td class="price min">14억 5,000 <span class="flr">2/16층</span></td>',
        '<td class="price min">14억 2,000 <span class="flr">3/16층</span></td>')
set_row('row-57', '<td class="price avg">15억 2,833</td>', '<td class="price avg">15억 2,333</td>')
set_row('row-57', '<td class="gap down">-5.8%</td>', '<td class="gap down">-7.8%</td>')

# ---------- row-112 가람 30평: 최저가 하락 29억 6,000 → 29억 5,000 ----------
set_row('row-112', '<td class="price min">29억 6,000 <span class="flr">중/5층</span></td>',
        '<td class="price min">29억 5,000 <span class="flr warn-flr">1/5층</span></td>')
set_row('row-112', '<td class="price avg">30억 846</td>', '<td class="price avg">30억 692</td>')
set_row('row-112', '<td class="gap down">-3.0%</td>', '<td class="gap down">-3.3%</td>')
detail_sub1('row-112', '<span class="k">최저 호가 − 실거래</span><span class="v">-3.0%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-3.3%</span>')

# ---------- row-15 신정7단지상록 33평: 평균만 변동 ----------
set_row('row-15', '<td class="price avg">15억 3,600</td>', '<td class="price avg">15억 3,650</td>')

# ---------- row-49 이매성지 31평: 24→25건 ----------
set_row('row-49', '<td class="price avg">20억 4,625</td>', '<td class="price avg">20억 5,040</td>')
set_row('row-49', '<td class="hh n">24건</td>', '<td class="hh n">25건</td>')
detail_sub1('row-49', '24건 / 168세대', '25건 / 168세대')

# ---------- row-52 아름3단지태영 37평: 2→3건, 평균 변동 ----------
set_row('row-52', '<td class="price avg">18억 4,500</td>', '<td class="price avg">18억 8,000</td>')
set_row('row-52', '<td class="hh n">2건</td>', '<td class="hh n">3건</td>')
detail_sub1('row-52', '2건 / 120세대', '3건 / 120세대')
detail_sub1('row-52', '<h4><span class="bar"></span>최저가 매물 TOP 2</h4>',
            '<h4><span class="bar"></span>최저가 매물 TOP 3</h4>')

# ---------- row-104 강남데시앙포레 25평: 평균만 변동 ----------
set_row('row-104', '<td class="price avg">22억 5,476</td>', '<td class="price avg">22억 5,000</td>')

# ---------- row-107 한솔마을 25평: 15→14건, 평균 변동 ----------
set_row('row-107', '<td class="price avg">25억 400</td>', '<td class="price avg">25억 929</td>')
set_row('row-107', '<td class="hh n">15건</td>', '<td class="hh n">14건</td>')
detail_sub1('row-107', '15건 / 570세대', '14건 / 570세대')

# ---------- TOP3 rebuild ----------
def entry(c, rank, art, price, loc, feat, realtor, places, date):
    rc = '' if rank == 1 else ' g'
    s = ('                <a class="deal deal-link" href="https://new.land.naver.com/complexes/%s?articleNo=%s" target="_blank" rel="noopener">\n'
         '              <div class="rank%s">%d</div>\n'
         '              <div class="body">\n'
         '                <div class="t1"><span class="p">%s</span> <span class="loc">%s</span></div>\n'
         % (c, art, rc, rank, price, loc))
    if feat:
        s += '                <div class="feat">%s</div>\n' % feat
    np = ('<span>중개사%d곳</span>' % places) if places > 1 else ''
    s += ('                <div class="meta"><span>%s</span>%s<span>확인 %s</span></div>\n'
          '              </div>\n'
          '            </a>' % (realtor, np, date))
    return s


# rid: (complexNo, [ (rank, articleNo, price, loc, feat, realtor, places, date), ... ])
UP = {
    'row-5': ('2510', [
        (1, '2669514086', '18억', '1102동 · 1/17층 · 동향', '급매 · 전체샷시포함특올수리 · 이매중학교', '삼성공인중개사사무소', 6, '2026.12.21'),
        (2, '2669317128', '18억 5,000', '1107동 · 7/20층 · 동향', '32 급매 · 협의 · 2차정비구역지정 · 트인전망 · 확장올수리 · 이매중학군', '뱅크공인중개사사무소', 5, '2026.12.21'),
        (3, '2669035068', '19억', '1107동 · 8/20층 · 동향', '확장올수리 · 2월 입주가능 · 전망 · 주차넉넉 · 이매중', '삼환공인중개사사무소', 1, '2026.12.19'),
    ]),
    'row-112': ('860', [
        (1, '2669502484', '29억 5,000', '108동 · 1/5층 · 남향', '집주인매물 · 입주조정 · 공동환영 · 조건 조정가능', '샘터공인중개사사무소', 1, '2026.12.21'),
        (2, '2667448992', '29억 6,000', '108동 · 중/5층 · 남향', '26.12.16 2,000만 하락(최초 29억 8,000) · 즉시입주 협의 · 방3·욕2 · 관리비 25만원', '부동산뉴스공인중개사', 1, '2026.12.11'),
        (3, '2668985398', '29억 6,000', '108동 · 중/5층 · 남향', '트인조망 · 내부 컨디션 양호', '리치공인중개사사무소', 1, '2026.12.18'),
    ]),
    'row-52': ('3886', [
        (1, '2668476451', '18억', '303동 · 1/16층 · 동향', '층간소음 걱정없이 아이키우기 좋은 편리함이 많은 쾌적한 1층', '판교스타공인중개사사무소', 5, '2026.12.16'),
        (2, '2666685506', '18억 9,000', '303동 · 5/16층 · 동향', '전망최고동 · 샷시포함 확장올수리 · 관리최고 · 매송초 · 이매중학군 · 판교인프라', '모아공인중개사사무소', 4, '2026.12.08'),
        (3, '2669488623', '19억 5,000', '309동 · 10/16층 · 남향', '샷시포함특올수리 · 이매중학교 · 라인좋음 · 주인거주', '분당하나공인중개사사무소', 1, '2026.12.21'),
    ]),
    'row-107': ('991', [
        (1, '2669472346', '24억 8,000', '305동 · 중/5층 · 남향', '내부 수리되어 컨디션 깔끔 · 채광 밝은집', '단지내공인중개사사무소', 1, '2026.12.21'),
        (2, '2665042932', '24억 9,000', '305동 · 3/5층 · 남향', '26 내부올수리 · 본인거주 · 좋은동층 · 잘맞춰드리겠습니다', '강남공인중개사사무소', 1, '2026.11.30'),
        (3, '2667503553', '24억 9,000', '305동 · 3/5층 · 남향', '주인직매물 · 올수리 · 공동환영', '한솔공인중개사사무소', 1, '2026.12.11'),
    ]),
    'row-30': ('2445', [
        (1, '2666122453', '18억 7,000', '101동 · 1/18층 · 남동향', '31 깨끗 · 27년 4월 세안고 · 집앞 광역버스 · 서현역 도보 10분 이내', '금강공인중개사사무소', 1, '2026.12.05'),
        (2, '2669494768', '18억 7,000', '101동 · 1/18층 · 남동향', '올수리 깨끗 · 세안고 27.11월 만기 · 서현역세권', '대박공인중개사사무소', 5, '2026.12.21'),
        (3, '2668227703', '19억', '103동 · 1/23층 · 남동향', '최근샷시포함특올수리 · 입주협의 · 초중고인접 · 서현역·광역버스·GTX·상권편리', '청구공인중개사 사무소', 2, '2026.12.15'),
    ]),
}

BLOCK = re.compile(r'<tr class="row"[^>]*id="(row-\d+)".*?</tr>\s*<tr class="static-det".*?</tr>', re.S)
TOP = re.compile(r'(<h4><span class="bar"></span>최저가 매물 TOP 3</h4>\n)(.*?)(\n              </div>\n              <div class="box">\n                <h4><span class="bar"></span>실거래 · 시세</h4>)', re.S)

done = set()
for m in list(BLOCK.finditer(h)):
    rid = m.group(1)
    if rid not in UP:
        continue
    c, tops = UP[rid]
    b = m.group(0)
    entries = '\n'.join(entry(c, *t) for t in tops)
    b2, n4 = TOP.subn(lambda mm: mm.group(1) + entries + mm.group(3), b, count=1)
    assert n4 == 1, rid
    h = h.replace(b, b2, 1)
    done.add(rid)
assert done == set(UP), (done, set(UP))

# ---------- row-57 (탑경남 27평): compact TOP3 block ----------
m57 = re.search(r'<tr class="row"[^>]*id="row-57">.*?</tr>\s*<tr class="static-det".*?</tr>', h, re.S)
b57 = m57.group(0)
h4 = b57.index('<h4><span class="bar"></span>최저가 매물 TOP 3</h4>\n')
start57 = h4 + len('<h4><span class="bar"></span>최저가 매물 TOP 3</h4>\n')
end57 = b57.index('<div class="map-slot"', start57)
old57_mid = b57[start57:end57]
assert old57_mid.endswith('</a></div>\n              '), repr(old57_mid[-80:])
new57_mid = '\n'.join(entry('2872', *t) for t in [
    (1, '2669363181', '14억 2,000', '702동 · 3/16층 · 남향', '급매 · 입주가능 · 샷시·화장실·베란다 포함 전체 올수리', '르네상스공인중개사사무소', 1, '2026.12.21'),
    (2, '2669306804', '14억 5,000', '704동 · 2/16층 · 동향', '샷시포함 올수리 · 정상입주 · 이매중학군 · 야탑역세권', '명문공인중개사사무소', 5, '2026.12.21'),
    (3, '2664869910', '15억 5,000', '703동 · 1/15층 · 남향', '남향 · 올수리 · 샷시포함 · 일조권 좋음 · 이매중학군', '벽산공인중개사사무소', 1, '2026.11.30'),
]) + '</div>\n              '
b57_new = b57[:start57] + new57_mid + b57[end57:]
assert h.count(b57) == 1
h = h.replace(b57, b57_new, 1)

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
