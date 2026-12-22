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
sub1('Last updated: 2026-12-22 12:00 KST', 'Last updated: 2026-12-22 15:00 KST')
sub1('<b id="c-total">679</b>', '<b id="c-total">682</b>')
sub1('id="k-avg">21억 2,280<', 'id="k-avg">21억 2,264<')
sub1('개 평형 · 679건', '개 평형 · 682건')
sub1('<span class="chg-badge">직전 점검(12-22 09:00) 대비 최저가 하락 3건 · 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-22 12:00) 대비 최저가 하락 1건 · 최저매물 빠짐 1건</span>')

# ---------- chg-list (newest first) ----------
anchor = '      <ul class="chg-list">\n'
assert h.count(anchor) == 1
new_items = (
    '<li class="chg-item"><a class="nm" href="#row-112">가람 30평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">29억 5,000 → <b>29억 3,000</b> · 108동 저/5층 남향 100㎡ (샘터공인중개사사무소, 확인 26.12.21; 부동산뱅크 하락 표시·집주인매물·입주조정·공동환영·조건 조정가능, 직전 최저 108동 중/5층 동원 29억 5,000은 2위)</span>'
    '<span class="chg-diff down">-2,000만</span><span class="chg-time">12-22 15:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-57">탑경남 27평</a><span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">14억 2,000 → <b>14억 5,000</b> · 702동 3/16층 남향 90㎡ (르네상스공인중개사사무소, 확인 26.12.21; 기존 최저 702동 3/16층 매물 호가 14억 2,000→14억 5,000 인상, 704동 2/16층 동향 한마음공인중개사사무소 14억 5,000도 동일가)</span>'
    '<span class="chg-diff up">+3,000만</span><span class="chg-time">12-22 15:00 점검</span></li>\n'
)
h = h.replace(anchor, anchor + new_items, 1)

# ---------- avg / count only rows ----------
# row-10 장미1단지코오롱 27평
set_row('row-10', '<td class="price avg">14억 9,933</td>', '<td class="price avg">14억 9,625</td>')
set_row('row-10', '<td class="hh n">15건</td>', '<td class="hh n">16건</td>')
detail_sub1('row-10', '<span class="v">15건 / 1,082세대</span>', '<span class="v">16건 / 1,082세대</span>')

# row-15 신정7단지상록 33평
set_row('row-15', '<td class="price avg">15억 4,611</td>', '<td class="price avg">15억 4,389</td>')

# row-24 장미8단지현대 30평
set_row('row-24', '<td class="price avg">16억 1,867</td>', '<td class="price avg">16억 1,733</td>')

# row-115 푸른마을 25평
set_row('row-115', '<td class="price avg">23억 2,640</td>', '<td class="price avg">23억 2,538</td>')
set_row('row-115', '<td class="hh n">25건</td>', '<td class="hh n">26건</td>')
detail_sub1('row-115', '<span class="v">25건 / 930세대</span>', '<span class="v">26건 / 930세대</span>')

# row-117 올림픽훼밀리타운 31평 (건수·평균)
set_row('row-117', '<td class="price avg">24억 9,750</td>', '<td class="price avg">24억 9,303</td>')
set_row('row-117', '<td class="hh n">32건</td>', '<td class="hh n">33건</td>')
detail_sub1('row-117', '<span class="v">32건 / 4,494세대</span>', '<span class="v">33건 / 4,494세대</span>')
detail_sub1('row-117', '104A(18건·최저 22억 8,000)', '104A(19건·최저 22억 8,000)')

# ---------- row-57 탑경남 27평: 최저 14억 2,000 → 14억 5,000 (최저매물 빠짐) ----------
set_row('row-57', '<td class="price min">14억 2,000 <span class="flr">3/16층</span></td>',
        '<td class="price min">14억 5,000 <span class="flr">3/16층</span></td>')
set_row('row-57', '<td class="price avg">15억 2,333</td>', '<td class="price avg">15억 2,833</td>')
set_row('row-57', '<td class="gap down">-7.8%</td>', '<td class="gap down">-5.8%</td>')

# ---------- row-112 가람 30평: 최저 29억 5,000 → 29억 3,000 ----------
set_row('row-112', '<td class="price min">29억 5,000 <span class="flr">중/5층</span></td>',
        '<td class="price min">29억 3,000 <span class="flr">저/5층</span></td>')
set_row('row-112', '<td class="price avg">30억 154</td>', '<td class="price avg">30억</td>')
set_row('row-112', '<td class="gap down">-3.3%</td>', '<td class="gap down">-3.9%</td>')
detail_sub1('row-112', '<span class="k">최저 호가 − 실거래</span><span class="v">-3.3%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-3.9%</span>')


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
    'row-57': ('2872', [
        (1, '2669363181', '14억 5,000', '702동 · 3/16층 · 남향', '급매 · 입주가능 · 샷시·화장실·베란다 포함 전체 올수리', '르네상스공인중개사사무소', 1, '2026.12.21'),
        (2, '2669594028', '14억 5,000', '704동 · 2/16층 · 동향', '샷시포함 올수리 · 이매중 · 주인거주 관리잘됨 · 입주협의', '한마음공인중개사사무소', 5, '2026.12.22'),
        (3, '2664869910', '15억 5,000', '703동 · 1/15층 · 남향', '남향 · 올수리 · 샷시포함 · 일조권 좋음 · 이매중학군', '벽산공인중개사사무소', 1, '2026.11.30'),
    ]),
    'row-112': ('860', [
        (1, '2669502484', '29억 3,000', '108동 · 저/5층 · 남향', '31 · 집주인매물 · 입주조정 · 공동환영 · 조건 조정가능', '샘터공인중개사사무소', 1, '2026.12.21'),
        (2, '2668354675', '29억 5,000', '108동 · 중/5층 · 남향', '31 · 급매물 · 입주', '동원공인중개사사무소', 1, '2026.12.16'),
        (3, '2667448992', '29억 6,000', '108동 · 중/5층 · 남향', '', '부동산뉴스공인중개사', 1, '2026.12.11'),
    ]),
    'row-47': ('2484', [
        (1, '2668764009', '18억 3,000', '903동 · 1/12층 · 남향', '급매 · 샷시포함 올수리 · 정상 · 이매초중학군 · 이매역세권', '열린공인중개사사무소', 3, '2026.12.17'),
        (2, '2669694160', '18억 3,000', '903동 · 1/12층 · 남향', '32 급매 · 샷시포함 특올수리 · 트리플역세권 · 입주나 세안고 매매', '경신공인중개사사무소', 10, '2026.12.22'),
        (3, '2668385800', '19억', '905동 · 2/11층 · 남향', '급매 · 샷시포함 올수리 · 이매경강·GTX 트리플역세권 · 이매초중 · 입주조율', '홈피아공인중개사 사무소', 7, '2026.12.16'),
    ]),
    'row-110': ('868', [
        (1, '2669694875', '27억 9,000', '203동 · 중/5층 · 남향', '내부깔끔 · 지분 많은 단지 · 대지지분 좋은 매물', '리치골드공인중개사사무소', 1, '2026.12.22'),
        (2, '2666439369', '28억', '203동 · 1/5층 · 남향', '31 급매 · 주인직매물 · 초역세권 · 입주매물', '동원공인중개사사무소', 1, '2026.12.07'),
        (3, '2669078404', '28억', '203동 · 1/5층 · 남향', '일원역 지분큰 강남재건축 · 조건 맞춰드립니다', '강남공인중개사사무소', 1, '2026.12.19'),
    ]),
    'row-113': ('874', [
        (1, '2669675974', '26억 9,000', '108동 · 중/15층 · 동향', '초역세권 · 학군 좋은 동네 · 빠른 계약 예상', '한솔공인중개사사무소', 1, '2026.12.22'),
        (2, '2664521640', '27억', '105동 · 저/15층 · 동향', '집주인 매물 · 입주일 조정 · 동향 · 매매가 조정', '샘터공인중개사사무소', 1, '2026.11.27'),
        (3, '2664539581', '27억', '110동 · 저/15층 · 동향', '올수리 · 급매 · 주인매물 · 모든 조건 협의 · 역 인접 · 학군 우수', '삼우공인중개사사무소', 1, '2026.11.27'),
    ]),
    'row-117': ('610', [
        (1, '2669681860', '22억 8,000', '102동 · 중/15층 · 남향', '32A · 세안고 · 근저당가능 · 정비구역지정 (104A)', '훼미리단지내탑공인중개사사무소', 19, '2026.12.22'),
        (2, '2669568738', '23억 5,000', '101동 · 저/15층 · 남향', '32A · 예전올수리 · 인기많은동 · 초역세권 · 정비구역지정고시 (104A)', '명성부동산중개 주식회사', 17, '2026.12.22'),
        (3, '2669490073', '23억 5,000', '110동 · 중/15층 · 남향', '32B · 일부 확장 · 밝고 깨끗 · 입주일 협의 가능합니다 (103B)', '부동산맥공인중개사사무소', 1, '2026.12.21'),
    ]),
}

BLOCK = re.compile(r'<tr class="row"[^>]*id="(row-\d+)".*?</tr>\s*<tr class="static-det".*?</tr>', re.S)
HEAD = '<h4><span class="bar"></span>최저가 매물 TOP 3</h4>\n'
ENDM = '\n              <div class="box">\n                <h4><span class="bar"></span>실거래 · 시세</h4>'

done = set()
for m in list(BLOCK.finditer(h)):
    rid = m.group(1)
    if rid not in UP:
        continue
    c, tops = UP[rid]
    b = m.group(0)
    assert b.count(HEAD) == 1, rid
    s = b.index(HEAD) + len(HEAD)
    if ENDM in b[s:]:
        e = b.index(ENDM, s)
        old_mid = b[s:e]
        keep = '\n              </div>' if old_mid.rstrip().endswith('</div>') else ''
        entries = '\n' + '\n'.join(entry(c, *t) for t in tops) + keep
        b2 = b[:s] + entries + b[e:]
    else:
        # row without 실거래 box (탑경남 27평): TOP3 block ends at "</a></div>"
        mark = '</a></div>\n              <div class="map-slot"'
        e = b.index(mark, s)
        entries = '\n' + '\n'.join(entry(c, *t) for t in tops)
        b2 = b[:s] + entries + b[e + 4:]
    h = h.replace(b, b2, 1)
    done.add(rid)
assert done == set(UP), (done, set(UP))

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
