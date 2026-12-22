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
sub1('Last updated: 2026-12-21 18:00 KST', 'Last updated: 2026-12-22 09:00 KST')
sub1('<b id="c-total">691</b>', '<b id="c-total">674</b>')
sub1('id="k-avg">21억 2,404<', 'id="k-avg">21억 2,425<')
sub1('개 평형 · 691건', '개 평형 · 674건')
sub1('<span class="chg-badge">직전 점검(12-21 15:00) 대비 최저가 하락 3건</span>',
     '<span class="chg-badge">직전 점검(12-21 18:00) 대비 최저매물 빠짐 3건</span>')

# ---------- chg-list (newest first) ----------
anchor = '      <ul class="chg-list">\n'
assert h.count(anchor) == 1
new_items = (
    '<li class="chg-item"><a class="nm" href="#row-15">신정7단지상록 33평</a><span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">14억 5,000 → <b>14억 7,000</b> · 702동 19/20층 남동향 109㎡ (상록공인중개사사무소, 확인 26.12.17; 직전 최저 703동 9/20층 랜드럭키 14억 5,000 매물 소멸)</span>'
    '<span class="chg-diff up">+2,000만</span><span class="chg-time">12-22 09:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-105">강남데시앙포레 34평</a><span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">23억 5,000 → <b>24억</b> · 106동 저/12층 남향 114A 84㎡ (데시앙강남은하수공인중개사사무소, 중개사 2곳, 확인 26.12.01; 직전 최저 114동 중/15층 한부자원베일리 23억 5,000이 24억 2,000으로 인상)</span>'
    '<span class="chg-diff up">+5,000만</span><span class="chg-time">12-22 09:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-116">푸른마을 31평</a><span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">22억 3,000 → <b>22억 8,000</b> · 105동 고/13층 동향 103㎡ (단지내. 모두공인중개사사무소, 확인 26.12.15; 기존 최저 매물 5,000만 인상, 조회 중 목록에서 내려가 최저 23억)</span>'
    '<span class="chg-diff up">+5,000만</span><span class="chg-time">12-22 09:00 점검</span></li>\n'
)
h = h.replace(anchor, anchor + new_items, 1)

# ---------- avg / count only rows ----------
# row-17 이매한신 25평
set_row('row-17', '<td class="price avg">18억 850</td>', '<td class="price avg">18억 526</td>')
set_row('row-17', '<td class="hh n">20건</td>', '<td class="hh n">19건</td>')
detail_sub1('row-17', '<span class="v">20건 / 1,184세대</span>', '<span class="v">19건 / 1,184세대</span>')

# row-18 이매한신 32평
set_row('row-18', '<td class="price avg">20억 1,600</td>', '<td class="price avg">20억 1,500</td>')
set_row('row-18', '<td class="hh n">15건</td>', '<td class="hh n">14건</td>')
detail_sub1('row-18', '<span class="v">15건 / 1,184세대</span>', '<span class="v">14건 / 1,184세대</span>')

# row-10 장미1단지코오롱 27평
set_row('row-10', '<td class="price avg">15억 59</td>', '<td class="price avg">14억 9,933</td>')
set_row('row-10', '<td class="hh n">17건</td>', '<td class="hh n">15건</td>')
detail_sub1('row-10', '<span class="v">17건 / 1,082세대</span>', '<span class="v">15건 / 1,082세대</span>')

# row-33 이매청구 32평
set_row('row-33', '<td class="price avg">21억 818</td>', '<td class="price avg">20억 8,900</td>')
set_row('row-33', '<td class="hh n">11건</td>', '<td class="hh n">10건</td>')
detail_sub1('row-33', '<span class="v">11건 / 710세대</span>', '<span class="v">10건 / 710세대</span>')

# row-37 이매진흥 31평
set_row('row-37', '<td class="price avg">20억 2,125</td>', '<td class="price avg">20억 2,267</td>')
set_row('row-37', '<td class="hh n">16건</td>', '<td class="hh n">15건</td>')
detail_sub1('row-37', '<span class="v">16건 / 828세대</span>', '<span class="v">15건 / 828세대</span>')

# row-42 아름5단지풍림 37평
set_row('row-42', '<td class="price avg">23억 5,714</td>', '<td class="price avg">23억 3,333</td>')
set_row('row-42', '<td class="hh n">7건</td>', '<td class="hh n">6건</td>')
detail_sub1('row-42', '<span class="v">7건 / 876세대</span>', '<span class="v">6건 / 876세대</span>')

# row-54 아름6단지선경 31평
set_row('row-54', '<td class="price avg">22억 2,313</td>', '<td class="price avg">22억 2,467</td>')
set_row('row-54', '<td class="hh n">16건</td>', '<td class="hh n">15건</td>')
detail_sub1('row-54', '<span class="v">16건 / 262세대</span>', '<span class="v">15건 / 262세대</span>')

# row-101 삼익 26평
set_row('row-101', '<td class="price avg">23억 8,857</td>', '<td class="price avg">23억 8,741</td>')
set_row('row-101', '<td class="hh n">28건</td>', '<td class="hh n">27건</td>')
detail_sub1('row-101', '<span class="v">28건 / 645세대</span>', '<span class="v">27건 / 645세대</span>')

# row-104 강남데시앙포레 25평
set_row('row-104', '<td class="price avg">22억 5,000</td>', '<td class="price avg">22억 5,250</td>')
set_row('row-104', '<td class="hh n">21건</td>', '<td class="hh n">20건</td>')
detail_sub1('row-104', '<span class="v">21건 / 787세대</span>', '<span class="v">20건 / 787세대</span>')

# row-107 한솔마을 25평
set_row('row-107', '<td class="price avg">25억 929</td>', '<td class="price avg">25억 1,250</td>')
set_row('row-107', '<td class="hh n">14건</td>', '<td class="hh n">12건</td>')
detail_sub1('row-107', '<span class="v">14건 / 570세대</span>', '<span class="v">12건 / 570세대</span>')

# row-108 한솔마을 33평
set_row('row-108', '<td class="price avg">27억 6,143</td>', '<td class="price avg">27억 6,450</td>')
set_row('row-108', '<td class="hh n">21건</td>', '<td class="hh n">20건</td>')
detail_sub1('row-108', '<span class="v">21건 / 570세대</span>', '<span class="v">20건 / 570세대</span>')

# row-114 목련타운 36평
set_row('row-114', '<td class="price avg">29억 5,286</td>', '<td class="price avg">29억 6,167</td>')
set_row('row-114', '<td class="hh n">7건</td>', '<td class="hh n">6건</td>')
detail_sub1('row-114', '<span class="v">7건 / 650세대</span>', '<span class="v">6건 / 650세대</span>')

# ---------- row-7 장미1단지동부 26평: 평균·건수 + 대표매물 교체(층 표기) ----------
set_row('row-7', '<td class="price min">15억 <span class="flr">저/14층</span></td>',
        '<td class="price min">15억 <span class="flr warn-flr">14/14층(탑층)</span></td>')
set_row('row-7', '<td class="price avg">15억 1,909</td>', '<td class="price avg">15억 2,100</td>')
set_row('row-7', '<td class="hh n">11건</td>', '<td class="hh n">10건</td>')
detail_sub1('row-7', '<span class="v">11건 / 1,134세대</span>', '<span class="v">10건 / 1,134세대</span>')

# ---------- row-24 장미8단지현대 30평: 평균·건수 ----------
set_row('row-24', '<td class="price avg">16억 1,563</td>', '<td class="price avg">16억 1,867</td>')
set_row('row-24', '<td class="hh n">16건</td>', '<td class="hh n">15건</td>')
detail_sub1('row-24', '<span class="v">16건 / 2,136세대</span>', '<span class="v">15건 / 2,136세대</span>')

# ---------- row-15 신정7단지상록 33평: 최저 14억 5,000 → 14억 7,000 ----------
set_row('row-15', '<td class="price min">14억 5,000 <span class="flr">9/20층</span></td>',
        '<td class="price min">14억 7,000 <span class="flr">19/20층</span></td>')
set_row('row-15', '<td class="price avg">15억 3,650</td>', '<td class="price avg">15억 4,611</td>')
set_row('row-15', '<td class="gap up">+4.3%</td>', '<td class="gap up">+5.8%</td>')
set_row('row-15', '<td class="hh n">10건</td>', '<td class="hh n">9건</td>')
detail_sub1('row-15', '<span class="k">최저 호가 − 실거래</span><span class="v">+0억 6,000 (+4.3%)</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">+0억 8,000 (+5.8%)</span>')
detail_sub1('row-15', '<span class="v">10건 / 670세대</span>', '<span class="v">9건 / 670세대</span>')

# ---------- row-105 강남데시앙포레 34평: 최저 23억 5,000 → 24억 ----------
set_row('row-105', '<td class="price min">23억 5,000 <span class="flr">중/15층</span></td>',
        '<td class="price min">24억 <span class="flr">저/12층</span></td>')
set_row('row-105', '<td class="price avg">24억 3,333</td>', '<td class="price avg">24억 5,667</td>')

# ---------- row-112 가람 30평: 평균 변동, 대표매물 교체(중/5층) ----------
set_row('row-112', '<td class="price min">29억 5,000 <span class="flr warn-flr">1/5층</span></td>',
        '<td class="price min">29억 5,000 <span class="flr">중/5층</span></td>')
set_row('row-112', '<td class="price avg">30억 692</td>', '<td class="price avg">30억 538</td>')

# ---------- row-116 푸른마을 31평: 최저 22억 3,000 → 22억 8,000 ----------
set_row('row-116', '<td class="price min">22억 3,000 <span class="flr">고/13층</span></td>',
        '<td class="price min">22억 8,000 <span class="flr">고/13층</span></td>')
set_row('row-116', '<td class="price avg">25억 1,500</td>', '<td class="price avg">25억 1,917</td>')
set_row('row-116', '<td class="gap down">-6.3%</td>', '<td class="gap down">-4.2%</td>')
detail_sub1('row-116', '<span class="k">최저 호가 − 실거래</span><span class="v">-6.3%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-4.2%</span>')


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
    'row-7': ('2198', [
        (1, '2663572911', '15억', '133동 · 14/14층 · 남향', '깨끗 · 정상 · 남향 · 14/14층 탑층', '장미원공인중개사사무소', 1, '2026.11.23'),
        (2, '2667451355', '15억', '139동 · 1/13층 · 남향', '입주매물 · 특올수리 · 야탑초 역세권 · 아이키우기 좋아요', '부원공인중개사사무소', 1, '2026.12.11'),
        (3, '2668257909', '15억', '133동 · 14/14층 · 남향', '방 3 · 기본수리 · 깨끗 · 정상 · 탑층', '동부공인중개사사무소', 3, '2026.12.15'),
    ]),
    'row-15': ('11231', [
        (1, '2668738291', '14억 7,000', '702동 · 19/20층 · 남동향', '올수리 · 폴딩도어 방확장 · 학군우수 · 입주협의', '상록공인중개사사무소', 1, '2026.12.17'),
        (2, '2668420061', '14억 8,000', '703동 · 4/20층 · 남동향', '로얄동·로얄라인 · 방확장 · 2년전 샷시까지 올수리 · 깨끗·조용 · 신분당선 역세권', '믿음공인중개사사무소', 3, '2026.12.16'),
        (3, '2666999437', '14억 8,500', '703동 · 2/20층 · 남동향', '정상 · 전체샷시교체 · 올마루 · 방·전실확장 · 3층 높이', '랜드럭키공인중개사사무소', 1, '2026.12.09'),
    ]),
    'row-24': ('2229', [
        (1, '2668026438', '15억 7,000', '834동 · 2/15층 · 남향', '야탑역세권 · 남향 · 주인거주 · 부분수리', '한빛공인중개사사무소', 1, '2026.12.14'),
        (2, '2664319705', '15억 8,000', '834동 · 2/15층 · 남향', '부분수리 · 남향 · 야탑역 도보 5분', '신현대공인중개사사무소', 1, '2026.11.26'),
        (3, '2668317292', '15억 8,000', '834동 · 2/15층 · 남향', '기본 · 훤한뷰 · 종일 햇빛 · 야탑역 3분 · 정남향', '가결부동산공인중개사사무소', 3, '2026.12.16'),
    ]),
    'row-105': ('107799', [
        (1, '2665249269', '24억', '106동 · 저/12층 · 남향', '114A · 대모산조망 · 공원조망 · 구조좋은집', '데시앙강남은하수공인중개사사무소', 2, '2026.12.01'),
        (2, '2664128693', '24억 2,000', '114동 · 중/15층 · 남서향', '114A · 급매 · 로얄동·로얄라인 · 대모산 황톳길 · 광역교통망', '한부자원베일리공인중개사사무소', 1, '2026.11.25'),
        (3, '2666971480', '25억 5,000', '110동 · 중/15층 · 남향', '114C · 대모산뷰 최상 · 부분수리 · 선호타입 · 조용하고 깨끗', '강남데시앙공인중개사', 1, '2026.12.09'),
    ]),
    'row-112': ('860', [
        (1, '2668354675', '29억 5,000', '108동 · 중/5층 · 남향', '31 · 급매물 · 입주', '동원공인중개사사무소', 1, '2026.12.16'),
        (2, '2669502484', '29억 5,000', '108동 · 1/5층 · 남향', '집주인매물 · 입주조정 · 공동환영 · 조건 조정가능', '샘터공인중개사사무소', 1, '2026.12.21'),
        (3, '2667448992', '29억 6,000', '108동 · 중/5층 · 남향', '26.12.16 2,000만 하락(최초 29억 8,000) · 즉시입주 협의 · 방3·욕2 · 관리비 25만원', '부동산뉴스공인중개사', 1, '2026.12.11'),
    ]),
    'row-116': ('983', [
        (1, '2668443486', '23억', '110동 · 1/13층 · 동향', '방3화2 · 샷시포함 확장올수리 · 중문있음 · 중산고 · 일원역세권', '양지공인중개사사무소', 7, '2026.12.16'),
        (2, '2669389266', '23억', '110동 · 1/13층 · 동향', '급매 · 올수리 · 거실확장 · 초역세권 · 생활편리 · 학군우수 · 주인거주', '엘리트공인중개사사무소', 8, '2026.12.21'),
        (3, '2664050580', '25억 5,000', '110동 · 중/13층 · 동향', '31 · 집주인직매물 · 샷시교체올수리 · 일조권좋음 · 입주일협의', '가이드(단지내)공인중개사사무소', 1, '2026.11.25'),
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

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
