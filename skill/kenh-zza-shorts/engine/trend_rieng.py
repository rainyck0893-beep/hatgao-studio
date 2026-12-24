"""TREND RIÊNG CỦA HẠT GẠO (Lớp trend 24/12) – hai "dấu riêng" lặp lại qua các tập để người xem nhại theo. Tự soạn, không lấy lời, nhạc, tiếng của ai.

1. TRỪ TUI: câu "Ai cũng … TRỪ TUI!" + điệu bộ 4 phách (chỉ bên này – chỉ bên kia – kéo nón "trừ" – bật lên chỉ vào mặt "TUI!" rồi KHỰNG 1 phách) + câu nhạc cùng nhịp.
   Mỗi tập nói HAI lần: lần đầu KHOE, lần sau câu y hệt nhưng thành THIỆT THÒI (kieu='xiu'). Cú cười nằm ở chỗ câu lật nghĩa, nên thiếu lần hai thì đừng dùng.
2. BA MẶT: ba nét mặt đập đúng ba phách trên ba nền màu: GIẬN! – XỤ… – HẾT GIẬN! Dùng ngay sau cú thiệt, chuyển sang mặt cuối phải có LÝ DO thấy được (ai đó chìa đồ ăn ra).

    import trend_rieng as TR
    p = TR.tru_tui((T - t0) / PH, 'khoe')                                   # tư thế, dùng như dieu_nhay; b = 0 là phách đầu, b ≥ 3 là dáng khựng
    D.ve(c, 'gao', x, y, s, p, *TR.mat_tru_tui(b, 'khoe'), ('non',), T); TR.tay_chi(c, 'gao', x, y, s, p, b)      # bàn tay có ngón trỏ, vẽ SAU nhân vật
    TR.chu_tru_tui(c, T, t0, PH, 'NGỦ', "Everybody's asleep…", 'EXCEPT ME!')      # chữ bật theo phách, trong hàm vẽ chữ
    TR.nhac_tru_tui(m, t0, PH, 'khoe')                                      # m: nhac_nhay.Ban, 4 phách nhạc + 1 phách im có tiếng "cốc"
    TR.canh_ba_mat(T, moc, vat=…) → khung hình trọn; TR.nhac_ba_mat(m, moc)
    TR.o_trong(c, T, t0, t1)                                                # thẻ "Ai cũng ____ TRỪ TUI!" mời điền bình luận
Tiếng "TUI!": cắt từ câu "Để tui!" của anh Minh khi có file giọng NGOÀI kho, không có thì tự hát tổng hợp. Cần bật bộ hình mới trước: NC.bat_hinh_moi(huong). Mẫu: thu_nghiem/trend/mau_tru_tui.py."""
import math
import numpy as np
import cairocffi as cairo
import dieu_nhay as D
from core import rgb, rrect, ease, lerp, ghi_hop_chu, W, H
from nang_cap import INK, _el, HINH, ban_tay as _ban_tay_nc

FONT = 'Montserrat'
NHAN_VAT = ('gao', 'nep', 'caphe', 'muoi')      # có hai tay hai bên thân; trâu, vịt, gà… thì tay không đặt đúng chỗ
kep = lambda x, a=0.0, b=1.0: min(b, max(a, x))
def _bat(x, s=2.2): x = kep(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2      # bật quá đà rồi về


# ------------------------------------------------------------------ 1. TRỪ TUI: điệu bộ
def _dang(kieu):
    """Bốn dáng chính. Tay là điểm đặt quanh thân (đơn vị thân cao 100), chân trên sàn."""
    x = kieu == 'xiu'
    trai = D.P(dx=-12, rot=-.13, sq=.99, dy=2, tay=((-61, -20 + 16 * x), (43, 26)), chan=((-20, 0), (17, 0)), nrot=.05)
    phai = D.P(dx=12, rot=.13, sq=.99, dy=2, tay=((-43, 26), (61, -20 + 16 * x)), chan=((-17, 0), (20, 0)), nrot=-.05)
    tru = D.P(dy=15, sq=.80, rot=0, tay=((-46, -29), (46, -29)), chan=((-25, 0), (25, 0)), ndy=9 + 5 * x)
    tui = D.P(dy=-3, sq=1.10, rot=-.06, tay=((-57, 16), (57, 16)), chan=((-24, 0), (24, 0)), ndy=-5, nrot=.09) if not x else \
          D.P(dy=10, sq=.90, rot=.09, tay=((-56, 18), (56, 18)), chan=((-14, 0), (14, 0)), ndy=9, nrot=.15)
    return trai, phai, tru, tui


def tru_tui(b, kieu='khoe'):
    """Tư thế ở phách b (0 chỉ trái, 1 chỉ phải, 2 kéo nón, 3 chỉ mình, 3–5 khựng). b < 0: đứng nhún chờ. kieu: 'khoe' | 'xiu' (câu y hệt mà ỉu xìu)."""
    q = _dang(kieu); x = kieu == 'xiu'
    if b < 0: return D.nhun(b, .5 * (not x) + .15)
    n = min(3, int(b)); u = b - n; truoc = D.P() if n == 0 else q[n - 1]
    if n < 3: k = _bat(u / (.42 if not x else .6), 1.9 if not x else .6); p = D.tron(truoc, q[n], k)
    else:
        v = b - 3; k = _bat(v / (.30 if not x else .7), 3.0 if not x else 0); p = D.tron(truoc, q[3], k)
        if not x: p['ndy'] -= 20 * math.sin(math.pi * kep(v / .55)); p['h'] = 16 * math.sin(math.pi * kep(v / .45))          # nón bật lên rồi rơi đúng chỗ
        else: p['ndy'] += 3 * kep(v / .8); p['sq'] -= .04 * kep((v - .4) / .8)                                                # xì hơi từ từ
    p['bt'] = (('an', None), (None, 'an'), ('an', 'an'), ('an', 'an'))[n]      # bộ bàn tay có ngón: tay nào tay_chi() sẽ vẽ thì D.ve bỏ qua
    return p


def _can_hinh_moi():
    if not HINH.get('bat'): raise RuntimeError("trend_rieng dùng các nét mặt ranh, buon, lo, gian của bộ hình mới: gọi NC.bat_hinh_moi(huong) trước (SKILL.md mục 3m)")


def mat_tru_tui(b, kieu='khoe'):
    """(biểu cảm, hướng nhìn, chớp) khớp điệu bộ: nhìn theo tay chỉ, kéo nón thì nhìn xuống, "TUI!" nhìn thẳng người xem."""
    _can_hinh_moi(); x = kieu == 'xiu'; n = -1 if b < 0 else min(3, int(b))
    if x: return (('ngai', (0, 0)), ('lo', (-1, .1)), ('lo', (1, .1)), ('buon', (0, .8)), ('buon', (0, -.15)))[n + 1] + (0.0,)
    return (('vui', (0, 0)), ('ranh', (-1, 0)), ('ranh', (1, 0)), ('ranh', (0, .7)), ('cuoi' if b < 3.35 else 'tu_hao', (0, 0)))[n + 1] + (0.0,)


def ban_tay(c, x, y, r, ang, kieu='chi', mau=INK, nguoc=False):
    """Bàn tay nhỏ cùng màu tay chân: 'chi' ngón trỏ duỗi theo góc ang, ngón cái hếch lên; 'xoe' năm ngón; r: bán kính lòng bàn tay (px). nguoc: lật để ngón cái vẫn hếch lên khi chỉ sang trái."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(1, -1 if nguoc else 1); c.set_line_cap(cairo.LINE_CAP_ROUND)
    ngon = [(0.05, 2.75, .72), (-1.25, 1.55, .62)] if kieu == 'chi' else [(-1.2, 1.7, .55), (-.6, 2.05, .52), (0, 2.15, .52), (.6, 2.0, .52), (1.2, 1.7, .5)]
    for vien in (1, 0):                                   # viền kem mỏng để tay nổi trên thân nâu hay nền tối, rồi tô màu tay
        c.set_source_rgba(*((1, .97, .90, .95) if vien else mau)); them = r * .34 * vien
        for a, d, w in ngon: c.move_to(0, 0); c.line_to(r * d * math.cos(a), r * d * math.sin(a)); c.set_line_width(r * w + them); c.stroke()
        c.arc(0, 0, r + them / 2, 0, 7); c.fill()
    c.restore()


def tay_chi(c, loai, x, y, s, p, b, kieu='khoe', co=8.6):
    """Vẽ bàn tay lên hai đầu tay của tư thế p. Gọi NGAY SAU D.ve (hoặc ruong_muoi.muoi) cùng x, y, s, p."""
    if loai not in NHAN_VAT: raise ValueError(f'điệu bộ TRỪ TUI chỉ dùng cho {NHAN_VAT}, không có {loai!r}')
    if b < -.2: return
    n = min(3, int(max(0, b))); r = co * s / 100 * (.92 if kieu == 'xiu' else 1)
    for i, sd in enumerate((-1, 1)):
        hx, hy = D.diem(loai, x, y, s, p, p['tay'][i])
        if n < 2:
            if (n == 0) != (sd < 0): continue                      # tay kia chống hông
            a = math.pi + .10 if sd < 0 else -.10
            if kieu == 'xiu': a += .30 * -sd
        elif n == 2: a = -math.pi / 2 - .5 * sd                    # nắm vành nón
        else: mx, my = D.diem(loai, x, y, s, p, (0, -2)); a = math.atan2(my - hy, mx - hx)      # hai tay chỉ vào mặt
        if HINH['tay']: _ban_tay_nc(c, hx, hy, r * .60, a, 'chi' if n != 2 else 'cam', lat=math.cos(a) < 0 if n != 2 else sd < 0)      # bộ bàn tay có ngón (3p)
        else: ban_tay(c, hx, hy, r, a, 'chi' if n != 2 else 'xoe', nguoc=n != 2 and math.cos(a) < 0)


# ------------------------------------------------------------------ chữ
def _chu(c, t, x, y, co, mau='#ffffff', vien='#5a2410', day=.20, dam=True):
    c.select_font_face(FONT, 0, 1 if dam else 0); c.set_font_size(co); w = c.text_extents(t)[4]
    c.move_to(x - w / 2, y); c.text_path(t); c.set_line_join(1); c.set_source_rgba(*rgb(vien)); c.set_line_width(co * day); c.stroke_preserve(); c.set_source_rgba(*rgb(mau)); c.fill(); c.new_path(); return w


def chu_tru_tui(c, T, t0, PH, lam, en1, en2='EXCEPT ME!', kieu='khoe', giu=2.0, y=330, mau='#ffe14d', dut=False):
    """Chữ đập theo phách: "Ai cũng LAM…" (phách 0–1), "TRỪ" (2), "TUI!" (3, to nhất). giu: số phách giữ sau "TUI!". y: dòng trên cùng trên khung. dut: bị cắt ngang, chữ TUI không bao giờ hiện (người xem tự nói nốt)."""
    b = (T - t0) / PH; het = 3 + giu if not dut else 2.999
    if not -.02 <= b <= het: return
    x = 500; xi = kieu == 'xiu'; mau = '#cfe3ff' if xi else mau
    c.save(); s = .85 + .15 * _bat(b / .35); c.translate(x, y); c.scale(s, s); c.rotate(-.02)
    c.select_font_face(FONT, 0, 1); c.set_font_size(118); co = 118 * min(1, 700 / max(1, c.text_extents(lam + '…')[4]))      # chữ dài thì tự nhỏ lại cho vừa khung
    w0 = _chu(c, 'Ai cũng', 0, 0, 88); s2 = _bat((b - .5) / .35); c.restore()
    hop = [x - 300, y - 80, x + 300, y + 40]
    if b >= .5:
        c.save(); c.translate(x, y + 118); c.scale(max(.02, s2), max(.02, s2)); c.rotate(.012); w1 = _chu(c, lam + '…', 0, 0, co, mau); c.restore(); hop[0], hop[2], hop[3] = min(hop[0], x - w1 / 2 - 12), max(hop[2], x + w1 / 2 + 12), y + 150
        c.save(); c.translate(x, y + 176); _chu(c, en1, 0, 0, 36, '#ffffff', '#5a2410', .24); c.restore(); hop[3] = y + 190
    if b >= 2:
        s3 = _bat((b - 2) / .3, 2.6); c.save(); c.translate(x - 180, y + 372); c.scale(max(.02, s3), max(.02, s3)); c.rotate(-.05); _chu(c, 'TRỪ', 0, 0, 128, '#ffffff', '#a3182a'); c.restore(); hop[3] = y + 392
    if b >= 3:
        k = _bat((b - 3) / .28, 3.4 if not xi else 0); c.save(); c.translate(x + 165, y + 380); c.scale(max(.02, k), max(.02, k)); c.rotate(.07 if not xi else .16)
        _chu(c, 'TUI!' if not xi else 'TUI…', 0, 0, 178 if not xi else 140, mau, '#a3182a'); c.restore()
        c.save(); c.translate(x, y + 446); _chu(c, en2, 0, 0, 40, '#ffffff', '#5a2410', .24); c.restore(); hop = [min(hop[0], x - 330), hop[1], max(hop[2], x + 350), y + 460]
    if b > .4: ghi_hop_chu(c, *hop, f'Ai cũng {lam}… TRỪ TUI!' if b >= 3 else f'Ai cũng {lam}…', '#ffffff', '#5a2410', 'tru_tui')


def o_trong(c, T, t0, t1, y=330, moi='Điền giùm tui! (Fill the blank!)'):
    """Thẻ mời bình luận: "Ai cũng [____] TRỪ TUI!", ô trống nháy như con trỏ gõ chữ."""
    if not t0 <= T <= t1: return
    s = max(.02, _bat((T - t0) / .28)); c.save(); c.translate(505, y); c.scale(s, s); rrect(c, -385, -130, 770, 330, 40); c.set_source_rgba(1, .985, .94, .97); c.fill_preserve(); c.set_source_rgba(*rgb('#a3182a')); c.set_line_width(7); c.stroke()
    c.select_font_face(FONT, 0, 1); c.set_font_size(60); c.set_source_rgba(.27, .13, .09, 1); c.move_to(-345, -42); c.show_text('Ai cũng'); c.new_path()
    rrect(c, -75, -106, 420, 90, 18); c.set_source_rgba(1, .88, .45, 1); c.fill_preserve(); c.set_source_rgba(*rgb('#a3182a')); c.set_line_width(4); c.set_dash([16, 10]); c.stroke(); c.set_dash([])
    if (T * 2.4) % 1 < .6: c.rectangle(-52, -92, 7, 62); c.set_source_rgba(*rgb('#a3182a')); c.fill()
    _chu(c, 'TRỪ TUI!', 0, 104, 104, '#c4182c', '#ffffff', .10); c.select_font_face(FONT, 0, 1); c.set_font_size(36); w = c.text_extents(moi)[4]; c.set_source_rgba(.45, .27, .45, 1); c.move_to(-w / 2, 168); c.show_text(moi); c.new_path()
    if T - t0 > .28: ghi_hop_chu(c, -385, -130, 385, 200, f'Ai cũng ____ TRỪ TUI! {moi}', '#45211a', '#fffbf0', 'o_trong')
    c.restore()


# ------------------------------------------------------------------ 2. BA MẶT
BA_MAT = (('gian', 'GIẬN!', 'MAD!', ('#ff6a4d', '#c4182c')), ('buon', 'XỤ…', 'SAD…', ('#7fb2ff', '#3553b8')), ('thich', 'HẾT GIẬN!', 'ALL GOOD!', ('#fff08a', '#ff9f1c')))


def _tia(c, cx, cy, t, a, b, n=18, toc=.25):
    g = cairo.RadialGradient(cx, cy, 60, cx, cy, 1250); g.add_color_stop_rgba(0, *rgb(a)); g.add_color_stop_rgba(1, *rgb(b)); c.set_source(g); c.paint()
    for i in range(n):
        q = t * toc + i * 2 * math.pi / n; c.move_to(cx, cy); c.line_to(cx + 1600 * math.cos(q), cy + 1600 * math.sin(q)); c.line_to(cx + 1600 * math.cos(q + math.pi / n), cy + 1600 * math.sin(q + math.pi / n)); c.close_path(); c.set_source_rgba(1, 1, 1, .13); c.fill()


def _dau_hieu(c, n, x, y, s, t, v):
    """Ký hiệu quanh đầu: gân giận và khói tai, mây mưa, hoa nắng."""
    if n == 0:
        for sd in (-1, 1):
            for i in range(3): q = (t * 2.2 + i / 3) % 1; _el(c, x + sd * s * (.62 + .5 * q), y - s * (.55 + .35 * q), s * (.06 + .10 * q), s * (.05 + .09 * q)); c.set_source_rgba(1, 1, 1, .85 * (1 - q)); c.fill()
        c.save(); c.translate(x + .52 * s, y - 1.12 * s); c.scale(1 + .15 * math.sin(t * 30), 1 + .15 * math.sin(t * 30)); c.set_source_rgba(*rgb('#ffe14d')); c.set_line_width(s * .05); c.set_line_cap(1)
        for i in range(4): c.save(); c.rotate(i * math.pi / 2 + .4); c.arc(s * .13, s * .13, s * .09, math.pi, 1.5 * math.pi); c.stroke(); c.restore()
        c.restore()
    elif n == 1:
        yy = y - 1.27 * s + 6 * math.sin(t * 5)
        for i in range(7): q = (t * 1.7 + i * .37) % 1; xx = x + s * (-.42 + .14 * i); c.move_to(xx, yy + s * (.12 + .55 * q)); c.line_to(xx - 5, yy + s * (.22 + .55 * q)); c.set_source_rgba(.90, .96, 1, .9 * (1 - q)); c.set_line_width(7); c.set_line_cap(1); c.stroke()
        for dx, dy, r in ((-.34, .02, .15), (-.12, -.08, .21), (.14, -.05, .19), (.36, .03, .14), (0, .05, .2)): _el(c, x + dx * s, yy + dy * s, r * s, r * s * .8); c.set_source_rgba(.86, .90, .98, 1); c.fill()
    else:
        for i in range(9): a = i * 2 * math.pi / 9 + t * .9; d = s * (.95 + .10 * math.sin(t * 9 + i)); q = s * .055 * (1 + .4 * math.sin(t * 11 + 2 * i)); yy = y - .55 * s + d * math.sin(a) * 1.15; yy > 580 and _sao4(c, x + d * math.cos(a), yy, q * 2.0)      # chừa chỗ cho chữ phía trên


def _sao4(c, x, y, r):
    c.save(); c.translate(x, y); c.move_to(0, -r)
    for i in range(4): a = i * math.pi / 2; c.curve_to(.12 * r * math.sin(a), -.12 * r * math.cos(a), .12 * r * math.cos(a), .12 * r * math.sin(a), r * math.cos(a), r * math.sin(a))
    c.close_path(); c.set_source_rgba(1, 1, 1, .95); c.fill(); c.restore()


def _am(c, bao=1.32, am=(1.10, 1.02, .90)):
    """Đóng nhóm vẽ và phủ nắng ấm lên nó, để nhân vật trên nền màu cùng sắc với cảnh ngoài sân (hậu kỳ ở đó làm ấm và đậm màu)."""
    g = c.pop_group(); sf = g.get_surface(); sf.flush(); a = np.frombuffer(sf.get_data(), np.uint8).reshape(sf.get_height(), sf.get_stride() // 4, 4); f = a[..., :3].astype(np.float32); l = f @ np.float32([.114, .587, .299])
    f = (l[..., None] + bao * (f - l[..., None])) * np.float32(am[::-1]); a[..., :3] = np.clip(np.minimum(f, a[..., 3:]), 0, 255).astype(np.uint8); sf.mark_dirty(); c.set_source(g); c.paint()


def ve_ba_mat(c, T, moc, vat=None, loai='gao', pk=('non',), chu=BA_MAT, s=560, x=520, y=1640):
    """Cảnh BA MẶT trọn khung. moc = (t0, t1, t2, hết): giây đập của ba mặt. vat(c, x, y, s, u, n): hàm vẽ thứ làm hết giận, u 0..1 đưa vào khung TRƯỚC t2 0,36 giây (người xem phải thấy lý do), n = 1 lúc còn xụ, 2 lúc đã hết giận; (x, y) chân và s cỡ của nhân vật."""
    _can_hinh_moi(); n = 0 if T < moc[1] else 1 if T < moc[2] else 2; v = T - moc[n]; bc, vi, en, (a, b) = chu[n]; k = _bat(v / .2, 3.0); e = math.exp(-v * 7)
    _tia(c, x, y - s * .75, T, a, b, toc=(.9, .15, .5)[n])
    p = (D.P(sq=1.04 + .02 * math.sin(T * 40) - .12 * e, rot=.02 * math.sin(T * 47), tay=((-47, 22), (47, 22)), chan=((-20, 0), (20, 0)), ndy=-6 * abs(math.sin(T * 23))),
         D.P(sq=.92 - .10 * e, dy=8, rot=.05, tay=((-34, 32), (34, 32)), chan=((-12, 0), (12, 0)), ndy=9, nrot=.05),
         D.P(sq=1.08 + .05 * math.sin(T * 12.6) - .2 * e, h=10 * abs(math.sin(T * 6.3)), tay=((-54, -26), (54, -26)), chan=((-24, 0), (24, 0)), ndy=-5))[n]
    look = ((0, .05), (-.15, .5), (0, -.1))[n]; de = 1.0
    if n == 1 and vat and T > moc[2] - .30: look = (.9, .35)          # liếc thấy đồ ăn trước khi đổi mặt
    c.save(); c.translate(x, y); c.scale(.92 + .08 * k, .92 + .08 * k); c.translate(-x, -y)
    _el(c, x, y + 4, s * .42, s * .06); c.set_source_rgba(.25, .08, .2, .28); c.fill()
    c.push_group(); D.ve(c, loai, x, y, s, p, bc, look, 0.0, pk, T); _am(c); _dau_hieu(c, n, x, y - s * .62, s * .9, T, v); c.restore()
    if vat:
        u = kep((T - (moc[2] - .36)) / .22)
        if u > 0: c.push_group(); vat(c, x, y, s, _bat(u, 1.2), n); _am(c)
    q = _bat(v / .24, 3.0); c.save(); c.translate(500, 380); c.scale(max(.02, q), max(.02, q)); c.rotate((-.06, .05, -.03)[n]); w = _chu(c, vi, 0, 0, (190, 190, 138)[n], '#ffffff', ('#7a0d1c', '#1f2f78', '#a3480a')[n], .17); c.restore()
    _chu(c, en, 500, 492, 46, '#ffffff', ('#7a0d1c', '#1f2f78', '#a3480a')[n], .22)
    if v > .2: ghi_hop_chu(c, 500 - w / 2 - 14, 220, 500 + w / 2 + 14, 510, vi, '#ffffff', ('#7a0d1c', '#1f2f78', '#a3480a')[n], 'ba_mat')


def canh_ba_mat(T, moc, **k):
    """Khung hình (H, W, 3) BGR của cảnh BA MẶT."""
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf); ve_ba_mat(c, T, moc, **k); sf.flush()
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(H, sf.get_stride() // 4, 4)[:, :W, :3]; return a.copy()


# ------------------------------------------------------------------ nhạc
GAM = 0      # dời cả câu nhạc lên xuống bao nhiêu nửa cung (0 = Đô trưởng)
def tieng_tui(midi=79, d=.34, N=None):
    """Chữ "TUI!" của Hạt Gạo hát đúng nốt."""
    import nhac_nhay as NN
    return NN.hat_cau('04_de_tui', [(.885, 1.12, midi, d)], vuot=3.0)


def nhac_tru_tui(m, t0, PH, kieu='khoe', giong=True, a=1.0, dut=False):
    """Câu nhạc 4 phách theo dấu giọng của câu nói: "ai cũng" (đi lên) – "ngủ" (rơi) – "trừ" (trượt xuống) – "TUI!" (vọt lên), rồi MỘT PHÁCH IM chỉ có tiếng "cốc". Lỗ im đó là chỗ người xem đọc theo.
    Người gọi tự ngắt nhạc nền trong 5 phách đó (xem lo_im). dut: dừng ngay trước chữ TUI, chỗ đó để tiếng chen ngang."""
    import nhac_nhay as N
    x = kieu == 'xiu'; g = lambda b: t0 + b * PH; G = GAM + (0 if not x else 0)
    not_ = ((0, 76, .45), (.5, 79, .45), (1, 69, .8)) if not x else ((0, 75, .5), (.5, 77, .5), (1, 68, .9))
    for b, n, d in not_:
        m.them('nhac', N.moc2(n + G, .6, .95, .7), g(b), .52 * a, -.1, .2); m.them('nhac', N.dan_do(n + 12 + G, .7, .8), g(b), .24 * a, .2, .25); m.them('nhac', N.day2(n - 12 + G, d * PH, .8, .14, 'kim', 3), g(b), .28 * a, -.3, .15)
    for b in (0, 1): m.them('trong', N.vo2(6, .8), g(b), .42 * a, 0, .2); m.them('trong', N.kick2(.9), g(b), .5 * a)
    m.them('nhac', N.dong([(74 + G, .45 * PH), (71 + G - x, .5 * PH)], 'ken', .85, .9), g(2), .46 * a, .15, .25); m.them('bass', N.tram2(43 + G, .5, .9), g(2), .5 * a)
    if dut: return
    if not x:
        for n in (72, 76, 79, 84): m.them('nhac', N.moc2(n + G, .8, 1, .8), g(3), .34 * a, (n - 78) * .03, .3)
        m.them('nhac', N.dong([(84 + G, .55 * PH)], 'ken', .95, .2), g(3), .40 * a, 0, .3); m.them('bass', N.tram2(36 + G, .5, 1), g(3), .6 * a); m.them('trong', N.kick2(1), g(3), .7 * a); m.them('trong', N.chat2(True, 1), g(3), .35 * a, .2, .3); m.them('trong', N.vo2(8, 1), g(3), .5 * a, 0, .25)
        m.them('trong', N.chuong_trau(1.25), g(4), .55 * a, .1, .3); m.them('trong', N.chuong_trau(1.6), g(4.5), .40 * a, -.1, .3)
    else:
        m.them('nhac', N.bau_buon(((79 + G, .10), (75 + G, .16), (72 + G, .55))), g(3), .62 * a, 0, .35); m.them('trong', N.chuong_trau(.8), g(4.25), .5 * a, 0, .35)
    if giong: m.them('giong', tieng_tui(79 + G if not x else 72 + G, .34 if not x else .55), g(3) - .02, .95 * a, 0, .18)


def lo_im(m, t0, PH, tu=3.35, den=5.0, con=0.0, kenh=('trong', 'bass', 'nhac', 'giai')):
    """Khoét lỗ im trong nhạc nền đã phối (gọi TRƯỚC khi thêm nhac_tru_tui): cả nhạc nền nhường hẳn 4 phách của câu và phách im."""
    import nhac_nhay as N
    t = np.arange(m.n) / N.SR; g = np.interp(t, [t0 - .02, t0, t0 + den * PH - .01, t0 + den * PH], [1, con, con, 1])
    for q in kenh:
        if q in m.k: m.k[q] *= g
    m.gui *= g


def nhac_ba_mat(m, moc, a=1.0):
    """GIẬN: kèn gằn và trống; XỤ: đàn bầu sụt hơi; HẾT GIẬN: đàn đồ chơi chạy lên thành chữ ký Sol–Đô–Rê–Sol."""
    import nhac_nhay as N
    t0, t1, t2 = moc[:3]; G = GAM; m.them('bass', N.tram2(31 + G, .4, 1), t0, .8 * a); m.them('trong', N.cajon('tum', 1), t0, .7 * a)
    m.them('nhac', N.dong([(56 + G, .16), (55 + G, .28)], 'ken', 1, .7), t0, .85 * a, -.1, .2); m.them('nhac', N.dong([(62 + G, .16), (61 + G, .28)], 'ken', 1, .7), t0, .45 * a, .1, .2); m.them('trong', N.kick2(1), t0, .8 * a); m.them('trong', N.cajon('chat', 1), t0 + .16, .6 * a); m.them('trong', N.chat2(True, 1), t0, .3 * a)
    m.them('nhac', N.bau_buon(((75 + G, .12), (72 + G, .14), (67 + G, .45))), t1, .62 * a, 0, .35)
    for i, n in enumerate((67, 72, 74, 79)): m.them('nhac', N.dan_do(n + 12 + G, .8, .9), t2 + .075 * i, .42 * a, -.2 + .13 * i, .3); m.them('nhac', N.moc2(n + G, .6, .9, .7), t2 + .075 * i, .42 * a, .1, .2)
    m.them('trong', N.vo2(8, .9), t2, .5 * a, 0, .3); m.them('trong', N.kick2(1), t2, .6 * a); m.them('trong', N.chat2(True, 1), t2, .3 * a, .2, .3)
