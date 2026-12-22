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
sub1('Last updated: 2026-12-22 09:00 KST', 'Last updated: 2026-12-22 12:00 KST')
sub1('<b id="c-total">674</b>', '<b id="c-total">679</b>')
sub1('id="k-avg">21억 2,425<', 'id="k-avg">21억 2,280<')
sub1('개 평형 · 674건', '개 평형 · 679건')
sub1('강남데시앙포레 25평 <small style="color:#2563eb">-8.2%</small>',
     '강남데시앙포레 25평 <small style="color:#2563eb">-9.0%</small>')
sub1('<span class="chg-badge">직전 점검(12-21 18:00) 대비 최저매물 빠짐 3건</span>',
     '<span class="chg-badge">직전 점검(12-22 09:00) 대비 최저가 하락 3건 · 최저매물 빠짐 1건</span>')

# ---------- chg-list (newest first) ----------
anchor = '      <ul class="chg-list">\n'
assert h.count(anchor) == 1
new_items = (
    '<li class="chg-item"><a class="nm" href="#row-2">이매삼성 27평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">18억 → <b>17억 9,000</b> · 1017동 3/13층 남향 91㎡ (소망공인중개사사무소, 중개사 16곳, 확인 26.12.21; 1017동 3/13층 동일매물 묶음 18억 3,000→17억 9,000 인하, 직전 최저 1008동 중/13층 시계부동산 18억은 2위)</span>'
    '<span class="chg-diff down">-1,000만</span><span class="chg-time">12-22 12:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-35">이매청구 37평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">23억 → <b>22억 9,000</b> · 606동 9/17층 남서향 121㎡ (강남공인중개사사무소, 중개사 2곳, 확인 26.12.22; 호텔급 특올수리·시스템에어컨 5대, 매물 3→5건, 직전 최저 606동 12/17층 삼일 23억은 4위)</span>'
    '<span class="chg-diff down">-1,000만</span><span class="chg-time">12-22 12:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-104">강남데시앙포레 25평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">21억 → <b>20억 8,000</b> · 101동 저/13층 남향 81A 59㎡ (강남데시앙공인중개사, 확인 26.12.22; 급매·대모산 숲세권·입주협의)</span>'
    '<span class="chg-diff down">-2,000만</span><span class="chg-time">12-22 12:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-116">푸른마을 31평</a><span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">22억 8,000 → <b>22억 9,000</b> · 105동 저/13층 동향 103㎡ (단지내. 모두공인중개사사무소, 확인 26.12.22; 직전 최저 105동 고/13층 22억 8,000 매물 목록에서 소멸, 같은 동 새 매물)</span>'
    '<span class="chg-diff up">+1,000만</span><span class="chg-time">12-22 12:00 점검</span></li>\n'
)
h = h.replace(anchor, anchor + new_items, 1)

# ---------- avg / count only rows ----------
# row-23 장미8단지현대 27평
set_row('row-23', '<td class="price avg">14억 8,870</td>', '<td class="price avg">14억 9,000</td>')
set_row('row-23', '<td class="hh n">23건</td>', '<td class="hh n">24건</td>')
detail_sub1('row-23', '<span class="v">23건 / 2,136세대</span>', '<span class="v">24건 / 2,136세대</span>')

# row-26 까치롯데,선경 27평
set_row('row-26', '<td class="price avg">18억 957</td>', '<td class="price avg">18억 652</td>')

# row-37 이매진흥 31평
set_row('row-37', '<td class="price avg">20억 2,267</td>', '<td class="price avg">20억 2,750</td>')
set_row('row-37', '<td class="hh n">15건</td>', '<td class="hh n">16건</td>')
detail_sub1('row-37', '<span class="v">15건 / 828세대</span>', '<span class="v">16건 / 828세대</span>')

# row-38 이매진흥 37평
set_row('row-38', '<td class="price avg">22억 2,000</td>', '<td class="price avg">22억 600</td>')
set_row('row-38', '<td class="hh n">4건</td>', '<td class="hh n">5건</td>')
detail_sub1('row-38', '<span class="v">4건 / 828세대</span>', '<span class="v">5건 / 828세대</span>')

# row-39 아름1단지건영 37평
set_row('row-39', '<td class="price avg">18억 2,750</td>', '<td class="price avg">18억 3,000</td>')
set_row('row-39', '<td class="hh n">8건</td>', '<td class="hh n">9건</td>')
detail_sub1('row-39', '<span class="v">8건 / 706세대</span>', '<span class="v">9건 / 706세대</span>')

# row-105 강남데시앙포레 34평
set_row('row-105', '<td class="price avg">24억 5,667</td>', '<td class="price avg">24억 4,000</td>')

# row-108 한솔마을 33평
set_row('row-108', '<td class="price avg">27억 6,450</td>', '<td class="price avg">27억 6,143</td>')
set_row('row-108', '<td class="hh n">20건</td>', '<td class="hh n">21건</td>')
detail_sub1('row-108', '<span class="v">20건 / 570세대</span>', '<span class="v">21건 / 570세대</span>')

# row-112 가람 30평
set_row('row-112', '<td class="price avg">30억 538</td>', '<td class="price avg">30억 154</td>')

# row-115 푸른마을 25평
set_row('row-115', '<td class="price avg">23억 2,538</td>', '<td class="price avg">23억 2,640</td>')
set_row('row-115', '<td class="hh n">26건</td>', '<td class="hh n">25건</td>')
detail_sub1('row-115', '<span class="v">26건 / 930세대</span>', '<span class="v">25건 / 930세대</span>')

# row-117 올림픽훼밀리타운 31평 (건수·평균)
set_row('row-117', '<td class="price avg">24억 9,909</td>', '<td class="price avg">24억 9,750</td>')
set_row('row-117', '<td class="hh n">33건</td>', '<td class="hh n">32건</td>')
detail_sub1('row-117', '<span class="v">33건 / 4,494세대</span>', '<span class="v">32건 / 4,494세대</span>')
detail_sub1('row-117', '103B(15건·최저 23억 5,000)', '103B(14건·최저 23억 5,000)')

# ---------- row-2 이매삼성 27평: 최저 18억 → 17억 9,000 ----------
set_row('row-2', '<td class="price min">18억 <span class="flr">중/13층</span></td>',
        '<td class="price min">17억 9,000 <span class="flr">3/13층</span></td>')
set_row('row-2', '<td class="price avg">18억 1,600</td>', '<td class="price avg">18억 800</td>')
set_row('row-2', '<td class="gap up">+9.1%</td>', '<td class="gap up">+8.5%</td>')
detail_sub1('row-2', '<span class="k">최저 호가 − 실거래</span><span class="v">1억 5,000 (+9.1%)</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">1억 4,000 (+8.5%)</span>')

# ---------- row-35 이매청구 37평: 최저 23억 → 22억 9,000 ----------
set_row('row-35', '<td class="price min">23억 <span class="flr">12/17층</span></td>',
        '<td class="price min">22억 9,000 <span class="flr">9/17층</span></td>')
set_row('row-35', '<td class="price avg">23억 3,333</td>', '<td class="price avg">22억 9,400</td>')
set_row('row-35', '<td class="gap up">+1.3%</td>', '<td class="gap up">+0.9%</td>')
set_row('row-35', '<td class="hh n">3건</td>', '<td class="hh n">5건</td>')
detail_sub1('row-35', '<span class="v">3건 / 710세대</span>', '<span class="v">5건 / 710세대</span>')

# ---------- row-104 강남데시앙포레 25평: 최저 21억 → 20억 8,000 ----------
set_row('row-104', '<td class="price min">21억 <span class="flr">저/13층</span></td>',
        '<td class="price min">20억 8,000 <span class="flr">저/13층</span></td>')
set_row('row-104', '<td class="price avg">22억 5,250</td>', '<td class="price avg">22억 5,150</td>')
set_row('row-104', '<td class="gap down">-8.2%</td>', '<td class="gap down">-9.0%</td>')
detail_sub1('row-104', '<span class="k">최저 호가 − 실거래</span><span class="v">-8.2%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-9.0%</span>')

# ---------- row-116 푸른마을 31평: 최저 22억 8,000 → 22억 9,000 (최저매물 빠짐) ----------
set_row('row-116', '<td class="price min">22억 8,000 <span class="flr">고/13층</span></td>',
        '<td class="price min">22억 9,000 <span class="flr">저/13층</span></td>')
set_row('row-116', '<td class="price avg">25억 1,917</td>', '<td class="price avg">25억 2,000</td>')
set_row('row-116', '<td class="gap down">-4.2%</td>', '<td class="gap down">-3.8%</td>')
detail_sub1('row-116', '<span class="k">최저 호가 − 실거래</span><span class="v">-4.2%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-3.8%</span>')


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
    'row-2': ('2493', [
        (1, '2669277133', '17억 9,000', '1017동 · 3/13층 · 남향', '하시입주 · 확장형 · 최근샷시포함 화이트톤 특올수리 · 2차선도지구 선정 · 집상태 최상', '소망공인중개사사무소', 16, '2026.12.21'),
        (2, '2666178465', '18억', '1008동 · 중/13층 · 동향', '입주 가능 · 공동 환영 · 전망 좋고 따뜻한 집', '시계 부동산 중개법인 주식회사', 1, '2026.12.05'),
        (3, '2668930193', '18억', '1008동 · 12/13층 · 동향', '동향 · 올수리 · 28년 12월 세안고 · 전망우수', '삼일공인중개사사무소', 4, '2026.12.18'),
    ]),
    'row-5': ('2510', [
        (1, '2669519060', '18억', '1102동 · 저/17층 · 동향', '32 정상입주 · 올수리 · 동향', '이매촌삼성공인중개사사무소', 7, '2026.12.22'),
        (2, '2669317128', '18억 5,000', '1107동 · 7/20층 · 동향', '급매 · 협의 · 2차정비구역지정 · 트인전망 · 확장올수리 · 이매중학군', '뱅크공인중개사사무소', 5, '2026.12.21'),
        (3, '2669035068', '19억', '1107동 · 8/20층 · 동향', '확장올수리 · 2월입주가능 · 전망 · 주차넉넉함 · 이매중', '삼환공인중개사사무소', 1, '2026.12.19'),
    ]),
    'row-23': ('2229', [
        (1, '2668667822', '14억 3,000', '809동 · 2/15층 · 남향', '28 급매 · 수리 · 입주협의 · 야탑역 가까운 로얄동', '삼일공인중개사사무소', 2, '2026.12.17'),
        (2, '2668720672', '14억 3,000', '809동 · 2/15층 · 남향', '야탑역세권 급매물', '한길공인중개사사무소', 1, '2026.12.17'),
        (3, '2669162815', '14억 3,000', '809동 · 2/15층 · 남향', '샷시포함 내부전체수리 · 훤한 뷰 · 넓은 실내 · 인기동', '가결부동산공인중개사사무소', 3, '2026.12.19'),
    ]),
    'row-35': ('2555', [
        (1, '2669551991', '22억 9,000', '606동 · 9/17층 · 남서향', '호텔급 특올수리 · 시스템에어컨 5대 · 단지내 안말초 · 초품아', '강남공인중개사사무소', 2, '2026.12.22'),
        (2, '2669611601', '22억 9,000', '606동 · 9/17층 · 남서향', '샷시포함 확장특올수리 · 용적률 우수 · 단지내 초등학교', '명성공인중개사사무소', 1, '2026.12.22'),
        (3, '2669627323', '22억 9,000', '606동 · 9/17층 · 남서향', '호텔급 특올수리 · 시스템에어컨 5대 · 초품아 · 이매더블역세권', '이매연세공인중개사사무소', 1, '2026.12.22'),
    ]),
    'row-53': ('2440', [
        (1, '2669639816', '24억 5,000', '705동 · 5/9층 · 동향', '입주 · 선호단지 · 샷시포함 특올수리 · GTX초역 등 4역세권', '희망공인중개사사무소', 6, '2026.12.22'),
        (2, '2663804340', '25억', '705동 · 2/9층 · 동향', '세안고 매매 · GTX 초역세권 · 전망 · 수리', '문화공인중개사사무소', 1, '2026.11.24'),
        (3, '2666021929', '25억', '705동 · 7/9층 · 동향', '샷시포함 올수리 · 입주일 협의 · 투자성 우수 · 거주만족도 최상', '도우미공인중개사사무소', 2, '2026.12.04'),
    ]),
    'row-104': ('107799', [
        (1, '2669565413', '20억 8,000', '101동 · 저/13층 · 남향', '25p · 급매 · 대모산 숲세권 · 조용하고 깨끗 · 입주협의', '강남데시앙공인중개사', 1, '2026.12.22'),
        (2, '2667296271', '21억', '101동 · 저/13층 · 남향', '25 방3 화장실 2 · 대모산 숲세권 입구동', '데시앙강남은하수공인중개사사무소', 1, '2026.12.11'),
        (3, '2668941555', '21억', '101동 · 저/13층 · 남향', '25p · 입구동 · 대모산 숲세권 · 조용하고 깨끗 · 입주협의', '강남데시앙공인중개사', 1, '2026.12.18'),
    ]),
    'row-116': ('983', [
        (1, '2669561007', '22억 9,000', '105동 · 저/13층 · 동향', '햇살가득 채광굿 · 컨디션 매우좋음 · 최저가 · 입주협의', '단지내. 모두공인중개사사무소', 1, '2026.12.22'),
        (2, '2669588412', '23억', '110동 · 1/13층 · 남향', '31 급매 · 최근특올수리 · 입주', '동원공인중개사사무소', 10, '2026.12.22'),
        (3, '2669636122', '23억', '110동 · 1/13층 · 동향', '방3화2 · 샷시포함 확장올수리 · 중문있음 · 중산고 · 일원역세권', '양지공인중개사사무소', 7, '2026.12.22'),
    ]),
    'row-117': ('610', [
        (1, '2669608370', '22억 8,000', '102동 · 중/15층 · 남향', '32A · 로열동 로열층 · 마트·편의시설 · 초역세권 · 세안고 · 조합설립임박 (104A)', '올림픽LG공인중개사사무소', 19, '2026.12.22'),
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
    e = b.index(ENDM, s)
    old_mid = b[s:e]
    keep = '\n              </div>' if old_mid.rstrip().endswith('</div>') else ''
    entries = '\n' + '\n'.join(entry(c, *t) for t in tops) + keep
    b2 = b[:s] + entries + b[e:]
    h = h.replace(b, b2, 1)
    done.add(rid)
assert done == set(UP), (done, set(UP))

open(p, 'w', encoding='utf-8').write(h)
print('written, delta chars', len(h) - orig_len)
