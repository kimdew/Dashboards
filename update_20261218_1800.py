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
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    assert seg.count(old) == 1, (rid, seg.count(old), old[:80])
    h = h[:i] + seg.replace(old, new) + h[j:]


def card(rank, c, no, price, loc, feat, metas):
    rk = '<div class="rank">%d</div>' % rank if rank == 1 else '<div class="rank g">%d</div>' % rank
    metah = ''.join('<span>%s</span>' % m for m in metas)
    featline = '                <div class="feat">%s</div>\n' % feat if feat else ''
    meta_line = ('                <div class="meta">%s</div>\n' % metah) if metas else ''
    return ('<a class="deal deal-link" href="https://new.land.naver.com/complexes/%s?articleNo=%s" target="_blank" rel="noopener">\n'
            '              %s\n'
            '              <div class="body">\n'
            '                <div class="t1"><span class="p">%s</span> <span class="loc">%s</span></div>\n'
            '%s'
            '%s'
            '              </div>\n'
            '            </a>\n') % (c, no, rk, price, loc, featline, meta_line)


def replace_top3(rid, cards_html):
    global h
    i, j = detail_span(rid)
    seg = h[i:j]
    start_marker = '<h4><span class="bar"></span>최저가 매물 TOP 3</h4>\n'
    a = seg.index(start_marker) + len(start_marker)
    end_marker = '              </div>\n              <div class="box">'
    b = seg.index(end_marker, a)
    newseg = seg[:a] + cards_html + seg[b:]
    h = h[:i] + newseg + h[j:]


# 1) Last updated + badge (변동: 하락 3 · 최저매물 빠짐 1)
sub1('Last updated: 2026-12-18 15:00 KST', 'Last updated: 2026-12-18 18:00 KST')
sub1('<span class="chg-badge">직전 점검(12-18 12:00) 대비 변동 없음</span>',
     '<span class="chg-badge">직전 점검(12-18 15:00) 대비 최저가 하락 3건 · 최저매물 빠짐 1건</span>')

# 2) chg-list prepend
new_items = (
    '<li class="chg-item"><a class="nm" href="#row-116">푸른마을 31평</a>'
    '<span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">24억 4,000 → <b>23억</b> · 110동 저/13층 동향 103.49㎡ (일원샘터, 중개사 2곳, 확인 26.12.18 신규; 거실확장·2년전 특올수리·화장실 2·주인직매물)</span>'
    '<span class="chg-diff down">-1억 4,000만</span><span class="chg-time">12-18 18:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-10">장미1단지코오롱 27평</a>'
    '<span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">14억 7,000 → <b>14억 5,000</b> · 126동 2/15층 남향 91㎡ (장미코오롱, 확인 26.12.18 신규; 급매·샷시포함 전체수리·2월 중순부터 입주)</span>'
    '<span class="chg-diff down">-2,000만</span><span class="chg-time">12-18 18:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-27">까치롯데,선경 32평</a>'
    '<span class="chg-tag down">최저가 하락</span>'
    '<span class="chg-val">20억 → <b>19억 9,000</b> · 410동 16/22층 남향 107㎡ (신한, 확인 26.12.15; 수리특·내부샷시·작은방확장·로얄동·미금역세권)</span>'
    '<span class="chg-diff down">-1,000만</span><span class="chg-time">12-18 18:00 점검</span></li>\n'
    '<li class="chg-item"><a class="nm" href="#row-117">올림픽훼밀리타운 31평</a>'
    '<span class="chg-tag up">최저매물 빠짐</span>'
    '<span class="chg-val">22억 7,000 → <b>22억 8,000</b> · 102동 중/15층 남향 104A 84㎡ (서울, 중개사 19곳, 확인 26.12.18; 직전 최저 102동 중/15층 미래원 22.7억 매물 소멸)</span>'
    '<span class="chg-diff up">+1,000만</span><span class="chg-time">12-18 18:00 점검</span></li>\n')
sub1('<ul class="chg-list">\n', '<ul class="chg-list">\n' + new_items)

# 3) row cells
set_avg('row-8', '16억 4,714'); set_cnt('row-8', '7건')
set_min('row-10', '14억 5,000', '2/15층', 'flr'); set_avg('row-10', '15억 176')
set_avg('row-13', '13억 938'); set_cnt('row-13', '16건')
set_min('row-27', '19억 9,000', '16/22층', 'flr'); set_avg('row-27', '20억 556')
set_avg('row-28', '12억 2,166')
set_avg('row-112', '30억 1,462'); set_cnt('row-112', '13건')
set_min('row-116', '23억', '저/13층', 'flr'); set_avg('row-116', '25억 4,083'); set_cnt('row-116', '12건')
set_min('row-117', '22억 8,000', '중/15층', 'flr'); set_avg('row-117', '24억 9,909'); set_cnt('row-117', '33건')

# 4) gaps
set_gap('row-10', '+16.0%', 'up')
set_gap('row-27', '+2.1%', 'up')
set_gap('row-116', '-3.4%', 'down')
set_gap('row-117', '-8.8%', 'down')

# 5) detail counts / texts
detail_sub1('row-8', '6건 / 1,134세대', '7건 / 1,134세대')
detail_sub1('row-13', '13건 / 1,044세대', '16건 / 1,044세대')
detail_sub1('row-112', '12건 / 496세대', '13건 / 496세대')
detail_sub1('row-116', '11건 / 930세대', '12건 / 930세대')
detail_sub1('row-117', '34건 / 4,494세대', '33건 / 4,494세대')

# 5b) detail gaps and warns
detail_sub1('row-10', '호가 14억 7,000~15억대 초반이 현재 시세입니다.', '호가 14억 5,000~15억대 초반이 현재 시세입니다.')
detail_sub1('row-10', '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">2억 2,000 (+17.6%)</span></div>',
            '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">2억 0,000 (+16.0%)</span></div>')
detail_sub1('row-116', '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">+2.5%</span></div>',
            '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-3.4%</span></div>')
detail_sub1('row-117', '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-9.2%</span></div>',
            '<div class="rrow"><span class="k">최저 호가 − 실거래</span><span class="v">-8.8%</span></div>')
detail_sub1('row-117', '31평대는 103B(14건·최저 23억 5,000)와 104A(19건·최저 22억 7,000)를 합산했습니다.',
            '31평대는 103B(15건·최저 23억 5,000)와 104A(18건·최저 22억 8,000)를 합산했습니다.')

# 6) TOP3 replacements
c10 = (card(1, '2217', '2668879450', '14억 5,000', '126동 · 2/15층 · 남향', '급매 · 샷시포함 전체수리 · 2월 중순부터 입주', ['장미코오롱공인중개사사무소', '확인매물', '확인 2026.12.18']) +
       card(2, '2217', '2668514334', '14억 7,000', '132동 · 14/14층(탑층) · 남향', '화장실 2개 · 탑층 · 입주협의 · 올수리', ['대성공인중개사사무소', '확인매물', '확인 2026.12.17']) +
       card(3, '2217', '2668600774', '14억 7,000', '132동 · 고/14층 · 남향', '화장실 2개 · 층간소음 없는 탑층 · 입주협의 · 올수리 · 정상', ['부원공인중개사사무소', '확인매물', '확인 2026.12.17']))
replace_top3('row-10', c10)

c27 = (card(1, '2591', '2668203218', '19억 9,000', '410동 · 16/22층 · 남향', '수리특 · 내부샷시 · 작은방확장 · 로얄동 · 미금역세권', ['신한공인중개사', '확인매물', '확인 2026.12.15']) +
       card(2, '2591', '2665908118', '20억', '405동 · 2/22층 · 남향', '방3·욕실2 · 확인 26.11.25', ['중개사 5곳']) +
       card(3, '2591', '2665676644', '20억', '405동 · 2/22층 · 남향', '방3·욕실2 · 확인 26.11.25', ['중개사 5곳']))
replace_top3('row-27', c27)

c116 = (card(1, '983', '2669023410', '23억', '110동 · 저/13층 · 동향', '거실확장 · 2년전 특올수리 · 화장실 2 · 주인직매물', ['일원샘터공인중개사사무소', '중개사 2곳', '확인 2026.12.18']) +
        card(2, '983', '2668091011', '24억 4,000', '105동 · 고/13층 · 동향', '햇살가득 채광굿 · 컨디션 매우좋음 · 즉시입주 협의', ['단지내. 모두', '확인 2026.12.15']) +
        card(3, '983', '2666941656', '24억 5,000', '110동 · 1/13층 · 동향', '', ['엘리트', '확인 2026.12.09']))
replace_top3('row-116', c116)

c117 = (card(1, '610', '2669010543', '22억 8,000', '102동 · 중/15층 · 남향', '귀한 A타입 · 세안고 · 근저당 가능 · 조합설립 임박 (104A)', ['서울공인중개사사무소', '중개사 19곳', '확인 2026.12.18']) +
        card(2, '610', '2668631968', '22억 8,000', '102동 · 중/15층 · 남향', '32A 급매매 · 지하철·마트 3분 · 입지 좋은 동 (104A, 중개사 17곳)', ['우리공인중개사사무소', '확인매물', '확인 2026.12.17']) +
        card(3, '610', '2668437959', '23억 5,000', '110동 · 중/15층 · 남향', '32B · 일부 확장 · 밝고 깨끗 · 입주일 협의 (103B)', ['부동산맥공인중개사사무소', '확인매물', '확인 2026.12.16']))
replace_top3('row-117', c117)

# 7) KPI
sub1('<b id="c-total">694</b>', '<b id="c-total">697</b>')
sub1('<div class="v" id="k-avg">21억 2,602</div>', '<div class="v" id="k-avg">21억 2,552</div>')
sub1('<div class="v" id="k-rows">58<small>개 평형 · 694건</small></div>',
     '<div class="v" id="k-rows">58<small>개 평형 · 697건</small></div>')

open(p, 'w', encoding='utf-8').write(h)
print('ok')
