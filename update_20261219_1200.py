import re
p = 'index.html'
h = open(p, encoding='utf-8').read()


def sub1(old, new, cnt=1):
    global h
    n = h.count(old)
    assert n == cnt, (n, old[:120])
    h = h.replace(old, new)


def rowblock(rid):
    m = re.search(r'<tr class="row"[^>]*id="' + rid + r'">.*?</tr>', h, re.S)
    assert m, rid
    return m


def set_avg(rid, new):
    global h
    b = rowblock(rid).group(0)
    b2 = re.sub(r'<td class="price avg">[^<]*<', '<td class="price avg">' + new + '<', b, count=1)
    assert b2 != b, rid
    h = h.replace(b, b2, 1)


def set_cnt(rid, new):
    global h
    b = rowblock(rid).group(0)
    b2 = re.sub(r'<td class="hh[^"]*">[^<]*<', '<td class="hh n">' + new + '<', b, count=1)
    assert b2 != b, rid
    h = h.replace(b, b2, 1)


def set_gap(rid, new, cls):
    global h
    b = rowblock(rid).group(0)
    b2 = re.sub(r'<td class="gap[^"]*">[^<]*</td>', '<td class="gap ' + cls + '">' + new + '</td>', b, count=1)
    assert b2 != b, rid
    h = h.replace(b, b2, 1)


def detail_span(rid):
    i = h.index('id="' + rid + '"')
    j = h.index('</details>', i)
    return i, j


def detail_sub1(rid, old, new):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new) + h[j:]


# 1) Last updated + badge (최저가 하락 1건)
sub1('Last updated: 2026-12-19 09:00 KST', 'Last updated: 2026-12-19 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-18 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-19 09:00) 대비 최저가 하락 1건</span>')

# 2) chg-list 새 항목 (맨 앞에 추가)
anchor = '      <ul class="chg-list">\n'
assert h.count(anchor) == 1
new_item = ('<li class="chg-item"><a class="nm" href="#row-110">상록수 30평</a><span class="chg-tag down">최저가 하락</span>'
            '<span class="chg-val">27억 9,000 → <b>27억</b> · 204동 중/5층 남향 101.4㎡ (샘터, 확인 26.12.19 신규; 집주인 매물)</span>'
            '<span class="chg-diff down">-9,000만</span><span class="chg-time">12-19 12:00 점검</span></li>\n')
h = h.replace(anchor, anchor + new_item, 1)

# 3) row cells: 상록수 30평 최저가 하락 + 평균/건수 갱신
b = rowblock('row-110').group(0)
b2 = b.replace('<td class="price min">27억 9,000 <span class="flr warn-flr">1/5층</span></td>',
               '<td class="price min">27억 <span class="flr">중/5층</span></td>', 1)
assert b2 != b
h = h.replace(b, b2, 1)
set_avg('row-110', '29억 4,059'); set_cnt('row-110', '17건'); set_gap('row-110', '-3.6%', 'down')

set_avg('row-109', '26억 1,963'); set_cnt('row-109', '27건')
set_avg('row-5', '19억 5,222'); set_cnt('row-5', '9건')
set_avg('row-13', '13억 1,059'); set_cnt('row-13', '17건')
set_avg('row-15', '15억 3,650')
set_avg('row-28', '12억 1,827'); set_cnt('row-28', '26건')
set_avg('row-33', '21억 818'); set_cnt('row-33', '11건')
set_avg('row-115', '23억 2,815')
set_avg('row-116', '25억 2,636')

# 4) detail counts
detail_sub1('row-5', '8건 / 572세대', '9건 / 572세대')
detail_sub1('row-13', '16건 / 1,044세대', '17건 / 1,044세대')
detail_sub1('row-28', '27건 / 1,239세대', '26건 / 1,239세대')
detail_sub1('row-33', '9건 / 710세대', '11건 / 710세대')
detail_sub1('row-109', '26건 / 740세대', '27건 / 740세대')
detail_sub1('row-110', '16건 / 740세대', '17건 / 740세대')

# 5) 상록수 30평 detail: TOP3 교체 + 실거래 대비
old_top = '''                <a class="deal deal-link" href="https://new.land.naver.com/complexes/868?articleNo=2666439369" target="_blank" rel="noopener">
              <div class="rank">1</div>
              <div class="body">
                <div class="t1"><span class="p">27억 9,000</span> <span class="loc">203동 · 1/5층 · 남향</span></div>
                <div class="feat">1층 급매</div>
                <div class="meta"><span>동원 · 확인 26.12.07</span></div>
              </div>
            </a>
                <a class="deal deal-link" href="https://new.land.naver.com/complexes/868?articleNo=2667424401" target="_blank" rel="noopener">
              <div class="rank g">2</div>
              <div class="body">
                <div class="t1"><span class="p">28억</span> <span class="loc">203동 · 1/5층 · 남향</span></div>
                
                <div class="meta"><span>한솔부부 · 확인 26.12.11</span></div>
              </div>
            </a>
                <a class="deal deal-link" href="https://new.land.naver.com/complexes/868?articleNo=2666692997" target="_blank" rel="noopener">
              <div class="rank g">3</div>
              <div class="body">
                <div class="t1"><span class="p">28억</span> <span class="loc">203동 · 1/5층 · 남향</span></div>
                
                <div class="meta"><span>일원뱅크 · 확인 26.12.07</span></div>
              </div>
            </a>'''
new_top = '''                <a class="deal deal-link" href="https://new.land.naver.com/complexes/868?articleNo=2669066887" target="_blank" rel="noopener">
              <div class="rank">1</div>
              <div class="body">
                <div class="t1"><span class="p">27억</span> <span class="loc">204동 · 중/5층 · 남향</span></div>
                <div class="feat">집주인 매물</div>
                <div class="meta"><span>샘터 · 확인 26.12.19</span></div>
              </div>
            </a>
                <a class="deal deal-link" href="https://new.land.naver.com/complexes/868?articleNo=2668251800" target="_blank" rel="noopener">
              <div class="rank g">2</div>
              <div class="body">
                <div class="t1"><span class="p">27억 9,000</span> <span class="loc">203동 · 중/5층 · 남향</span></div>
                
                <div class="meta"><span>리치골드 · 확인 26.12.15</span></div>
              </div>
            </a>
                <a class="deal deal-link" href="https://new.land.naver.com/complexes/868?articleNo=2666439369" target="_blank" rel="noopener">
              <div class="rank g">3</div>
              <div class="body">
                <div class="t1"><span class="p">28억</span> <span class="loc">203동 · 1/5층 · 남향</span></div>
                <div class="feat">1층 급매</div>
                <div class="meta"><span>동원 · 확인 26.12.07</span></div>
              </div>
            </a>'''
detail_sub1('row-110', old_top, new_top)
detail_sub1('row-110', '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-0.4%</span></div>',
            '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-3.6%</span></div>')

# 6) KPI
sub1('<b id="c-total">686</b>', '<b id="c-total">691</b>')
sub1('<div class="v" id="k-avg">21억 2,398</div>', '<div class="v" id="k-avg">21억 2,324</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 686건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 691건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
