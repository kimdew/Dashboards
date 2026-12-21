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
sub1('Last updated: 2026-12-21 12:00 KST', 'Last updated: 2026-12-21 15:00 KST')
sub1('<b id="c-total">684</b>', '<b id="c-total">690</b>')
sub1('id="k-avg">21억 2,431<', 'id="k-avg">21억 2,363<')
sub1('개 평형 · 684건', '개 평형 · 690건')
sub1('<span class="chg-badge">직전 점검(12-21 09:00) 대비 최저가 하락 1건 · 최저매물 빠짐 1건</span>',
     '<span class="chg-badge">직전 점검(12-21 12:00) 대비 최저가 하락 1건</span>')

# ---------- chg-list (newest first) ----------
anchor = '      <ul class="chg-list">\n'
assert h.count(anchor) == 1
new_items = (
    '<li class="chg-item"><a class="nm" href="#row-116">푸른마을 31평</a><span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">23억 → <b>22억 3,000</b> · 105동 고/13층 동향 103㎡ (단지내. 모두공인중개사사무소, 확인 26.12.15)</span>'
    '<span class="chg-diff down">-7,000만</span><span class="chg-time">12-21 15:00 점검</span></li>\n'
)
h = h.replace(anchor, anchor + new_items, 1)

# ---------- row cells ----------
# row-116 푸른마을 31평: 최저가 하락 + 평균 + gap
set_row('row-116', '<td class="price min">23억 <span class="flr">저/13층</span></td>',
        '<td class="price min">22억 3,000 <span class="flr">고/13층</span></td>')
set_row('row-116', '<td class="price avg">25억 3,250</td>', '<td class="price avg">25억 1,500</td>')
set_row('row-116', '<td class="gap down">-3.4%</td>', '<td class="gap down">-6.3%</td>')
detail_sub1('row-116', '<span class="k">최저 호가 − 실거래</span><span class="v">-3.4%</span>',
            '<span class="k">최저 호가 − 실거래</span><span class="v">-6.3%</span>')

# average / count changes
set_row('row-13', '<td class="price avg">13억 1,059</td>', '<td class="price avg">13억 1,118</td>')

set_row('row-15', '<td class="price avg">15억 3,650</td>', '<td class="price avg">15억 3,600</td>')

set_row('row-27', '<td class="price avg">20억 556</td>', '<td class="price avg">20억 400</td>')
set_row('row-27', '<td class="hh n">9건</td>', '<td class="hh n">10건</td>')
detail_sub1('row-27', '9건 / 1,124세대', '10건 / 1,124세대')

set_row('row-101', '<td class="price avg">23억 9,036</td>', '<td class="price avg">23억 8,857</td>')

set_row('row-103', '<td class="price avg">28억 235</td>', '<td class="price avg">28억 833</td>')
set_row('row-103', '<td class="hh n">17건</td>', '<td class="hh n">18건</td>')
detail_sub1('row-103', '17건 / 498세대', '18건 / 498세대')

set_row('row-104', '<td class="price avg">22억 5,100</td>', '<td class="price avg">22억 5,476</td>')
set_row('row-104', '<td class="hh n">20건</td>', '<td class="hh n">21건</td>')
detail_sub1('row-104', '20건 / 787세대', '21건 / 787세대')

set_row('row-106', '<td class="price avg">25억 3,500</td>', '<td class="price avg">25억 857</td>')
set_row('row-106', '<td class="hh n">6건</td>', '<td class="hh n">7건</td>')
detail_sub1('row-106', '6건 / 787세대', '7건 / 787세대')

set_row('row-108', '<td class="price avg">27억 6,000</td>', '<td class="price avg">27억 6,143</td>')
set_row('row-108', '<td class="hh n">20건</td>', '<td class="hh n">21건</td>')
detail_sub1('row-108', '20건 / 570세대', '21건 / 570세대')

set_row('row-109', '<td class="price avg">26억 1,692</td>', '<td class="price avg">26억 1,963</td>')
set_row('row-109', '<td class="hh n">26건</td>', '<td class="hh n">27건</td>')
detail_sub1('row-109', '26건 / 740세대', '27건 / 740세대')

set_row('row-115', '<td class="price avg">23억 2,923</td>', '<td class="price avg">23억 2,538</td>')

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
    'row-13': ('3745', [
        (1, '2665358455', '12억 5,000', '105동 · 저/18층 · 남서향', '정상입주 · 확장 · 화이트 올수리 · 매우 깨끗 · 지하주차장 엘베 연결', '열린공인중개사사무소', 1, '2026.12.02'),
        (2, '2668487230', '12억 5,000', '102동 · 1/18층 · 남동향', '입주협의 · 신분당선 · 수지학군 · 학원가 풍부한 생활 인프라 · 예쁜 산책로', '보금자리공인중개사사무소', 6, '2026.12.16'),
        (3, '2669070574', '12억 5,000', '108동 · 저/18층 · 남동향', '세안고 · 깨끗 · 신분당 수지구청역세 · 학군학원 우수 · 햇살 잘 듦', '연세공인중개사사무소', 2, '2026.12.19'),
    ]),
    'row-15': ('11231', [
        (1, '2666964370', '14억 5,000', '703동 · 9/20층 · 남동향', '급매 · 샷시교체 · 방1확장 · 씽크대·화장실 수리 · 2~3월 협의가능', '랜드럭키공인중개사사무소', 1, '2026.12.09'),
        (2, '2668738291', '14억 7,000', '702동 · 19/20층 · 남동향', '올수리 · 폴딩도어 방확장 · 학군우수 · 입주협의', '상록공인중개사사무소', 1, '2026.12.17'),
        (3, '2668420061', '14억 8,000', '703동 · 4/20층 · 남동향', '로얄동·로얄라인 · 방확장 · 2년전 샷시까지 올수리 · 깨끗·조용 · 신분당선 역세권', '믿음공인중개사사무소', 3, '2026.12.16'),
    ]),
    'row-23': ('2229', [
        (1, '2669379320', '14억 3,000', '835동 · 2/15층 · 남향', '27 급매 · 올수리 · 정상 · 야탑역 5분 · 추천물건', '뉴스공인중개사사무소', 3, '2026.12.21'),
        (2, '2668667822', '14억 3,000', '809동 · 2/15층 · 남향', '28 급매 · 수리 · 입주협의 · 야탑역 가까운 로얄동', '삼일공인중개사사무소', 2, '2026.12.17'),
        (3, '2668720672', '14억 3,000', '809동 · 2/15층 · 남향', '야탑역세권 급매물', '한길공인중개사사무소', 1, '2026.12.17'),
    ]),
    'row-27': ('2591', [
        (1, '2668203218', '19억 9,000', '410동 · 16/22층 · 남향', '수리특 · 내부샷시 · 작은방확장 · 로얄동 · 미금역세권 · 남향', '신한공인중개사', 1, '2026.12.15'),
        (2, '2669376203', '19억 9,000', '410동 · 16/22층 · 남향', '올수리 · 정상입주 · 판상형 · 남향 · 전망굿 · 생활편리 · 학군우수 · 더블역세권', '금토공인중개사', 1, '2026.12.21'),
        (3, '2668492365', '20억', '405동 · 2/22층 · 남향', '남향 · 샷시포함 올수리 · 정상입주 · 미금역 역세권 · 동간거리 넓음', '롯데선경공인중개사사무소', 4, '2026.12.16'),
    ]),
    'row-104': ('107799', [
        (1, '2667296271', '21억', '101동 · 저/13층 · 남향', '25 방3 화장실 2 · 대모산 숲세권 입구동', '데시앙강남은하수공인중개사사무소', 1, '2026.12.11'),
        (2, '2668575632', '21억', '101동 · 저/13층 · 남향', '25p · 입구동 · 대모산 숲세권 · 조용하고 깨끗 · 입주협의', '강남데시앙공인중개사', 1, '2026.12.17'),
        (3, '2668925387', '21억', '105동 · 저/15층 · 남향', '25 방3 화장실 2 · 대모산 숲세권 아파트', '데시앙강남은하수공인중개사사무소', 1, '2026.12.18'),
    ]),
    'row-107': ('991', [
        (1, '2665042932', '24억 9,000', '305동 · 3/5층 · 남향', '26 내부올수리 · 본인거주 · 좋은동층 · 잘맞춰드리겠습니다', '강남공인중개사사무소', 1, '2026.11.30'),
        (2, '2667472569', '24억 9,000', '305동 · 3/5층 · 남향', '주인의뢰 · 내부 올수리 · 재건축 · 입주 가능', '무늬공인중개사사무소', 15, '2026.12.14'),
        (3, '2667503553', '24억 9,000', '305동 · 3/5층 · 남향', '주인직매물 · 올수리 · 공동환영', '한솔공인중개사사무소', 1, '2026.12.11'),
    ]),
    'row-116': ('983', [
        (1, '2668091011', '22억 3,000', '105동 · 고/13층 · 동향', '햇살가득 채광굿 · 컨디션 매우좋음 · 최저가 · 지금이 기회 · 서두르세요', '단지내. 모두공인중개사사무소', 1, '2026.12.15'),
        (2, '2668443486', '23억', '110동 · 1/13층 · 동향', '방3화2 · 샷시포함 확장올수리 · 중문있음 · 중산고 · 일원역세권', '양지공인중개사사무소', 7, '2026.12.16'),
        (3, '2669389266', '23억', '110동 · 1/13층 · 동향', '급매 · 올수리 · 거실확장 · 초역세권 · 생활편리 · 학군우수 · 주인거주', '엘리트공인중개사사무소', 8, '2026.12.21'),
    ]),
    'row-117': ('610', [
        (1, '2669465152', '22억 8,000', '102동 · 중/15층 · 남향', '32A · 세안고 · 근저당 가능 · 정비구역지정 (104A)', '훼미리단지내탑공인중개사사무소', 19, '2026.12.21'),
        (2, '2668437959', '23억 5,000', '110동 · 중/15층 · 남향', '32B · 일부 확장 · 밝고 깨끗 · 입주일 협의 (103B)', '부동산맥공인중개사사무소', 1, '2026.12.16'),
        (3, '2669465455', '23억 5,000', '106동 · 고/15층 · 남향', '32A · 거실확장 · 지하철역 및 마트 인접 · 입주협의 (104A)', '훼미리단지내탑공인중개사사무소', 19, '2026.12.21'),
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
