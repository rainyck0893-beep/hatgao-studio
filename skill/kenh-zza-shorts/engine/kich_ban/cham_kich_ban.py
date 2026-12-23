#!/usr/bin/env python3
"""CHẤM KỊCH BẢN TRƯỚC KHI DỰNG HÌNH (lớp Kịch bản 23/12). Chỉ cần Python 3, không cài thêm gì, chạy dưới 1 giây.

  python3 -I cham_kich_ban.py cham tap12.kb [tap12_b.kb ...] [--cu tap_cu] [--gon]
        Chấm 9 mục /100, nói lý do và cách sửa, xếp theo số điểm lấy lại được. Nhiều file: in thêm bảng so phương án.
  python3 -I cham_kich_ban.py ma tap12.kb --bpm 120
        Bắn mốc vào phách và in khung mã (T, CHU, SU_KIEN gợi ý) để dán vào file tập epNN.
  python3 -I cham_kich_ban.py so_ban_dung tap12.kb out/HatGao_Tap12_chu.json
        So kịch bản với bản đã render (nhật ký chữ make.py/render_song_song.py ghi): chữ thiếu, lệch giờ, hiện quá ngắn.
  python3 -I cham_kich_ban.py giu_chan 8 [--kb tap_cu/tap08.kb] [--du_lieu du_lieu/giu_chan_kenh.json]
        Đường giữ chân của một tập SO VỚI CÁC TẬP KHÁC Ở CÙNG GIÂY (cách so đúng, Sổ tay bài 43), kèm mốc truyện.
  python3 -I cham_kich_ban.py mau          In mẫu file .kb trống.

Công cụ đo CẤU TRÚC (mốc giây, nhân quả, tải chữ, cài – trả, lặp ý). Nó KHÔNG biết truyện có buồn cười không:
phần đó do tác tử Kiểm duyệt độc lập chấm bằng thang trong SKILL.md mục 3l. Định dạng .kb: xem DINH_DANG.md."""
import argparse, glob, json, os, re, sys, unicodedata

LOAI = {'MOC', 'TUA', 'MUON', 'NHUNG', 'THU1', 'THU2', 'THU3', 'DINH', 'LAT', 'HAU', 'PHAN', 'LANG', 'CAI', 'CHOT', 'DUOI', 'HOI', 'VONG', 'CANH'}
CO_CHE = {'hieu_lam', 'phan_tac_dung', 'vat_phan_chu', 'biet_truoc', 'lat_vai', 'bien_dang', 'may_moc', 'dung_nham',
          'kich_co', 'choi_chu', 'goi_lai', 'mat_tinh_bo', 'nga_va'}
CPS_TOT, CPS_TOI_DA = 13.0, 17.0       # ký tự/giây: chuẩn phụ đề tiếng Việt của Netflix (trẻ em 13, người lớn 17)
TRONG_SO = [('moc', 'Móc 0–2 giây', 16), ('vao', 'Vào việc và vùng 4–10 giây', 16), ('nhan_qua', 'Nhân quả', 10),
            ('leo', 'Leo thang', 10), ('dao', 'Cú đảo, cài và trả', 14), ('hai', 'Hài hình thể', 10),
            ('chu', 'Tải chữ và nhịp thở', 10), ('ket', 'Kết và nối vòng', 8), ('moi', 'Mới so với 3 tập trước', 6)]


class Loi(Exception):
    pass


def tieng(s):      # đếm tiếng (chữ cách nhau bằng dấu cách, bỏ dấu câu)
    return len([w for w in re.split(r'[\s…]+', s) if re.search(r'\w', w)])


def gon(s):
    s = unicodedata.normalize('NFD', s.lower().replace('đ', 'd'))
    return re.sub(r'[^a-z0-9]+', '', ''.join(c for c in s if not unicodedata.combining(c)))


def doc(duong):
    """Đọc file .kb → dict(dau, dong, loi)."""
    dau, dong, loi, than = {}, [], [], False
    for so, l in enumerate(open(duong, encoding='utf-8-sig'), 1):
        l = l.strip()
        if not l or l.startswith('#'):
            continue
        if l.startswith('---'):
            than = True; continue
        if not than:
            if ':' not in l:
                loi.append(f'dòng {so}: phần đầu phải có dạng "khóa: giá trị"'); continue
            k, v = l.split(':', 1); dau[k.strip()] = v.strip(); continue
        o = [x.strip() for x in l.split('|')]
        o += [''] * (8 - len(o))
        try:
            t = float(o[0].replace(',', '.'))
        except ValueError:
            loi.append(f'dòng {so}: "{o[0]}" không phải số giây'); continue
        tt = {}
        for m in filter(None, (x.strip() for x in o[7].split(';'))):
            k, _, v = m.partition('='); tt[k.strip()] = v.strip() or '1'
        if o[1] not in LOAI:
            loi.append(f'dòng {so}: loại "{o[1]}" lạ, dùng một trong {", ".join(sorted(LOAI))}')
        for x in filter(None, tt.get('co_che', '').split(',')):
            if x.strip() not in CO_CHE:
                loi.append(f'dòng {so}: cơ chế hài "{x}" lạ')
        if o[6] and gon(o[6]) not in ('vivay', 'nhung', 'roi'):
            loi.append(f'dòng {so}: cột nối phải là VÌ VẬY, NHƯNG hoặc RỒI')
        dong.append(dict(t=t, loai=o[1], ai=o[2], hinh=o[3], chu=o[4], tieng=o[5], noi=gon(o[6]), tt=tt, so=so))
    if not dong:
        raise Loi(f'{duong}: không có dòng mốc nào sau "---"')
    if any(a['t'] > b['t'] for a, b in zip(dong, dong[1:])):
        loi.append('các mốc chưa xếp theo giây tăng dần (đã tự xếp)')
    dong.sort(key=lambda d: d['t'])
    try:
        L = float(dau.get('dai', '').replace(',', '.'))
    except ValueError:
        L = dong[-1]['t'] + 1.5; loi.append(f'thiếu "dai", tạm lấy {L:.1f} giây')
    for i, d in enumerate(dong):       # chữ tắt lúc nào: den= hoặc tới chữ kế tiếp, tối đa 3,5 giây
        if d['chu']:
            sau = next((e['t'] for e in dong[i + 1:] if e['chu']), L)
            d['den'] = float(d['tt']['den']) if 'den' in d['tt'] else min(sau, d['t'] + 3.5, L)
    return dict(ten=dau.get('ten', os.path.basename(duong)), dau=dau, dong=dong, L=L, loi=loi, file=duong)


# ------------------------------------------------------------------ chấm
def _bac(x, bang):
    """bang = [(ngưỡng, điểm), ...] tăng dần: x ≤ ngưỡng thì được điểm đó."""
    for ng, d in bang:
        if x <= ng + 1e-9:
            return d
    return 0.0


def _muc(d):
    try:
        return float(d['tt'].get('muc', 0))
    except ValueError:
        return 0.0


def cham(kb, cu=()):
    D, L, dau = kb['dong'], kb['L'], kb['dau']
    lay = lambda *ten: [d for d in D if d['loai'] in ten]
    mot = lambda *ten: next(iter(lay(*ten)), None)
    diem, ly, sua, co = {}, {}, [], []           # điểm 0–10, lý do, gợi ý (mục, điểm mất, câu), cờ đỏ

    def tinh(muc, cac):                          # cac = [(được, tối đa, lý do, gợi ý)]
        tong = sum(m for _, m, _, _ in cac); w = next(x[2] for x in TRONG_SO if x[0] == muc)
        diem[muc] = 10 * max(0.0, sum(d for d, _, _, _ in cac)) / tong
        ly[muc] = [f"{'✓' if d >= m - 1e-9 else '△' if d > 0 else '✗'} {r}" for d, m, r, _ in cac]
        sua.extend((muc, w * (m - max(d, 0)) / tong, g) for d, m, _, g in cac if g and d < m - 1e-9)

    hien = [d for d in D if d['hinh']]           # mốc có hình mới
    dung = lambda a, b: [d for d in hien if a - 1e-9 <= d['t'] < b]

    # 1. Móc
    m0 = D[0]; chu0 = [d for d in D if d['chu'] and d['t'] < 1.2]; n0 = sum(tieng(d['chu']) for d in chu0)
    vq, la = dau.get('vat_quen', ''), dau.get('la', '')
    doc_lap = gon(dau.get('can_tap_truoc', '')) in ('khong', 'k')
    tinh('moc', [
        (1.5 if vq else 0, 1.5, f'vật ai cũng nhận ra: {vq or "chưa ghi"}', 'Ghi "vat_quen": khung đầu phải có một vật người lạ nhận ra ngay (nhà, nồi cơm, con gà…).'),
        (2.0 if la else 0, 2.0, f'điều lạ thấy bằng mắt: {la or "chưa ghi"}', 'Ghi "la": vật quen đó đang ở trạng thái sai nào, thấy được khi tắt tiếng.'),
        (_bac(n0, [(6, 2.0), (9, 1.0)]), 2.0, f'{n0} tiếng trên hình trong 1,2 giây đầu', f'Khung đầu đang có {n0} tiếng, rút còn tối đa 6 để mắt xem hình trước.'),
        (2.0 if doc_lap else 0, 2.0, 'hiểu được khi chưa xem tập trước' if doc_lap else 'cần biết tập trước hoặc chưa ghi "can_tap_truoc: khong"', 'Khung đầu phải tự hiểu được: người lướt Shorts phần lớn chưa xem tập nào.'),
        ((1.0 if m0['ai'] else 0) + (0.5 if m0['tt'].get('may') in ('can', 'trung') else 0), 1.5, f"nhân vật ở khung 0: {m0['ai'] or 'không có'}, cỡ cảnh {m0['tt'].get('may', 'chưa ghi')}", 'Cho thấy mặt nhân vật ngay khung 0, cỡ cảnh cận hoặc trung.'),
        (1.0 if m0['t'] <= 0.05 and len(dung(0, 2.0)) >= 2 else 0, 1.0, f'{len(dung(0, 2.0))} thay đổi hình trong 2 giây đầu', 'Trong 2 giây đầu cần ít nhất 2 thay đổi thấy bằng hình.'),
    ])

    # 2. Vào việc, vùng 4–10
    mu, t1 = mot('MUON'), mot('THU1') or mot('DINH')
    tm, t1t = (mu['t'] if mu else 99), (t1['t'] if t1 else 99)
    goc = 0.0
    tu = mot('TUA')
    if tu:
        goc = tu['t']
    trong = sorted({4.0, 10.0} | {d['t'] for d in dung(4.0, 10.0)}); ho = max(((b - a, a) for a, b in zip(trong, trong[1:])), default=(6, 4))
    va = [d for d in dung(4.0, 8.0) if _muc(d) >= 2]
    tinh('vao', [
        (_bac(tm, [(2.5, 2.5), (3.5, 1.8), (5, .8)]), 2.5, f'nhân vật chính nói ý muốn ở giây {tm:g}' if mu else 'không có mốc MUON', 'Đưa ý muốn của nhân vật chính lên trước giây 2,5.'),
        (_bac(t1t, [(5.5, 2.5), (7, 1.5), (8, .7)]), 2.5, f'lần thử đầu ở giây {t1t:g}' if t1 else 'không có lần thử nào', 'Lần thử đầu trước giây 5,5: khán giả bỏ nhiều nhất ở giây 4–8.'),
        (_bac(ho[0], [(1.5, 3.0), (2.0, 2.0), (3.0, 1.0)]), 3.0, f'đoạn dài nhất không có hình mới trong giây 4–10: {ho[0]:.1f} giây (từ giây {ho[1]:g})', f'Chèn một việc THẤY ĐƯỢC vào khoảng giây {ho[1]:g}–{ho[1] + ho[0]:g} (chữ mới không tính).'),
        (2.0 if va else 0, 2.0, (f"cú va chạm hoặc biến dạng đầu tiên ở giây {va[0]['t']:g}" if va else 'giây 4–8 chưa có cú hình thể nào (muc ≥ 2)'), 'Cho hậu quả hình thể đầu tiên (muc ≥ 2) xảy ra trong giây 4–8.'),
    ])
    if not mu: co.append('Không có mốc MUON: người xem không biết nhân vật muốn gì.')
    if t1t > 8: co.append(f'Lần thử đầu ở giây {t1t:g}, sau giây 8.')

    # 3. Nhân quả
    nx = [d for d in D if d['noi']]; r = (sum(d['noi'] != 'roi' for d in nx) / len(nx)) if nx else 0
    roi = [d for d in nx if d['noi'] == 'roi']
    dinh = max(lay('DINH', 'THU3', 'LAT') or D, key=_muc)
    tu_gay = dinh['tt'].get('tu_gay') == '1'
    tinh('nhan_qua', [
        (7 * max(0, min(1, (r - .5) / .4)), 7, f'{len(nx) - len(roi)}/{len(nx)} mốc nối bằng VÌ VẬY hoặc NHƯNG', 'Đổi các mốc nối bằng RỒI thành VÌ VẬY/NHƯNG, hoặc bỏ: ' + ', '.join(f"giây {d['t']:g}" for d in roi[:4])),
        (3 if tu_gay else 0, 3, f"cú đỉnh (giây {dinh['t']:g}) " + ('do chính nhân vật gây ra' if tu_gay else 'không do nhân vật gây ra'), 'Để chính việc làm của Hạt Gạo gây ra cú đỉnh (tu_gay=1), không phải trời gió hay người ngoài.'),
    ])

    # 4. Leo thang
    th = [mot(x) for x in ('THU1', 'THU2', 'THU3')]; co3 = [x for x in th if x]
    cach = [x['tt'].get('cach', '') for x in co3]
    # mức của một lần thử = cú lớn nhất từ lúc thử tới trước lần thử sau
    moc = [x['t'] for x in co3] + [min(L, (co3[-1]['t'] + 6) if co3 else L)]
    ms = [max((_muc(d) for d in D if a - 1e-9 <= d['t'] < b), default=0) for a, b in zip(moc, moc[1:])]
    tang = len(ms) >= 2 and all(a < b for a, b in zip(ms, ms[1:]))
    kc = [round(b - a, 1) for a, b in zip([x['t'] for x in co3], [x['t'] for x in co3][1:])]
    lat = mot('LAT')
    pha = bool(lat and len(co3) == 3 and -0.01 <= lat['t'] - co3[2]['t'] <= 6)
    tinh('leo', [
        (len(co3), 3, f'{len(co3)} lần thử', 'Cần 3 lần thử: hai lần đầu dạy quy luật, lần ba phá quy luật.'),
        (3 if len(co3) == 3 and all(cach) and len(set(cach)) == 3 else 1.5 if len(set(filter(None, cach))) == 2 else 0, 3, 'cách thử: ' + (' → '.join(c or '?' for c in cach) or 'chưa ghi'), 'Mỗi lần thử một CÁCH khác nhau (ghi cach=).'),
        (2 if tang else 0, 2, 'mức độ ' + (' → '.join(f'{m:g}' for m in ms) or 'chưa ghi'), 'Mỗi lần phải to hơn lần trước (muc tăng dần).'),
        (2 if pha else 0, 2, 'lần ba phá quy luật' if pha else 'cú đảo không nằm trong 6 giây sau lần thử ba', 'Đặt cú đảo (LAT) trong 6 giây sau lần thử ba.'),
    ])

    # 5. Cú đảo, cài – trả
    cai, tra = {}, {}
    for d in D:
        for x in filter(None, (y.strip() for y in d['tt'].get('cai', '').split(','))): cai.setdefault(x, d['t'])
        for x in filter(None, (y.strip() for y in d['tt'].get('tra', '').split(','))): tra.setdefault(x, d['t'])
    tot = [k for k in tra if k in cai and tra[k] - cai[k] >= 4]
    ho_tra, ho_cai = [k for k in tra if k not in cai], [k for k in cai if k not in tra]
    giu = lambda d: next((e['t'] for e in hien if e['t'] > d['t'] + 1e-9), L) - d['t']     # hình của mốc này đứng được bao lâu
    cai_ng = [d for d in hien if d['tt'].get('cai')]; cai_du = [d for d in cai_ng if giu(d) >= .9 - 1e-9]
    dl, nh = dau.get('dang_le', ''), dau.get('nhung', '')
    hinh_lat = bool(lat and lat['hinh'] and lat['tt'].get('khong_chu') == '1')
    tl = lat['t'] / L if lat else 0
    tinh('dao', [
        (3 if dl and nh else 0, 3, f'Đáng lẽ {dl or "?"}, nhưng {nh or "?"}', 'Viết được câu "Đáng lẽ… nhưng…". Không viết được thì chưa có cú đảo.'),
        ((2 if .4 <= tl <= .8 else 1) if lat else 0, 2, f"cú đảo ở giây {lat['t']:g} ({tl:.0%} phim)" if lat else 'không có mốc LAT', 'Đặt cú đảo ở 40–80% độ dài phim.'),
        (2 if hinh_lat else 0, 2, 'cú đảo hiểu được khi che chữ' if hinh_lat else 'cú đảo còn dựa vào chữ hoặc chưa ghi khong_chu=1', 'Lộ cú đảo bằng HÌNH, chữ chỉ nhắc lại sau đó.'),
        (min(3, 1.5 * len(tot)) - .7 * len(ho_tra), 3, f"cài rồi trả: {', '.join(f'{k} ({cai[k]:g}→{tra[k]:g} giây)' for k in tot) or 'chưa có'}" + (f"; trả mà chưa cài: {', '.join(ho_tra)}" if ho_tra else '') + (f"; cài mà chưa trả: {', '.join(ho_cai)}" if ho_cai else ''),
         'Cần ít nhất 2 chi tiết được cho thấy trước đó từ 4 giây trở lên rồi mới dùng (cai= / tra=).'),
        (2 * len(cai_du) / len(cai_ng) if cai_ng else 0, 2, f'{len(cai_du)}/{len(cai_ng)} chi tiết cài đứng hình từ 0,9 giây' if cai_ng else 'chưa có chi tiết cài',
         'Chi tiết cài mà thoáng qua thì tới lúc trả thành vô lý. Cho mỗi cái đứng riêng ít nhất 0,9 giây: ' + ', '.join(f"giây {d['t']:g} ({d['tt']['cai']})" for d in cai_ng if d not in cai_du)),
    ])
    if not lat: co.append('Không có cú đảo (LAT).')

    # 6. Hài hình thể
    cc = {x.strip() for d in D for x in d['tt'].get('co_che', '').split(',') if x.strip()}
    cu_to = [d for d in D if _muc(d) >= 3]
    co_phan = [d for d in cu_to if any(e is not d and e['loai'] in ('PHAN', 'HAU', 'LANG') and 0 < e['t'] - d['t'] <= 1.5 for e in D) or d['tt'].get('phan') == '1']
    lang = any(0 < dinh['t'] - d['t'] <= 1.6 for d in lay('LANG'))
    may = {d['tt']['may'] for d in D if 'may' in d['tt']}
    canmat = [d for d in D if d['tt'].get('may') == 'can' and d['t'] > 2]
    tinh('hai', [
        (min(3.0, .75 * len(cc)), 3.0, f"{len(cc)} kiểu gây cười: {', '.join(sorted(cc)) or 'chưa ghi'}", 'Dùng ít nhất 4 kiểu gây cười khác nhau trong tập.'),
        (2.5 if 'biet_truoc' in cc else 0, 2.5, 'khán giả thấy trước nhân vật' if 'biet_truoc' in cc else 'chưa có lúc khán giả biết trước nhân vật', 'Thêm một lúc khán giả THẤY tai họa đang tới mà nhân vật chưa thấy (biet_truoc).'),
        (2.0 * len(co_phan) / len(cu_to) if cu_to else 0, 2.0, f'{len(co_phan)}/{len(cu_to)} cú lớn có phản ứng trong 1,5 giây sau đó', 'Sau mỗi cú lớn (muc ≥ 3) cắt sang MẶT người chịu trận trong 1,5 giây.'),
        (1.0 if lang else 0, 1.0, 'có nhịp lặng ngay trước cú đỉnh' if lang else 'cú đỉnh chưa có nhịp lặng phía trước', 'Đặt 0,4–0,8 giây im và đứng hình ngay trước cú đỉnh (LANG).'),
        (min(1.5, .5 * len(may & {'can', 'trung', 'toan'})) if len(canmat) >= 2 else .5 * (len(may) > 1), 1.5, f"cỡ cảnh dùng: {', '.join(sorted(may)) or 'chưa ghi'}, {len(canmat)} lần cận mặt sau giây 2", 'Dùng đủ cận, trung, toàn; ít nhất 2 lần cận mặt sau giây 2.'),
    ])

    # 7. Tải chữ
    C = [d for d in D if d['chu']]
    nhanh = sorted(((len(d['chu']) / max(.2, d['den'] - d['t']), d) for d in C if tieng(d['chu']) > 2), key=lambda x: -x[0])
    qua = [x for x in nhanh if x[0] > CPS_TOT + .5]; te = [x for x in nhanh if x[0] > CPS_TOI_DA]
    tong_t = sum(tieng(d['chu']) for d in C)
    de = [(a, b) for i, a in enumerate(C) for b in C[i + 1:] if b['t'] < a['den'] - .3]
    day = max(((sum(1 for e in hien if d['t'] - 1e-9 <= e['t'] < d['t'] + 3 - 1e-9), d['t']) for d in hien), key=lambda x: x[0], default=(0, 0))
    duoi_n = sum(1 for d in hien if d['t'] > max((lat or dinh)['t'], dinh['t']) + 5)
    tinh('chu', [
        (5 if not qua else 2.5 if not te else 0, 5, (f'nhanh nhất {nhanh[0][0]:.0f} ký tự/giây ở giây {nhanh[0][1]["t"]:g}' if nhanh else 'không có câu dài') , 'Giữ câu lâu hơn hoặc rút chữ: ' + '; '.join(f'"{d["chu"][:28]}" cần {len(d["chu"]) / CPS_TOT:.1f} giây' for _, d in qua[:3])),
        (_bac(tong_t, [(75, 3), (95, 1.5)]), 3, f'{tong_t} tiếng cả phim', f'Bớt chữ: đang {tong_t} tiếng, nên dưới 75.'),
        (_bac(day[0], [(4, 3), (5, 1.5)]), 3, f'chỗ dày nhất: {day[0]} hình mới trong 3 giây (từ giây {day[1]:g})', f'Giây {day[1]:g}–{day[1] + 3:g} có {day[0]} hình mới, gộp hoặc bỏ còn 4: người xem không kịp thấy.'),
        (_bac(duoi_n, [(7, 2), (9, 1)]), 2, f'{duoi_n} hình mới từ 5 giây sau cú lớn cuối cùng', f'Phần sau đỉnh có {duoi_n} ý, giữ 1–2 trò cười đuôi thôi.'),
        (2 if not de else 1 if len(de) == 1 else 0, 2, f'{len(de)} lần hai câu chữ đè giờ nhau', 'Mỗi lúc chỉ một câu: ' + '; '.join(f"giây {b['t']:g}" for _, b in de[:4])),
    ])
    for v, d in [x for x in te if x[1]['loai'] in ('MOC', 'MUON', 'LAT', 'CHOT', 'HOI')][:3]: co.append(f'Chữ "{d["chu"][:30]}" hiện {d["den"] - d["t"]:.1f} giây, phải đọc {v:.0f} ký tự/giây (tối đa 17).')

    # 8. Kết
    chot, duoi, hoi, vong = mot('CHOT'), mot('DUOI'), mot('HOI'), mot('VONG')
    sau_hoi = [d for d in hien if hoi and d['t'] > hoi['t'] and d is not hoi]
    cuoi = L - max((d['t'] for d in hien), default=0)
    tinh('ket', [
        (2.5 if duoi and chot and duoi['t'] >= chot['t'] else 1.0 if duoi else 0, 2.5, 'có cú đuôi sau câu chốt' if duoi and chot and duoi['t'] >= chot['t'] else 'chưa có cú đuôi sau câu chốt', 'Thêm một cú đuôi 1–2 giây sau câu chốt, tốt nhất là hậu quả thật của cú đảo.'),
        (min(2.5, 1.25 * len(sau_hoi)) if hoi else 0, 2.5, f'{len(sau_hoi)} việc xảy ra trong lúc hiện câu hỏi' if hoi else 'không có câu hỏi', 'Cho truyện chạy tiếp dưới câu hỏi, đừng để cuối phim chỉ còn chữ.'),
        (2.5 if vong and vong['hinh'] and vong['noi'] == 'vivay' else 1.2 if vong else 0, 2.5, 'khung cuối dẫn về khung đầu bằng nhân quả' if vong and vong['noi'] == 'vivay' else 'chưa nối vòng bằng nhân quả', 'Việc cuối cùng phải GÂY RA khung đầu (VONG, nối VÌ VẬY).'),
        (_bac(cuoi, [(1.0, 2.5), (1.8, 1.2)]), 2.5, f'{cuoi:.1f} giây cuối không có hình mới', 'Không để hình đứng quá 1 giây ở cuối phim.'),
    ])

    # 9. Mới so với 3 tập trước
    cu = [c for c in cu if c['file'] != kb['file']]
    try:
        so = float(dau.get('tap', '99')); cu = [c for c in cu if float(c['dau'].get('tap', '-1')) < so]
    except ValueError:
        pass
    cu = sorted(cu, key=lambda c: float(c['dau'].get('tap', '0') or 0))[-3:]
    kieu = lambda c, k: {gon(x) for x in c['dau'].get(k, '').split(',') if x.strip()}
    cac = []
    for k, m, ten in (('kieu_moc', 3, 'kiểu mở'), ('kieu_dinh', 4, 'kiểu cú đỉnh'), ('kieu_chot', 3, 'kiểu câu chốt')):
        minh = kieu(kb, k); trung = [c['dau'].get('tap', '?') for c in cu if kieu(c, k) & minh]
        cac.append((m * (0 if not minh else 1 - len(trung) / max(1, len(cu)) if cu else 1), m,
                    f"{ten}: {dau.get(k, 'chưa ghi')}" + (f", trùng tập {', '.join(trung)}" if trung else ''), f'Đổi {ten}, đang trùng tập {", ".join(trung)}.' if trung else f'Ghi "{k}".'))
    tinh('moi', cac)

    ve = [x for x in re.split(r'[,;]', re.sub(r'\(.*?\)', '', dau.get('moi_ve', ''))) if x.strip()]
    vang = [f'{len(ve)} thứ phải vẽ mới ({dau["moi_ve"]}): ca 5:30 nên tối đa 5.'] if len(ve) > 5 else []
    tong = sum(diem[k] * w / 10 for k, _, w in TRONG_SO)
    sua.sort(key=lambda x: -x[1])
    return dict(tong=round(tong, 1), diem={k: round(v, 1) for k, v in diem.items()}, ly=ly, sua=sua, co=co, vang=vang, moc=dict(muon=tm, thu1=t1t, tua=goc, dinh=dinh['t'], lat=lat['t'] if lat else None))


def in_cham(kb, k, chi_tiet=True):
    print(f"\n## {kb['ten']}: {k['tong']:.0f}/100" + ('  (CÓ CỜ ĐỎ, sửa trước khi dựng)' if k['co'] else '  (dựng được)' if k['tong'] >= 75 else '  (nên sửa thêm, mốc 75)'))
    for c in k['co']: print('  ⛔ ' + c)
    for c in k['vang']: print('  ⚠ ' + c)
    for l in kb['loi']: print('  ! ' + l)
    for m, ten, w in TRONG_SO:
        print(f"- {ten} ({w}): {k['diem'][m]:.1f}/10")
        if chi_tiet:
            for x in k['ly'][m]: print('    ' + x)
    if k['sua']:
        print('Sửa theo thứ tự này (điểm lấy lại được):')
        for _, d, g in k['sua'][:6]: print(f'  +{d:.1f}  {g}')


def bang(kbs, ks):
    print('\n| Mục | ' + ' | '.join(b['ten'] for b in kbs) + ' |\n|---' * 1 + '|---' * len(kbs) + '|')
    for m, ten, w in TRONG_SO: print(f'| {ten} ({w}) | ' + ' | '.join(f"{k['diem'][m]:.1f}" for k in ks) + ' |')
    print('| **Tổng /100** | ' + ' | '.join(f"**{k['tong']:.0f}**" for k in ks) + ' |')


# ------------------------------------------------------------------ khung mã, so bản dựng, giữ chân
GOI_AM = {'THU1': 'vut', 'THU2': 'vut', 'THU3': 'vut', 'DINH': 'bom', 'LAT': 'ting', 'HAU': 'go', 'MOC': 'hoang'}


def ma(kb, bpm):
    ph = 60 / bpm; n = lambda t: round(t / (ph / 2)) * (ph / 2)
    print(f"# {kb['ten']} – {kb['L']:g} giây, {bpm:g} BPM, mốc bắn vào nửa phách ({ph / 2:.3f} giây)\nPH = 60 / {bpm:g}")
    print('T = {   # giây: loại, ai, thấy gì'); dem = {}
    for d in kb['dong']:
        dem[d['loai']] = dem.get(d['loai'], 0) + 1; k = d['loai'] + (f"_{dem[d['loai']]}" if sum(e['loai'] == d['loai'] for e in kb['dong']) > 1 else ''); d['khoa'] = k
        print(f"    '{k}': {n(d['t']):.3f},".ljust(26) + f"# {d['ai']}: {d['hinh']}"[:120])
    print('}\nCHU = [   # (từ, đến, chữ, phụ đề Anh)')
    for d in kb['dong']:
        if d['chu']: print(f"    ({n(d['t']) + .03:.2f}, {n(d['den']):.2f}, {d['chu']!r}, {d['tt'].get('en', '')!r}),")
    print(']\nSU_KIEN = [   # khung gợi ý, lớp Âm thanh quyết định tiếng thật; va chạm trễ 0,067 giây')
    for d in kb['dong']:
        if d['tieng'] or d['loai'] in GOI_AM: print(f"    ({n(d['t']) + (.067 if _muc(d) else 0):.3f}, '{GOI_AM.get(d['loai'], 'pop')}', 0.8),".ljust(34) + f"# {d['tieng']}")
    print(']')


TEN_MAY = dict(can='cận', trung='trung', toan='toàn')


def bang_giay(kb):
    """In kịch bản thành bảng dễ đọc (Markdown)."""
    print('| Giây | Cỡ cảnh | Thấy gì | Chữ (phụ đề Anh nhỏ) | Tiếng |\n|---|---|---|---|---|')
    so = lambda v: (f'{v:.2f}'.rstrip('0') if round(v * 10) != v * 10 else f'{v:.1f}').replace('.', ',')
    for d in kb['dong']:
        en = d['tt'].get('en', ''); chu = f"**{d['chu']}**" + (f' ({en})' if en else '') + f", tới {so(d['den'])}" if d['chu'] else ''
        print(f"| {so(d['t'])} | {TEN_MAY.get(d['tt'].get('may', ''), '')} | {d['hinh'] or '(chỉ có chữ)'} | {chu} | {d['tieng']} |")


def so_ban_dung(kb, f):
    """Nhật ký chữ chỉ ghi khi hộp chữ đã bật xong, nên giờ đo ngắn hơn giờ khai báo khoảng 0,1–0,4 giây."""
    j = json.load(open(f, encoding='utf-8')); gom = {}
    for b in j:
        for l in str(b['chu']).split('\n'): gom.setdefault(gon(l), []).append(b['t'])
    ca = gon(''.join(sorted({str(b['chu']) for b in j}))); loi = 0
    for d in kb['dong']:
        if not d['chu']: continue
        g = gon(d['chu']); ts = sorted(t for k, v in gom.items() if k and (k in g or (g in k and len(g) >= .6 * len(k))) and len(k) >= min(4, len(g)) for t in v)
        ts = [t for t in ts if abs(t - d['t']) < 4]
        if not ts: print(f"✗ giây {d['t']:g}: không thấy chữ \"{d['chu']}\" trong bản dựng"); loi += 1; continue
        a, b = ts[0], ts[-1]; cps = len(d['chu']) / max(.2, b - a); xau = []
        if abs(a - d['t']) > .6: xau.append(f"lệch {a - d['t']:+.1f} giây")
        if tieng(d['chu']) > 2 and cps > CPS_TOI_DA: xau.append(f'hiện {b - a:.1f} giây, phải đọc {cps:.0f} ký tự/giây')
        loi += bool(xau); print(('△' if xau else '✓') + f" giây {a:.1f}–{b:.1f}: \"{d['chu']}\"" + (' – ' + ', '.join(xau) if xau else ''))
    print('Bản dựng khớp kịch bản.' if not loi else f'{loi} chỗ cần xem lại.'); return loi


def _noi(g, x):
    for (a, ya), (b, yb) in zip(g, g[1:]):
        if a <= x <= b: return ya + (yb - ya) * (x - a) / max(1e-9, b - a)
    return g[0][1] if x < g[0][0] else g[-1][1]


def giu_chan(tap, f, kb=None):
    """Tỉ lệ người ở giây 4 còn lại tới giây s. Đường của YouTube chỉ tính lượt xem tương tác nên phẳng tới khoảng giây 4,2;
    ai lướt trước đó nằm ở tỉ lệ tương tác/lượt xem."""
    if not os.path.exists(f): raise Loi('chưa có số liệu giữ chân (không để trên kho công khai). Đọc từ YouTube Analytics rồi ghi {"tap": {"8": {"L": giây, "views": .., "eng": .., "g": [[phần phim 0..1, tỉ lệ còn xem], ..]}}}, truyền bằng --du_lieu')
    D = json.load(open(f, encoding='utf-8'))['tap']
    if tap not in D: raise Loi(f"chưa có tập {tap}; có: {', '.join(D)}")
    con = lambda d, s: _noi([(x * d['L'], y) for x, y in d['g']], s) / _noi([(x * d['L'], y) for x, y in d['g']], 4.0)
    d = D[tap]; khac = [v for k, v in D.items() if k != tap]
    q = lambda v: v['eng'] / v['views']
    print(f"Tập {tap}: {d['views']} lượt, qua móc {q(d):.0%} (các tập khác {min(map(q, khac)):.0%}–{max(map(q, khac)):.0%}), {d['eng']} lượt tương tác, sai số khoảng ±{100 * (.25 / d['eng']) ** .5:.0f} điểm")
    print('giây | tập này | các tập khác (thấp–cao) | chênh so với trung bình | mốc truyện')
    M = [(e['t'], e['loai'], e['hinh']) for e in kb['dong']] if kb else []
    for s in [5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]:
        if s > d['L']: break
        o = [con(v, s) for v in khac if s <= v['L']]
        if not o: break
        m = sum(o) / len(o); tr = [x for x in M if s - (1 if s <= 10 else 2) < x[0] <= s]
        print(f"{s:4d} | {con(d, s):7.0%} | {min(o):.0%}–{max(o):.0%} | {100 * (con(d, s) - m):+5.0f} | " + '; '.join(f'{b} {h[:34]}' for _, b, h in tr[:3]))


MAU = """# Mẫu kịch bản. Xem DINH_DANG.md
tap: 14
ten: Tập 14 – …
dai: 32
muon: …
dang_le: …
nhung: …
vat_quen: …
la: …
can_tap_truoc: khong
kieu_moc: …
kieu_dinh: …
kieu_chot: …
noi_truoc: …
noi_sau: …
---
# giây | loại | ai | hình (thấy gì) | chữ | tiếng | nối | thuộc tính
0.0 | MOC | Gạo | … | … | … | | may=can; muc=3
"""


def main():
    a = argparse.ArgumentParser(description='Chấm kịch bản trước khi dựng hình'); s = a.add_subparsers(dest='lenh', required=True)
    p = s.add_parser('cham'); p.add_argument('file', nargs='+'); p.add_argument('--cu', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tap_cu')); p.add_argument('--gon', action='store_true'); p.add_argument('--json')
    p = s.add_parser('ma'); p.add_argument('file'); p.add_argument('--bpm', type=float, default=120)
    p = s.add_parser('so_ban_dung'); p.add_argument('file'); p.add_argument('chu')
    p = s.add_parser('giu_chan'); p.add_argument('tap'); p.add_argument('--kb'); p.add_argument('--du_lieu', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'du_lieu', 'giu_chan_kenh.json'))
    p = s.add_parser('bang'); p.add_argument('file'); s.add_parser('mau'); x = a.parse_args()
    if x.lenh == 'mau': print(MAU); return 0
    if x.lenh == 'giu_chan': giu_chan(x.tap, x.du_lieu, doc(x.kb) if x.kb else None); return 0
    if x.lenh == 'bang': bang_giay(doc(x.file)); return 0
    if x.lenh == 'ma': ma(doc(x.file), x.bpm); return 0
    if x.lenh == 'so_ban_dung': return 1 if so_ban_dung(doc(x.file), x.chu) else 0
    cu = [doc(f) for f in sorted(glob.glob(os.path.join(x.cu, '*.kb')))]
    kbs = [doc(f) for f in x.file]; ks = [cham(b, cu) for b in kbs]
    for b, k in zip(kbs, ks): in_cham(b, k, not x.gon)
    if len(kbs) > 1: bang(kbs, ks)
    if x.json: json.dump({b['file']: dict(ten=b['ten'], **{i: k[i] for i in ('tong', 'diem', 'co', 'moc')}) for b, k in zip(kbs, ks)}, open(x.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 1 if any(k['co'] for k in ks) else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (Loi, OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, ZeroDivisionError) as e:   # JSON hỏng hoặc sai kiểu, số giây viết sai, --bpm 0
        sys.exit(f'Lỗi: {e or type(e).__name__}')
