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


def set_min(rid, price, flr, cls='flr'):
    global h
    b = rowblock(rid).group(0)
    b2 = re.sub(r'<td class="price min">.*?</td>',
                '<td class="price min">' + price + ' <span class="' + cls + '">' + flr + '</span></td>',
                b, count=1, flags=re.S)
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
    """Replace old with new inside the detail block right after row rid (must occur exactly once)."""
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new) + h[j:]


def card(rank, c, no, price, loc, feat, metas):
    rk = '<div class="rank">%d</div>' % rank if rank == 1 else '<div class="rank g">%d</div>' % rank
    metah = ''.join('<span>%s</span>' % m for m in metas)
    featline = '                <div class="feat">%s</div>\n' % feat if feat else '\n'
    return ('<a class="deal deal-link" href="https://new.land.naver.com/complexes/%s?articleNo=%s" target="_blank" rel="noopener">\n'
            '              %s\n'
            '              <div class="body">\n'
            '                <div class="t1"><span class="p">%s</span> <span class="loc">%s</span></div>\n'
            '%s'
            '                <div class="meta">%s</div>\n'
            '              </div>\n'
            '            </a>\n') % (c, no, rk, price, loc, featline, metah)


def replace_top3(rid, cards_html):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    start_marker = '<h4><span class="bar"></span>최저가 매물 TOP 3</h4>\n'
    a = seg.index(start_marker) + len(start_marker)
    # end: the closing of the TOP3 box, right before the next box div
    end_marker = '              </div>\n              <div class="box">'
    b = seg.index(end_marker, a)
    newseg = seg[:a] + cards_html + seg[b:]
    h = h[:i] + newseg + h[j:]


# 1) Last updated + badge (변동: 하락 2 · 최저매물 빠짐 1)
sub1('Last updated: 2026-12-17 09:00 KST', 'Last updated: 2026-12-17 12:00 KST')
sub1('<span class="chg-badge">직전 점검(12-16 18:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-17 09:00) 대비 최저가 하락 2건 · 최저매물 빠짐 1건</span>')

# 2) chg-list: prepend 장미1단지코오롱 27평 하락, 장미8단지현대 27평 하락, 올림픽훼밀리타운 31평 최저매물 빠짐
new_items = (
    '<li class="chg-item"><a class="nm" href="#row-10">장미1단지코오롱 27평</a>'
    '<span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">14억 9,000 → <b>14억 7,000</b> · 132동 14/14층 남향 91㎡ (대성, 중개사 3곳 14.7억 신규, 확인 26.12.17)</span>'
    '<span class="chg-diff down">-2,000만</span><span class="chg-time">12-17 12:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-23">장미8단지현대 27평</a>'
    '<span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">14억 5,000 → <b>14억 3,000</b> · 835동 2/15층 남향 90㎡ (가결부동산, 3곳, 12.12 인하) / 809동 2/15층 남향 91㎡ (삼일, 2곳, 확인 26.12.17)</span>'
    '<span class="chg-diff down">-2,000만</span><span class="chg-time">12-17 12:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-117">올림픽훼밀리타운 31평</a>'
    '<span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">22억 4,500 → <b>22억 7,000</b> · 102동 중/15층 남향 104A 84㎡ (미래원, 확인 26.12.17; 302동 저/15층 22.4억 매물 소멸)</span>'
    '<span class="chg-diff up">+2,500만</span><span class="chg-time">12-17 12:00 점검</span></li>\n')
sub1('<ul class="chg-list">\n', '<ul class="chg-list">\n' + new_items)

# 3) row cells
set_avg('row-7', '15억 1,909')
set_min('row-10', '14억 7,000', '14/14층(탑층)', 'flr warn-flr'); set_avg('row-10', '15억 875'); set_cnt('row-10', '16건')
set_avg('row-17', '18억 2,045'); set_cnt('row-17', '22건')
set_min('row-23', '14억 3,000', '2/15층', 'flr'); set_avg('row-23', '14억 9,261'); set_cnt('row-23', '23건')
set_avg('row-26', '18억 1,364')
set_avg('row-47', '19억 5,100'); set_cnt('row-47', '10건')
set_avg('row-101', '23억 9,071'); set_cnt('row-101', '28건')
set_avg('row-103', '28억 833')
set_avg('row-107', '25억 588'); set_cnt('row-107', '17건')
set_avg('row-112', '30억 1,538')
set_avg('row-113', '27억 4,750'); set_cnt('row-113', '12건')
set_min('row-117', '22억 7,000', '중/15층', 'flr'); set_avg('row-117', '24억 9,667'); set_cnt('row-117', '33건')

# 4) gaps
set_gap('row-10', '+17.6%', 'up')
set_gap('row-23', '-5.9%', 'down')
set_gap('row-117', '-9.2%', 'down')

# 5) detail counts
detail_sub1('row-7', '12건 / 1,134세대', '11건 / 1,134세대')
detail_sub1('row-10', '13건 / 1,082세대', '16건 / 1,082세대')
detail_sub1('row-17', '21건 / 1,184세대', '22건 / 1,184세대')
detail_sub1('row-23', '25건 / 2,136세대', '23건 / 2,136세대')
detail_sub1('row-26', '23건 / 1,124세대', '22건 / 1,124세대')
detail_sub1('row-47', '11건 / 116세대', '10건 / 116세대')
detail_sub1('row-101', '27건 / 645세대', '28건 / 645세대')
detail_sub1('row-107', '16건 / 570세대', '17건 / 570세대')
detail_sub1('row-113', '14건 / 628세대', '12건 / 628세대')
detail_sub1('row-117', '34건 / 4,494세대', '33건 / 4,494세대')

# 6) row-10 상세: warn 호가 + 최저 호가 − 실거래
detail_sub1('row-10', '호가 14억 9,000~15억대 초반이 현재 시세입니다.', '호가 14억 7,000~15억대 초반이 현재 시세입니다.')
detail_sub1('row-10', '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">2억 4,000 (+19.2%)</span></div>',
            '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">2억 2,000 (+17.6%)</span></div>')

# 7) row-117 상세: 최저 호가 − 실거래 + warn 병합 설명
detail_sub1('row-117', '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-10.2%</span></div>',
            '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-9.2%</span></div>')
detail_sub1('row-117', '31평대는 103B(17건·최저 22억 4,500)와 104A(18건·최저 22억 9,500)를 합산했습니다.',
            '31평대는 103B(14건·최저 23억 5,000)와 104A(19건·최저 22억 7,000)를 합산했습니다.')

# 8) 상세 TOP 3 교체
c10 = (card(1, '2217', '2668514334', '14억 7,000', '132동 · 14/14층 · 남향', '화장실 2개 · 탑층 · 입주협의 · 올수리', ['대성공인중개사사무소', '확인매물', '확인 2026.12.17']) +
       card(2, '2217', '2668600774', '14억 7,000', '132동 · 고/14층 · 남향', '화장실 2개 · 층간소음 없는 탑층 · 입주협의 · 올수리 · 정상', ['부원공인중개사사무소', '확인매물', '확인 2026.12.17']) +
       card(3, '2217', '2668577486', '14억 7,000', '132동 · 고/14층 · 남향', '올수리 · 화장실 2개 · 정상 · 입주협의 · 탑층', ['동부공인중개사사무소', '확인매물', '확인 2026.12.17']))
replace_top3('row-10', c10)

c23 = (card(1, '2229', '2667637986', '14억 3,000', '835동 · 2/15층 · 남향', '샷시포함 특올수리 · 야탑역 3분 · 정남향 · 가격 인하', ['가결부동산공인중개사사무소', '중개사 3곳', '확인 2026.12.12']) +
       card(2, '2229', '2668667822', '14억 3,000', '809동 · 2/15층 · 남향', '급매 · 수리 · 입주협의 · 야탑역 가까운 로얄동', ['삼일공인중개사사무소', '중개사 2곳', '확인 2026.12.17']) +
       card(3, '2229', '2668494103', '14억 5,000', '835동 · 2/15층 · 남향', '탁 트인 거실 조망 · 올수리 · 입주협의', ['예스공인중개사사무소', '중개사 7곳', '확인 2026.12.16']))
replace_top3('row-23', c23)

c117 = (card(1, '610', '2668609126', '22억 7,000', '102동 · 중/15층 · 남향', '가원초앞 · 조합설립임박 · 역세권 (104A)', ['미래원공인중개사사무소', '확인매물', '확인 2026.12.17']) +
        card(2, '610', '2668631968', '22억 8,000', '102동 · 중/15층 · 남향', '32A 급매매 · 지하철·마트 3분 · 입지 좋은 동 (104A, 중개사 17곳)', ['우리공인중개사무소', '확인매물', '확인 2026.12.17']) +
        card(3, '610', '2668437959', '23억 5,000', '110동 · 중/15층 · 남향', '32B · 일부 확장 · 밝고 깨끗 · 입주일 협의 (103B)', ['부동산맥공인중개사사무소', '확인매물', '확인 2026.12.16']))
replace_top3('row-117', c117)

# 9) KPI
sub1('<b id="c-total">686</b>', '<b id="c-total">689</b>')
sub1('<div class="v" id="k-avg">21억 2,685</div>', '<div class="v" id="k-avg">21억 2,649</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 686건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 689건</small></div>')
sub1('<a href="#row-117" class="kpi kpi-link"><div class="k">실거래 대비 가장 낮은 곳 <span class="go">바로가기 ↓</span></div><div class="v" id="k-gap" style="font-size:15px">올림픽훼밀리타운 31평 <small style="color:#2563eb">-10.2%</small></div></a>',
     '<a href="#row-104" class="kpi kpi-link"><div class="k">실거래 대비 가장 낮은 곳 <span class="go">바로가기 ↓</span></div><div class="v" id="k-gap" style="font-size:15px">강남데시앙포레 25평 <small style="color:#2563eb">-8.2%</small></div></a>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
