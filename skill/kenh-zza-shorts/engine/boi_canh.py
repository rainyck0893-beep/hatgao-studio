"""ĐX07 – Bối cảnh dựng sẵn + máy quay theo mốc + diễn xuất mẫu. Mục tiêu: mỗi tập chỉ còn kịch bản ngắn.

    import boi_canh as BC
    canh = BC.lay('cho_noi')                     # 'cho_noi' | 'ruong_lua' | 'song' | 'bien' | 'bau_troi' (dựng 1 lần, tự nhớ)
    cam = BC.may(t, [(0, (300, 1430), (470, 1250), 1.5), (1.4, (620, 1250), (540, 1180), 1.0)])   # mốc: (giây, điểm, vị trí khung, zoom)
    j = BC.nhay(t, 2.2)                          # lấy đà → bật → giữ đỉnh → tiếp đất: j['dy'], j['squash'], j['non_dy'], j['bay']
    return canh.ve(t, ve_truoc=..., ve_chu=..., **cam)

BC.THONG_TIN[ten] ghi các mốc toạ độ hữu ích của từng bối cảnh (mặt nước, chỗ đứng, chỗ ghe…).
Bối cảnh mới: viết hàm dựng như dưới đây rồi thêm vào _DUNG; mọi tập sau dùng lại được."""
import math, random
from core import ease, lerp
import anh_sang as AS
import nen_chi_tiet as N
from dao_cu import cum_may, bui_lua, song

_CACHE = {}
THONG_TIN = {
    'cho_noi_vang': dict(chan_troi=860, mat_troi=(790, 640), ghe_lon_y=1200, cay_beo=(620, 1210, 700), xuong=(270, 1500, 1585),
                         huong_nang=(0.4, -0.9),
                         ghi_chu='chợ nổi HOÀNG HÔN vẽ kiểu MÀU NƯỚC (máy vẽ nền 19/12): giống cho_noi nhưng không lục bình gần (chừa chỗ cận cảnh), '
                                 'cây bẹo cao 700 treo 6 trái, nắng ngược viền sáng, bóng nước gãy, vân giấy; dùng với nang_cap.hau_ky'),
    'cho_noi': dict(chan_troi=860, mat_troi=(790, 640), ghe_lon_y=1200, nep_tren_ghe=(900, 1055), xuong=(270, 1500, 1585),
                    khach_xa_z=1.8, khach_xa=[(150, 1035), (218, 1048), (285, 1030)], khach_gan=[(700, 1150), (1040, 1160)],
                    bong_ghe_lon=(860, 1372, 420, 16), huong_nang=(0.45, -0.9),
                    ghi_chu='xuồng: nhân vật ở (x, 1500), vẽ N.xuong_nho(c, x-10, 1585, 480, 92, rng) SAU nhân vật; ghe lớn che chân người đứng trên ghe'),
    'ruong_lua': dict(chan_troi=880, mat_troi=(820, 470), bo_ruong_y=1478, mat_nuoc_ruong=1548, huong_nang=(0.45, -0.9),
                      ghi_chu='đứng trên bờ ruộng bên trái (x < 560, chân y≈1520); nước ruộng bên phải (x > 600, y≈1548)'),
    'song': dict(chan_troi=860, mat_troi=(300, 560), mat_nuoc=1480, huong_nang=(-0.5, -0.85),
                 ghi_chu='trôi trên mặt sông y≈1480; lục bình lớn gần máy quay ở 2 góc dưới'),
    'bien': dict(chan_troi=1000, mat_troi=(780, 650), mat_song=1370, huong_nang=(0.5, -0.85),
                 ghi_chu='sóng động: vẽ BC.song_sau(c, t) trong ve_nhan_vat (trả về yy(x) – độ cao sóng) và BC.song_truoc(c, t) cuối ve_truoc'),
    'bau_troi': dict(may_nha=(540, 400), huong_nang=(0.5, -0.85),
                     ghi_chu='trời trưa đầy mây; đám mây lớn ở (540, 400) – chỗ ngồi y≈215; rơi xuống: máy quay theo nhân vật'),
}


# ------------------------------------------------------------------ chợ nổi (cảnh mẫu ĐX08)
def _cho_noi(bang_mau='binh_minh', mau_nuoc=0.0, giay=0.0, co_luc_binh=True, beo_cao=660, treo=None, hao_quang=0.4, bao_hoa=1.22):
    """Chợ nổi. Mặc định = bản ĐX08 cũ; mau_nuoc/giay > 0 bật máy vẽ nền màu nước (xem 'cho_noi_vang')."""
    CT, GY = 860, 1200
    MN = dict(mau_nuoc=mau_nuoc, phan_chieu_nhieu=mau_nuoc > 0)
    NG = dict(nguoc=(0.25, -0.97, 0.55 * mau_nuoc)) if mau_nuoc > 0 else {}

    def bo_xa(c):
        rng = random.Random(11); c.save(); c.scale(0.5, 0.5)
        N.hang_cay(c, -380, 2500, CT * 2 - 40, rng, cao=(200, 320)); N.hang_nha(c, -360, 2480, CT * 2, rng, cao=(120, 200)); c.restore()

    def bo_trung(c):
        rng = random.Random(14); c.save(); c.scale(0.8, 0.8)
        N.hang_cay(c, -260, 330, 1215, rng, cao=(220, 320)); N.hang_nha(c, -250, 300, 1240, rng, cao=(170, 240)); c.restore()

    def ghe_xa(c):
        rng = random.Random(5)
        for x, s in ((40, 0.42), (520, 0.38), (1020, 0.44)):
            c.save(); c.translate(x, 975); c.scale(s, s); N.ghe_go(c, 0, 0, 760, 140, rng, mau='#6e4428'); c.restore()

    def ghe_giua(c):
        rng = random.Random(9); c.save(); c.translate(-40, 1085); c.scale(0.62, 0.62); N.ghe_go(c, 0, 0, 760, 150, rng, mau='#7d4b2b'); c.restore()

    def lb_xa(c):
        rng = random.Random(32)
        for x, y, sz in ((160, 1240, 60), (520, 1330, 70), (1000, 1420, 60)):
            N.luc_binh(c, x, y, sz, rng, hoa=False)

    def ghe_lon_sau(c):
        rng = random.Random(21); N.cay_beo(c, 620, GY + 10, beo_cao, rng, **({'treo': treo} if treo else {})); N.ghe_go(c, 860, GY, 820, 170, rng, mau='#7a4a2a')

    def ghe_lon_truoc(c):
        N.ghe_go(c, 860, GY, 820, 170, random.Random(21), mau='#7a4a2a', mui=False, hang=False)

    def lb_giua(c):
        rng = random.Random(33)
        for x, y, sz in ((560, 1720, 120), (1010, 1650, 90)):
            N.luc_binh(c, x, y, sz, rng)

    def lb_gan(c):
        rng = random.Random(31)
        for x, y, sz in ((900, 1830, 170), (80, 1880, 130), (620, 1905, 110)):
            N.luc_binh(c, x, y, sz, rng)

    return AS.Canh(AS.troi(mat_troi=(790, 640), chan_troi=CT, seed=4, bang_mau=bang_mau, mau_nuoc=mau_nuoc),
                   lop=[AS.Lop(bo_xa, z=6, mat_nuoc=CT, phan_chieu=0.55, chat_lieu=0.6, **MN, **NG),
                        AS.Lop(ghe_xa, z=3.2, mat_nuoc=1000, chat_lieu=0.8, **MN, **NG), AS.Lop(bo_trung, z=2.4, mat_nuoc=992, chat_lieu=1.0, **MN, **NG),
                        AS.Lop(ghe_giua, z=1.8, mat_nuoc=1150, chat_lieu=1.0, **MN, **NG)]
                       + ([AS.Lop(lb_xa, z=1.4, mau_nuoc=mau_nuoc)] if co_luc_binh else [])
                       + [AS.Lop(ghe_lon_sau, z=1.05, mat_nuoc=GY + 165, mo=0, chat_lieu=1.0, **MN, **NG)],
                   truoc=[AS.Lop(ghe_lon_truoc, z=1.0, mo=0, chat_lieu=1.0, mau_nuoc=mau_nuoc)]
                         + ([AS.Lop(lb_giua, z=0.8), AS.Lop(lb_gan, z=0.55)] if co_luc_binh else []),
                   chan_troi=CT, mat_troi=(790, 640), hao_quang=hao_quang, bao_hoa=bao_hoa, giay=giay)


# ------------------------------------------------------------------ bầu trời (Tập 4)
def _bau_troi():
    def may_xa(c):
        rng = random.Random(41); c.save(); c.scale(0.5, 0.5)
        for i in range(16):
            cum_may(c, rng.uniform(-300, 2500), rng.uniform(300, 3600), rng.uniform(260, 420), rng, bong='#d6e2f0')
        c.restore()

    def may_giua(c):
        rng = random.Random(42)
        for (x, y, w) in ((80, 760, 360), (930, 1150, 330), (120, 1600, 300), (880, 1900, 380)):
            cum_may(c, x, y, w, rng)

    def may_lon(c):
        rng = random.Random(43)
        cum_may(c, 540, 400, 1150, rng, so=13); cum_may(c, 980, 1350, 420, rng); cum_may(c, 60, 1850, 460, rng)

    def may_gan(c):
        rng = random.Random(44); cum_may(c, -60, 1150, 520, rng); cum_may(c, 1120, 1720, 560, rng)

    return AS.Canh(AS.troi(mat_troi=(860, 260), chan_troi=1900, bang_mau='trua', seed=6),
                   lop=[AS.Lop(may_xa, z=4.5), AS.Lop(may_giua, z=1.8), AS.Lop(may_lon, z=1.0, mo=0)],
                   truoc=[AS.Lop(may_gan, z=0.6)], chan_troi=1900, mat_troi=(860, 260), nuoc=False, hao_quang=0.25)


# ------------------------------------------------------------------ ruộng lúa (Tập 4)
def _ruong_lua():
    import cairocffi as cairo
    from core import rgb
    CT = 880

    def cay_xa(c):
        rng = random.Random(51); c.save(); c.scale(0.5, 0.5); N.hang_cay(c, -380, 2500, CT * 2, rng, cao=(200, 340)); c.restore()

    def lua_xa(c):
        rng = random.Random(52)
        for row in range(7):
            y = 925 + row * row * 6 + row * 18
            for x in range(-160 + (row % 2) * 30, 1250, 58 - row * 3):
                bui_lua(c, x + rng.uniform(-6, 6), y, 22 + row * 6, rng)

    def lua_giua(c):
        rng = random.Random(53)
        for row in range(4):
            y = 1210 + row * 70
            for x in range(-150 + (row % 2) * 50, 1250, 110):
                if x > 600 or y < 1300:
                    bui_lua(c, x + rng.uniform(-10, 10), y, 70 + row * 18, rng)

    def bo_ruong(c):
        rng = random.Random(54)
        c.move_to(-170, 1480); c.line_to(560, 1470); c.curve_to(600, 1500, 610, 1560, 590, 1620); c.line_to(-170, 1640); c.close_path()
        g = cairo.LinearGradient(0, 1460, 0, 1640)
        g.add_color_stop_rgba(0, *rgb('#a98256')); g.add_color_stop_rgba(1, *rgb('#7e5b37'))
        c.set_source(g); c.fill()
        for i in range(40):
            x = rng.uniform(-160, 560); y = 1478 + rng.uniform(-4, 6)
            c.move_to(x, y); c.line_to(x + rng.uniform(-8, 8), y - rng.uniform(12, 30))
            c.set_source_rgba(*rgb('#6f9a3a')); c.set_line_width(4); c.stroke()

    def lua_gan(c):
        rng = random.Random(55)
        for x in (-60, 40, 980, 1090, 1180):
            bui_lua(c, x, 1930, 260, rng)

    return AS.Canh(AS.troi(mat_troi=(820, 470), chan_troi=CT, bang_mau='trua', seed=8),
                   lop=[AS.Lop(cay_xa, z=6, mat_nuoc=CT, phan_chieu=0.5, chat_lieu=0.5),
                        AS.Lop(lua_xa, z=2.6), AS.Lop(lua_giua, z=1.5), AS.Lop(bo_ruong, z=1.0, mo=0, chat_lieu=0.8)],
                   truoc=[AS.Lop(lua_gan, z=0.6)], chan_troi=CT, mat_troi=(820, 470),
                   mau_nuoc_xa='#d5e6cf', mau_nuoc_gan='#8db58a')


# ------------------------------------------------------------------ sông (Tập 4)
def _song():
    CT = 860

    def bo_xa(c):
        rng = random.Random(11); c.save(); c.scale(0.5, 0.5)
        N.hang_cay(c, -380, 2500, CT * 2 - 40, rng, cao=(200, 320)); N.hang_nha(c, -360, 2480, CT * 2, rng, cao=(120, 200)); c.restore()

    def bo_trung(c):
        rng = random.Random(14); c.save(); c.scale(0.8, 0.8)
        N.hang_cay(c, 900, 1500, 1215, rng, cao=(220, 320)); N.hang_nha(c, 950, 1500, 1240, rng, cao=(170, 240)); c.restore()

    def xuong_xa(c):
        rng = random.Random(5); c.save(); c.translate(120, 990); c.scale(0.4, 0.4); N.ghe_go(c, 0, 0, 760, 140, rng, mau='#6e4428'); c.restore()

    def lb_xa(c):
        rng = random.Random(32)
        for x, y, sz in ((160, 1180, 60), (560, 1260, 70), (980, 1330, 60)):
            N.luc_binh(c, x, y, sz, rng, hoa=False)

    def lb_gan(c):
        rng = random.Random(31)
        for x, y, sz in ((1000, 1860, 170), (60, 1900, 140)):
            N.luc_binh(c, x, y, sz, rng)

    return AS.Canh(AS.troi(mat_troi=(300, 560), chan_troi=CT, bang_mau='trua', seed=4),
                   lop=[AS.Lop(bo_xa, z=6, mat_nuoc=CT, phan_chieu=0.55, chat_lieu=0.6),
                        AS.Lop(xuong_xa, z=3.2, mat_nuoc=1000, chat_lieu=0.8),
                        AS.Lop(bo_trung, z=2.4, mat_nuoc=992, chat_lieu=1.0), AS.Lop(lb_xa, z=1.4)],
                   truoc=[AS.Lop(lb_gan, z=0.55)], chan_troi=CT, mat_troi=(300, 560))


# ------------------------------------------------------------------ biển (Tập 4)
def _bien():
    CT, SUN = 1000, (780, 650)

    def dao_xa(c):
        rng = random.Random(61); c.save(); c.scale(0.5, 0.5)
        for (x, w, h) in ((150, 700, 210), (650, 520, 150), (2050, 600, 190)):
            for k in range(7):
                N.khoi_tron(c, x + (k - 3) * w / 9, CT * 2 - h * (1 - abs(k - 3) / 4.5) * 0.6, w / 6, h * (1 - abs(k - 3) / 5),
                            rng.choice(['#6f9a7a', '#7aa384', '#628c70']), vien=False, sang=0.4, toi=0.3)
        c.restore()

    def thuyen_xa(c):
        rng = random.Random(62); c.save(); c.translate(980, 1062); c.scale(0.33, 0.33); N.ghe_go(c, 0, 0, 760, 140, rng, mau='#8a4a2a'); c.restore()

    return AS.Canh(AS.troi(mat_troi=SUN, chan_troi=CT, bang_mau='trua', seed=12),
                   lop=[AS.Lop(dao_xa, z=6, mat_nuoc=CT, phan_chieu=0.5, chat_lieu=0.4),
                        AS.Lop(thuyen_xa, z=3.0, mat_nuoc=1075, chat_lieu=0.8)],
                   chan_troi=CT, mat_troi=SUN, mau_nuoc_xa='#a9d6e6', mau_nuoc_gan='#3f8db3')


def song_sau(c, t):
    """Hai dải sóng phía sau nhân vật (bối cảnh 'bien'). Trả về yy(x): độ cao mặt sóng chính."""
    song(c, t, 1210, 16, 380, 2.2, '#5fa8c8', '#3d86ad', pha=1.0)
    return song(c, t, 1370, 26, 520, 2.6, '#4c9cc4', '#2f7aa6', pha=0.3)


def song_truoc(c, t):
    """Dải sóng trước nhân vật (che chân) – gọi cuối ve_truoc."""
    song(c, t, 1560, 30, 600, 3.0, '#3f8fba', '#2a6f99', pha=2.1)


_DUNG = {'cho_noi': _cho_noi,
         'cho_noi_vang': lambda: _cho_noi('hoang_hon', mau_nuoc=1.0, giay=1.0, co_luc_binh=False, beo_cao=700,
                                          treo=('khom', 'bi', 'dua', 'khom', 'dua', 'bi'), hao_quang=0.22, bao_hoa=1.1), 'bau_troi': _bau_troi, 'ruong_lua': _ruong_lua, 'song': _song, 'bien': _bien}


# hình mới (23/12): mặt đất hứng bóng (san), nắng lọt lá… của từng bối cảnh; thiếu tên thì dùng mặc định AS.HM_GOC
HINH_MOI = {'san_vuon': dict(san=1240, bong_la=.54, co_la=1.25), 'san_vuon_chieu': dict(san=1240, bong_la=.45, do=(1.5, .36), tia=.38), 'vuon_xoai': dict(san=1240, bong_la=.56, co_la=1.25, tia=.30),
            'bep': dict(san=1355, bong_la=0, net_co=.4, tia=.36, do=(1.1, .26)), 'ruong_lua': dict(san=1470, bong_la=0, bong_do=.24, net_co=.7), 'cho_noi': dict(bong_do=0, net_co=.6, tuoi=1.7), 'cho_noi_vang': dict(bong_do=0, net_co=.6),
            'song': dict(bong_do=0), 'bien': dict(bong_do=0), 'bau_troi': dict(bong_do=0, net_co=.7, tia=.22)}


def _them_vuon(k):
    """Sân vườn hình mới: bụi cỏ che đường ranh đất – hàng rào, cỏ ven sân, cành lá tiền cảnh nhoè làm khung."""
    from dao_cu import bui_co, tan_la
    hg = k.hm['huong']

    def co_ranh(c):
        r = random.Random(81); x = -180
        while x < 1260:
            bui_co(c, x, 1250 + r.uniform(-6, 20), r.uniform(24, 70), r.randint(0, 999), 12); x += r.uniform(24, 74)

    def dat_chi_tiet(c):
        r = random.Random(85); x = -180
        while x < 1260:                                              # cỏ thấp dày dọc chân trời: đường ranh đất không còn là một nét cắt thẳng
            bui_co(c, x, 1246 + r.uniform(-4, 8), r.uniform(16, 34), r.randint(0, 999), 7); x += r.uniform(9, 20)
        for _ in range(150):                                         # sỏi và cục đất nét rõ, càng gần càng to
            y = 1290 + 700 * r.random() ** 1.3; q = .5 + (y - 1290) / 520; x = r.uniform(-60, 1140); w, hh = r.uniform(3, 9) * q, r.uniform(2, 4.6) * q; s_ = r.uniform(.72, 1.05)
            for dx, dy, m in ((-.55 * w * hg[0] * 2, .5 * hh, (.27, .17, .12, .42)), (0, 0, (.66 * s_, .47 * s_, .29 * s_, 1)), (.25 * w * hg[0] * 2, -.28 * hh, (.93 * s_, .76 * s_, .50 * s_, .85))):
                c.save(); c.translate(x + dx, y + dy); c.scale(w * (.55 if m[3] == .85 else 1), hh * (.5 if m[3] == .85 else 1)); c.arc(0, 0, 1, 0, 6.29); c.restore(); c.set_source_rgba(*m); c.fill()

    def co_san(c):
        r = random.Random(83)
        for x, y, h in ((-60, 1420, 120), (60, 1330, 80), (1010, 1390, 90), (1130, 1500, 140), (930, 1330, 70), (330, 1318, 56), (-20, 1640, 130), (1080, 1690, 130)):
            bui_co(c, x, y, h, r.randint(0, 999), 18)

    def la_gan(c):
        if not k.hm.get('nen_ro'): bui_co(c, -40, 1960, 420, 5, 16, ('#143a1e', '#1f5528', '#357a34')); bui_co(c, 1130, 1970, 380, 9, 16, ('#143a1e', '#1f5528', '#357a34'))
        tan_la(c, [(-120, 40, 230), (30, -60, 170), (1190, 10, 210)], hg, 12, .5, 78, ('#0f2f19', '#17482a', '#25682f', '#3f8f3a', '#7cbc4c'))
    k.lop += [AS.Lop(dat_chi_tiet, z=1.0, mo=0), AS.Lop(co_ranh, z=1.0, mo=0), AS.Lop(co_san, z=1.0, mo=0)]; k.lop.sort(key=lambda l: -l.z); k.truoc = [AS.Lop(la_gan, z=0.55, mo=9.0)]


_THEM = {'san_vuon': _them_vuon, 'san_vuon_chieu': _them_vuon, 'vuon_xoai': _them_vuon}


def lay(ten, hinh_moi=False, **k):
    """Bối cảnh dựng sẵn (dựng lần đầu khoảng 3–5 giây, ~420 MB; các cảnh cùng bối cảnh dùng chung).
    hinh_moi=True: nền nét cọ + bóng đổ, nắng lọt lá, tia nắng, bụi nắng (dựng lần đầu khoảng 15–25 giây rồi nhớ trên đĩa, các lần sau khoảng 1 giây); k: chỉnh thêm theo AS.HM_GOC."""
    khoa = (ten, tuple(sorted(k.items()))) if hinh_moi else ten
    if khoa not in _CACHE:
        if hinh_moi:
            def dung():
                with AS.hinh_moi(**{'huong': THONG_TIN[ten]['huong_nang'], **HINH_MOI.get(ten, {}), **k}):
                    k_ = _DUNG[ten]()
                    if ten in _THEM:
                        _THEM[ten](k_)
                return k_
            _CACHE[khoa] = AS.nho_dia(f'canh_{ten}', repr(khoa), dung)
        else:
            _CACHE[khoa] = _DUNG[ten]()
    return _CACHE[khoa]


# ------------------------------------------------------------------ máy quay theo mốc
def may(t, moc, rung=(0.0, 0.0), troi=0.0):
    """moc: [(giây, (fx, fy) điểm cảnh, (sx, sy) vị trí trên khung, zoom ≥ 1), ...] theo thứ tự thời gian.
    Giữa 2 mốc nội suy mượt (ease). Trả về dict truyền vào canh.ve(**...).
    troi (23/12, mặc định 0): máy trôi chậm liên tục, 0.012 = phóng thêm khoảng 1,2 % mỗi giây trong từng đoạn đứng giữa hai mốc, kèm lắc tay rất nhẹ."""
    if t <= moc[0][0]:
        _, F, S, Z = moc[0]
    elif t >= moc[-1][0]:
        _, F, S, Z = moc[-1]
    else:
        for (t0, F0, S0, Z0), (t1, F1, S1, Z1) in zip(moc, moc[1:]):
            if t0 <= t <= t1:
                k = ease((t - t0) / max(1e-6, t1 - t0))
                F = (lerp(F0[0], F1[0], k), lerp(F0[1], F1[1], k)); S = (lerp(S0[0], S1[0], k), lerp(S0[1], S1[1], k)); Z = lerp(Z0, Z1, k)
                break
    if troi:
        truoc = [m[0] for m in moc if m[0] <= t] or [moc[0][0]]; Z *= 1 + troi * min(4.0, t - truoc[-1]) * (0 if t <= moc[0][0] else 1)
        S = (S[0] + 420 * troi * math.sin(t * .83), S[1] + 300 * troi * math.sin(t * .61 + 1))
    return AS.khung_may(F, S, max(1.0, Z), rung)


def proj(cam, x, y):
    """Toạ độ CẢNH → toạ độ KHUNG theo máy quay cam (để đặt chữ, đuôi bong bóng, mặt trời cho hau_ky)."""
    Z, (cx, cy) = cam['zoom'], cam['tam_zoom']
    return (x - cam['may_x'] - cx) * Z + cx + cam['rung'][0], (y - cy) * Z + cy + cam['rung'][1]


def kep_may(cam, trai=-156, phai=1236):
    """Kẹp máy quay để khung không lộ mép dưới và hai bên lớp cảnh (vẽ từ x = trai đến phai). Gọi cuối hàm máy quay, sau khi cộng rung."""
    from core import W, H
    c = dict(cam); Z, (cx, cy) = c['zoom'], c['tam_zoom']
    hut = H - ((H - cy) * Z + cy + c['rung'][1]); c['rung'] = (c['rung'][0], c['rung'][1] + max(0, hut) + 1)
    tr = trai - ((-cx - c['rung'][0]) / Z + c['may_x'] + cx); ph = (W - cx - c['rung'][0]) / Z + c['may_x'] + cx - phai
    c['may_x'] += max(0, tr) - max(0, ph)
    return c


def chuan_moi():
    """Gọi MỘT LẦN ở đầu file tập mới (từ Tập 12): bật các bản sửa lỗi hình mà tập cũ không dùng, để tập cũ vẽ ra không đổi.
    Gồm: hết vệt viền nắng thẳng khi nhân vật bị mép khung cắt (anh_sang.MEP_LIEN); miệng nhe răng có viền (nang_cap.VIEN_MIENG)."""
    import nang_cap
    AS.MEP_LIEN = True; nang_cap.VIEN_MIENG = True


# ------------------------------------------------------------------ tiền cảnh lấp dải trống đáy khung (Xưởng 24/12)
_TC = {}
MAU_TC = {'co_hoa': ('#17392a', '#275c37', '#4a8143', '#86ad58'), 'co_chieu': ('#231f33', '#4a4a2e', '#8f7a30', '#e0a84a'), 'lua': ('#5b4a16', '#9a7a22', '#d8b23c', '#f7dd77')}


def _tam_co(kieu, seed):
    """Một dải cỏ hoa 1500×460 (BGRA nhân sẵn alpha), gốc ở đáy. seed khác nhau cho lớp sau và lớp trước."""
    from core import rgb
    M = MAU_TC[kieu]; r = random.Random(400 + seed)
    def ve(c):
        for lop in range(3):                                     # tối trước, sáng sau
            for _ in range(150):
                x = r.uniform(-40, 1540); L = r.uniform(120, 250 + 60 * lop) * (1 + .35 * abs(x - 750) / 750); a = r.gauss(0, .30); w = r.uniform(7, 15); bx, by = x, 470; ex, ey = x + L * math.sin(a) * 1.2, by - L * math.cos(a); mx, my = x + L * .2 * math.sin(a), by - L * .6
                c.move_to(bx - w / 2, by); c.curve_to(mx - w * .6, my, mx - w * .5, my, ex, ey); c.curve_to(mx + w * .7, my, mx + w * .6, my, bx + w / 2, by); c.close_path(); c.set_source_rgba(*rgb(M[min(3, lop + (r.random() < .25))])); c.fill()
        if kieu == 'lua':
            for _ in range(34):
                x, h = r.uniform(0, 1500), r.uniform(190, 330); a = r.uniform(-.5, .5); c.move_to(x, 470); c.curve_to(x, 470 - h * .7, x + a * 30, 470 - h, x + a * 110, 470 - h * .82); c.set_source_rgba(*rgb(M[2])); c.set_line_width(5); c.stroke()
                for k in range(9): q = k / 9; c.save(); c.translate(x + a * (25 + 85 * q), 470 - h * (.97 - .15 * q * q) + 9 * (k % 2)); c.rotate(.9 * a); c.scale(8, 14); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(*rgb(M[3])); c.fill()
        else:
            hoa = ('#ffffff', '#ffd23f', '#ff7aa8', '#ffffff', '#ff9d3c') if kieu == 'co_hoa' else ('#ffd9a0', '#ff9a5c', '#ffcf6b')
            for _ in range(11):
                x = r.uniform(20, 1480); h = r.uniform(130, 255) * (1 + .3 * abs(x - 750) / 750); m = r.choice(hoa); R = r.uniform(17, 29); a = r.uniform(-30, 30); c.move_to(x, 470); c.curve_to(x, 470 - h * .5, x + a, 470 - h * .8, x + a, 470 - h); c.set_source_rgba(*rgb(M[2])); c.set_line_width(6); c.stroke()
                for k in range(6): q = k * math.pi / 3 + x; c.save(); c.translate(x + a + R * .72 * math.cos(q), 470 - h + R * .66 * math.sin(q)); c.rotate(q); c.scale(R * .56, R * .36); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(*rgb(m)); c.fill()
                c.arc(x + a, 470 - h, R * .34, 0, 7); c.set_source_rgba(*rgb('#f5a81c' if m != '#ffd23f' else '#a8591a')); c.fill()
    return AS._ve_cairo(ve, 1500, 460, 0)


def tien_canh(img, cam, t, kieu='co_hoa', cao=170, mo=2.2, gio=1.0, nhay=0.0, giua=1.0):
    """Lấp dải trống ở đáy khung bằng tiền cảnh gần máy: cỏ hoa đung đưa hai lớp, trượt nhanh hơn cảnh khi máy lia (thị sai). Dải này nằm dưới nút YouTube nên không che truyện.
        img = CANH().ve(...); img = BC.tien_canh(img, cam, T); img = cham(hau_ky(img, ...))        # trước hậu kỳ, trước chữ
    kieu: 'co_hoa' (trưa) | 'co_chieu' | 'lua' (lúa chín) | 'khan_gia' (khán giả hạt gạo, gà con nhìn từ sau lưng, nhún theo nhịp; cho cảnh sân khấu, thi thố).
    nhay (0..1, riêng khán giả): nhảy cẫng, tung nón; đặt theo cú cười, ví dụ nhay=max(0, 1 - (T - t_cu) / .8). Khán giả nên đặt cao=250.
    giua (0..1): độ đầy ở giữa khung; 0 là chỉ còn hai góc (nhân vật thoáng chân, hợp cảnh đông hoặc có nhiều đồ dưới đất).
    cao: chiều cao dải ở giữa khung (px, hai mép cao hơn). Đặt dưới 330 để không chạm nhân vật. Mỗi tập chỉ 2–4 cảnh rộng, và các cảnh cùng góc thì cùng có hoặc cùng không. Tốn khoảng 15 mili giây mỗi khung."""
    import cv2, numpy as np
    from core import W, H
    if kieu != 'khan_gia' and kieu not in MAU_TC: raise ValueError(f'tien_canh: chưa có kiểu {kieu!r}, chọn {tuple(MAU_TC)} hoặc khan_gia')
    if cao < 40: return img
    if kieu == 'khan_gia': return _khan_gia(img, cam, t, cao, mo, nhay)
    img = np.ascontiguousarray(img).copy(); Z = cam['zoom']; dx = cam['may_x'] * 1.5 * (1 + .3 * (Z - 1)); k = cao / 400 * (1 + .18 * min(1.0, Z - 1))
    for i, (sd, tl, day, them) in enumerate(((1, 1.12, 0, 0), (2, 1.0, 1, 34))):
        khoa = (kieu, sd, round(mo, 1), round(k, 2))
        if khoa not in _TC:
            a = _tam_co(kieu, sd); a = cv2.resize(a, None, fx=max(.86, k * tl), fy=k * tl * 1.12, interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(a, (0, 0), max(.4, mo * (.6 + .8 * i)))
            if not i: a[:, :, :3] = (a[:, :, :3] * .62).astype(np.uint8)
            _TC[khoa] = a
        a = _TC[khoa]; h, w = a.shape[:2]; y0 = H - h + int(them * k); lac = gio * (9 * math.sin(t * 1.5 + i * 1.3) + 4 * math.sin(t * 3.7 + i)) * k
        M = np.float32([[1, -lac / h, lac - (w - W) / 2 - np.clip(dx * (1 + .35 * i), -(w - W) / 2 + 30, (w - W) / 2 - 30)], [0, 1, 0]]); b = cv2.warpAffine(a, M, (W, h), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        if giua < 1: q = np.clip((np.abs(np.linspace(-1, 1, W)) - .42) / .38, 0, 1); q = giua + (1 - giua) * q * q * (3 - 2 * q); b = (b * q[None, :, None]).astype(np.uint8)
        vung = np.ascontiguousarray(img[y0:H]); AS._ghep(vung, b[:H - y0]); img[y0:H] = vung
    return img


def _khan_gia(img, cam, t, cao, mo, nhay=0.0):
    """Hàng khán giả nhìn từ sau lưng, sẫm và hơi nhoè để không tranh với sân khấu."""
    import cv2, numpy as np, cairocffi as cairo
    from core import W, H, rgb
    from nang_cap import non_la
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 520); c = cairo.Context(s); r = random.Random(77); dx = cam['may_x'] * 1.4; ds = []
    for hang in (0, 1):
        for i in range(8): ds.append((hang, -60 + i * 168 + 84 * hang + r.uniform(-22, 22), ('non', 'nep', 'non', 'ga', 'gao', 'non', 'caphe')[(i * 3 + hang * 2) % 7], r.uniform(.88, 1.12), r.uniform(0, 6.28)))
    for hang, x, loai, co, pha in ds:
        x = (x - dx * (1 + .3 * hang) + 150) % (W + 300) - 150; k = cao / 100 * (.62 + .18 * hang) * co; nhun = abs(math.sin(t * math.pi * 2 + pha * .25)) * 12 * k / 2 + nhay * 58 * abs(math.sin(t * math.pi * 2 * 1.5 + pha)); toi = .50 + .10 * hang
        c.save(); c.translate(x, 520 - cao * (.56 - .44 * hang) - nhun); c.rotate((.05 + .10 * nhay) * math.sin(t * math.pi * (1 + 2 * (nhay > 0)) + pha)); c.scale(k, k)
        m = {'gao': '#f3ead8', 'non': '#f3ead8', 'nep': '#efe2c4', 'ga': '#d9ae45', 'caphe': '#8a5128'}[loai]; q = rgb(m)
        c.save(); c.scale(38 if loai != 'ga' else 44, 50 if loai != 'ga' else 46); c.arc(0, .3, 1, 0, 7); c.restore(); g = cairo.LinearGradient(0, -45, 0, 70); g.add_color_stop_rgba(0, *(min(1, v * (toi + .30) * w) for v, w in zip(q[:3], (1.08, .92, .78))), 1); g.add_color_stop_rgba(1, *(v * toi * .60 * w for v, w in zip(q[:3], (1.0, .78, .80))), 1); c.set_source(g); c.fill_preserve(); c.set_source_rgba(.13, .08, .07, 1); c.set_line_width(3); c.stroke()
        c.save(); c.scale(38 if loai != 'ga' else 44, 50 if loai != 'ga' else 46); c.arc(0, .3, .93, -2.6, -.54); c.restore(); c.set_source_rgba(1, .86, .55, .75); c.set_line_width(3.2); c.stroke()      # viền đèn sân khấu
        if loai == 'ga':
            for a in (-.4, 0, .4): c.save(); c.translate(0, -30); c.rotate(a); c.scale(7, 17); c.arc(0, -1, 1, 0, 7); c.restore(); c.set_source_rgba(.50 * (toi + .3), .12, .10, 1); c.fill()
        elif loai == 'nep':
            for j in range(3):
                for i in range(-5, 5): c.rectangle(i * 6.6, -30 + j * 6.6, 6.6, 6.6); v = (.75 if (i + j) % 2 else .14) * (toi + .25); c.set_source_rgba(v, v, v, 1); c.fill()
        elif loai == 'caphe':
            for sd in (-1, 1): c.move_to(0, -36); c.curve_to(sd * 10, -58, sd * 30, -56, sd * 34, -46); c.curve_to(sd * 22, -36, sd * 8, -34, 0, -36); c.set_source_rgba(.25, .48 * (toi + .3), .16, 1); c.fill()
        elif loai == 'non': c.push_group(); c.translate(0, 6 - 26 * nhay * abs(math.sin(t * math.pi * 3 + pha - .5))); non_la(c, .04 * math.sin(t * 6 + pha)); p = c.pop_group(); c.set_source(p); c.paint(); c.push_group(); c.translate(0, 6 - 26 * nhay * abs(math.sin(t * math.pi * 3 + pha - .5))); non_la(c, .04 * math.sin(t * 6 + pha)); p = c.pop_group(); c.set_source_rgba(.16, .07, .10, .34 - .08 * hang); c.mask(p)
        c.restore()
    s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(520, W, 4).copy(); a = cv2.GaussianBlur(a, (0, 0), max(.3, mo * .7)); img = np.ascontiguousarray(img).copy(); v = np.ascontiguousarray(img[H - 520:]); AS._ghep(v, a); img[H - 520:] = v; return img


CO_CANH = {'toan': .17, 'vua': .27, 'trung': .38, 'can': .56, 'dac_ta': .80}      # chiều cao nhân vật (cả nón) so với chiều cao khung


def co_canh(giay, ten, x, y_chan, cao, vi_tri=None):
    """Một mốc máy quay theo CỠ CẢNH thay vì con số zoom: 'toan' | 'vua' | 'trung' | 'can' | 'dac_ta'.
    (x, y_chan): bàn chân nhân vật; cao: chiều cao cả nón (Hạt Gạo khoảng 1,9 × s). Trả về mốc cho may():
        MOC = [co_canh(0, 'vua', gx, 1560, 1.9 * S), co_canh(1.4, 'dac_ta', gx, 1560, 1.9 * S)]
    Hai mốc liền nhau nên cách nhau ít nhất một cỡ; cận và đặc tả ngắm vào MẶT, toàn và vừa ngắm vào cả thân."""
    from core import H
    Z = max(1.0, CO_CANH[ten] * H / cao); f = {'toan': .5, 'vua': .5, 'trung': .50, 'can': .52, 'dac_ta': .46}[ten]
    return (giay, (x, y_chan - cao * f), vi_tri or (520, {'toan': 1180, 'vua': 1160, 'trung': 1130, 'can': 1080, 'dac_ta': 1040}[ten]), Z)


def cat(giay, truoc, sau):
    """Cắt cứng giữa hai mốc máy (không lia): dùng trong MOC bằng *cat(2.5, moc_a, moc_b)."""
    return ((giay - 1e-4, *truoc[1:]), (giay, *sau[1:]))


def giu_khung(cam, hop, le=(50, 60, 150, 210), nen=(-156, 1236, 0, 1920)):
    """Sửa máy quay để không nhân vật nào bị mép khung cắt: dời trước, còn thiếu thì lùi máy; rồi chặn không lộ mép nền.
    hop: [(x0, y0, x1, y1), ...] toạ độ cảnh của các vật phải thấy trọn. le: lề trái, phải, trên, dưới trên khung."""
    from core import W, H
    c = dict(cam); cx, cy = c['tam_zoom']
    if hop:
        X0, Y0, X1, Y1 = min(h[0] for h in hop), min(h[1] for h in hop), max(h[2] for h in hop), max(h[3] for h in hop)
        c['zoom'] = max(1.0, min(c['zoom'], (W - le[0] - le[1]) / max(1, X1 - X0), (H - le[2] - le[3]) / max(1, Y1 - Y0)))
        dy_cu = c['rung'][1]; Z0 = cam['zoom']; c['rung'] = (c['rung'][0], dy_cu * c['zoom'] / Z0 if abs(dy_cu) > 40 else dy_cu); Z = c['zoom']
        px = lambda x: (x - c['may_x'] - cx) * Z + cx + c['rung'][0]; py = lambda y: (y - cy) * Z + cy + c['rung'][1]
        dx = max(0, le[0] - px(X0)) - max(0, px(X1) - (W - le[1])); dy = max(0, le[2] - py(Y0)) - max(0, py(Y1) - (H - le[3]))
        c['may_x'] -= dx / Z; c['rung'] = (c['rung'][0], c['rung'][1] + dy)
    Z = c['zoom']; hut = H - ((nen[3] - cy) * Z + cy + c['rung'][1]); c['rung'] = (c['rung'][0], c['rung'][1] + max(0, hut))
    thua = (nen[2] - cy) * Z + cy + c['rung'][1]; c['rung'] = (c['rung'][0], c['rung'][1] - max(0, thua))
    tr = nen[0] - ((-cx - c['rung'][0]) / Z + c['may_x'] + cx); ph = (W - cx - c['rung'][0]) / Z + c['may_x'] + cx - nen[1]; c['may_x'] += max(0, tr) - max(0, ph)
    return c


def rung(t, t0, manh=12, dai=0.45):
    """Rung máy tắt dần sau thời điểm t0 (tiếp đất, sấm…). Truyền vào may(..., rung=BC.rung(t, 3.05))."""
    if not (t0 < t < t0 + dai):
        return (0.0, 0.0)
    k = (t0 + dai - t) / dai
    return (manh * k * math.sin(t * 71), manh * 0.8 * k * math.cos(t * 59))


# ------------------------------------------------------------------ diễn xuất mẫu
def nhay(t, t0, cao=220, da=0.25, bay=0.6, dap=0.35):
    """Pha nhảy chuẩn bắt đầu tại t0: lấy đà (nén 30%) → bật (duỗi, giữ đỉnh) → tiếp đất (nén) → ổn định.
    Trả về dict: dy (cộng vào y nhân vật, âm = lên), squash, non_dy (nón bay trễ), bay (True khi đang trên không),
    dat (True ngay lúc tiếp đất – để bắn nước/rung máy)."""
    x = t - t0
    out = dict(dy=0.0, squash=1.0, non_dy=0.0, bay=False, dat=False)
    if x < 0:
        return out
    if x < da:
        p = x / da; out.update(dy=30 * ease(p), squash=1 - 0.3 * ease(p))
    elif x < da + bay:
        p = (x - da) / bay
        h = math.sin(math.pi * min(1.0, p * 1.15)) if p < 0.43 else (1.0 if p < 0.57 else math.sin(math.pi * (0.5 + (p - 0.57) / 0.86)))
        out.update(dy=-cao * h, squash=1.2 - 0.2 * min(1, p * 2.2), bay=True)
        out['non_dy'] = 10 * math.sin(math.pi * min(1, p / 0.42)) if p < 0.42 else -48 * math.sin(math.pi * (p - 0.42) / 0.58 * 0.9)
    elif x < da + bay + dap:
        p = (x - da - bay) / dap
        out.update(dy=14 * math.sin(math.pi * p), squash=1 - 0.2 * math.sin(math.pi * p) * (1 - p), dat=p < 0.15)
        out['non_dy'] = -48 * math.sin(math.pi * 0.9) * (1 - p)
    else:
        y = x - da - bay - dap
        out.update(squash=1 + 0.03 * math.sin(y * 25) * max(0, 1 - y), non_dy=6 * math.sin(y * 22) * math.exp(-y * 6))
    return out


# ------------------------------------------------------------------ sân vườn miền Tây (Tập 5): nhà lá, hàng rào tre, cây gòn
def _vuon_xa(chieu=False):
    """Hậu cảnh RÕ cho sân vườn (Xưởng 24/12): thay dải cây trắng nhoà. Ba tầng đậm nhạt theo khoảng cách: rặng cây xa xanh lơ, ruộng lúa có bờ và luống,
    rồi hàng dừa, chuối, tre sẫm sau hàng rào. Mọi tầng tối hơn thân nhân vật, để nhân vật trắng luôn nổi."""
    import cairocffi as cairo
    from core import rgb
    from dao_cu import tan_la
    hg = (-0.6, -0.7) if chieu else (0.5, -0.85)
    XA = ('#5a6b9c', '#7d7fae', '#a48fb0') if chieu else ('#4e8f9c', '#6aa8a8', '#8cc0b0')
    LA = ('#3a3a52', '#525650', '#77714d', '#a2844f', '#cba062') if chieu else ('#24513f', '#35704f', '#54905a', '#7fac68', '#b9d08a')
    LUA = ('#a98a52', '#cfa55c', '#857548') if chieu else ('#8cb865', '#b4d07e', '#74a05a')

    def rang_xa(c):
        r = random.Random(171)
        for y0, m, cao, n in ((1000, XA[2], 150, 26), (1018, XA[1], 118, 30), (1030, XA[0], 92, 34)):
            for i in range(n):
                x = -200 + 1480 * i / (n - 1) + r.uniform(-20, 20); R = cao * r.uniform(.35, .72); c.save(); c.translate(x, y0 - R * .45); c.scale(R * 1.15, R); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(*rgb(m)); c.fill()
            for _ in range(7):                                    # dừa nhô lên khỏi rặng cây
                x, h = r.uniform(-160, 1240), cao * r.uniform(1.1, 1.75); _dua(c, x, y0, h, m, m, r, 4.0)
            c.rectangle(-200, y0 - 20, 1500, 60); c.set_source_rgba(*rgb(m)); c.fill()

    def ruong(c):
        r = random.Random(172); g = cairo.LinearGradient(0, 1015, 0, 1250); g.add_color_stop_rgba(0, *rgb(LUA[1])); g.add_color_stop_rgba(.35, *rgb(LUA[0])); g.add_color_stop_rgba(1, *rgb(LUA[2])); c.rectangle(-200, 1015, 1500, 260); c.set_source(g); c.fill()
        for i in range(-14, 15):                                 # luống lúa tụ về một điểm
            c.move_to(540 + i * 24, 1015); c.line_to(540 + i * 150, 1270); c.set_source_rgba(*rgb(LUA[2], .55)); c.set_line_width(5); c.stroke()
        for y, w in ((1040, 5), (1082, 9)): c.move_to(-200, y); c.curve_to(300, y - 6, 800, y + 8, 1300, y); c.set_source_rgba(*rgb('#8a6a3a' if chieu else '#c8b46a')); c.set_line_width(w); c.stroke()
        for _ in range(420):
            y = 1022 + 230 * r.random() ** .8; k = .4 + (y - 1015) / 180; x = r.uniform(-200, 1300); c.move_to(x, y); c.line_to(x + r.uniform(-4, 4) * k, y - 13 * k); c.set_source_rgba(*rgb(r.choice(LUA), .8)); c.set_line_width(2.4 * k); c.stroke()

    def vuon(c):
        r = random.Random(173)
        for x, h in ((-70, 560), (1010, 640), (1165, 470), (120, 400)): _dua(c, x, 1262, h, LA[2], LA[1], r, 13, LA[3])
        tan_la(c, [(-150, 1180, 120), (-30, 1205, 95), (70, 1215, 74), (1230, 1165, 135), (1120, 1200, 100), (1020, 1218, 72), (925, 1228, 52), (165, 1230, 50)], hg, 21, .55, 34, LA)
        for x, h, sg in ((598, 205, 1), (838, 262, -1)): _chuoi(c, x, 1262, h, LA, r)
    ss = [AS.Lop(rang_xa, z=8, suong=0.0, mo=4.0), AS.Lop(ruong, z=4, suong=0.0, mo=2.0), AS.Lop(vuon, z=2.0, suong=0.0, mo=2.6)]      # mờ nhẹ sau hàng rào: nhân vật nét hơn nền
    return ss


def _dua(c, x, y, h, mau, than, r, day=8.0, sang=None):
    """Cây dừa bóng gọn: thân cong thon, tàu lá rủ có răng lá."""
    from core import rgb
    ng = r.uniform(-.22, .22); tx, ty = x + ng * h, y - h
    c.move_to(x - day * .8, y); c.curve_to(x - day * .6 + ng * h * .2, y - h * .5, tx - day * .4, ty + h * .2, tx - day * .3, ty); c.line_to(tx + day * .3, ty); c.curve_to(tx + day * .4, ty + h * .2, x + day * .6 + ng * h * .2, y - h * .5, x + day * .8, y); c.close_path(); c.set_source_rgba(*rgb(than)); c.fill()
    L = h * .40 + 22
    for i in range(11):
        a = -math.pi / 2 + (i - 5) * .47 + r.uniform(-.10, .10); l_ = L * r.uniform(.85, 1.1); ex, ey = tx + l_ * math.cos(a), ty + l_ * math.sin(a) * .62 + l_ * .34 * abs(math.cos(a)); mx, my = tx + l_ * .55 * math.cos(a), ty + l_ * .62 * math.sin(a) - l_ * .10
        m = sang if sang and math.cos(a) * .5 - math.sin(a) > .62 else mau
        q = lambda u: ((1 - u) ** 2 * tx + 2 * u * (1 - u) * mx + u * u * ex, (1 - u) ** 2 * ty + 2 * u * (1 - u) * my + u * u * ey)
        c.move_to(tx, ty)                                        # tàu lá: phiến liền, mép dưới xẻ thành từng lá nhọn
        for k in range(1, 9): c.line_to(*q(k / 8))
        for k in range(16, 0, -1):
            u = k / 16; px, py = q(u); d = l_ * .27 * math.sin(math.pi * min(1, u * .80 + .16)) * (1.0 if k % 2 else .50); c.line_to(px + d * .28 * math.cos(a), py + d)
        c.close_path(); c.set_source_rgba(*rgb(m)); c.fill()
        c.move_to(tx, ty); c.curve_to(mx, my, mx, my, ex, ey); c.set_source_rgba(*rgb(m)); c.set_line_width(max(2.0, l_ * .035)); c.stroke()


def _chuoi(c, x, y, h, LA, r):
    """Cây chuối: thân bẹ, tàu lá to có gân sáng."""
    from core import rgb
    c.rectangle(x - h * .05, y - h * .6, h * .10, h * .6); c.set_source_rgba(*rgb(LA[3])); c.fill()
    for i in range(6):
        a = -math.pi / 2 + (i - 2.5) * .46 + r.uniform(-.08, .08); L = h * r.uniform(.62, .80); c.save(); c.translate(x, y - h * .58); c.rotate(a); c.move_to(0, 0); c.curve_to(L * .3, -L * .20, L * .8, -L * .16, L, 0); c.curve_to(L * .8, L * .16, L * .3, L * .20, 0, 0)
        c.set_source_rgba(*rgb(LA[2] if i % 2 else LA[3])); c.fill_preserve(); c.set_source_rgba(*rgb(LA[0], .7)); c.set_line_width(2.5); c.stroke(); c.move_to(0, 0); c.line_to(L * .96, 0); c.set_source_rgba(*rgb(LA[4])); c.set_line_width(3.5); c.stroke()
        for k in range(3, 9): c.move_to(L * k / 10, 0); c.line_to(L * (k + .8) / 10, (-1) ** k * L * .13); c.set_source_rgba(*rgb(LA[0], .35)); c.set_line_width(2); c.stroke()
        c.restore()


def _san_co(c, chieu=False):
    """Mặt sân có lối đi đất sáng giữa hai mảng cỏ, theo phối cảnh (thay cho đất nâu loang lổ phủ kín 1/3 dưới khung)."""
    import cairocffi as cairo
    from core import rgb, H
    r = random.Random(174); D0 = 1240; CO = ('#86783f', '#6b6838', '#434b32') if chieu else ('#93bd62', '#6b9f4e', '#437a45'); DAT = ('#e6b07a', '#b9764c') if chieu else ('#f0d19a', '#cf9a62')
    g = cairo.LinearGradient(0, D0, 0, H)
    for k, m in zip((0, .35, 1), CO): g.add_color_stop_rgba(k, *rgb(m))
    c.rectangle(-200, D0, 1500, H - D0); c.set_source(g); c.fill()
    for _ in range(1500):                                        # thảm cỏ: vệt ngắn, càng gần càng to
        y = D0 + 4 + (H - D0) * r.random() ** 1.15; k = .35 + (y - D0) / 330; x = r.uniform(-200, 1300); a = r.gauss(0, .35); m = r.choice(CO[:2] if y < 1600 else CO)
        c.move_to(x, y); c.line_to(x + 15 * k * math.sin(a), y - 15 * k * math.cos(a)); c.set_source_rgba(*rgb(m, .75)); c.set_line_width(3.0 * k); c.set_line_cap(1); c.stroke()
    def loi(them=0.0):
        c.move_to(372 - them, D0); c.curve_to(250 - them, 1330, 40 - them, 1480, 20 - them, 1640); c.curve_to(0 - them, 1760, -90 - them, 1850, -160, H + 20); c.line_to(1250, H + 20); c.curve_to(1190 + them, 1850, 1100 + them, 1760, 1080 + them, 1640); c.curve_to(1050 + them, 1480, 820 + them, 1330, 700 + them, D0); c.close_path()
    loi(16); c.set_source_rgba(*rgb(CO[2], .45)); c.fill(); loi(); g = cairo.LinearGradient(0, D0, 0, H); g.add_color_stop_rgba(0, *rgb(DAT[0])); g.add_color_stop_rgba(1, *rgb(DAT[1])); c.set_source(g); c.fill()
    B = lambda p, u: tuple((1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * d + u ** 3 * e for a, b, d, e in zip(*p)); doan = (((372, D0), (250, 1330), (40, 1480), (20, 1640)), ((20, 1640), (0, 1760), (-90, 1850), (-160, H)))
    for q in doan:                                               # mép lối đi: cỏ mọc lấn vào, bám đúng đường cong
        for n in range(150):
            x0, y = B(q, n / 150); k = .55 + (y - D0) / 330
            for sd in (-1, 1): x = (x0 if sd < 0 else 1072 - x0) + r.gauss(-4 * sd, 5 * k) * 1.0; a = r.gauss(-.3 * sd, .45); c.move_to(x, y + 6 * k); c.line_to(x + 16 * k * math.sin(a), y + 6 * k - 17 * k * math.cos(a)); c.set_source_rgba(*rgb(r.choice(CO))); c.set_line_width(3.0 * k); c.stroke()


def _san_vuon(bang_mau='trua', co_gon=True):
    import cairocffi as cairo
    from core import rgb, ellipse, H
    from dao_cu import nha_la, hang_rao_tre, cay_gon, day_den
    CT, DAT = 1020, 1240
    sun = (700, 300) if bang_mau == 'trua' else (230, 820)
    ro = bool(AS._HM and AS._HM.get('nen_ro')); chieu = bang_mau != 'trua'      # nền rõ (Xưởng 24/12): xem _vuon_xa, _san_co

    def cay_xa(c):
        rng = random.Random(71); c.save(); c.scale(0.5, 0.5); N.hang_cay(c, -380, 2500, CT * 2, rng, cao=(220, 360)); c.restore()

    def nha(c):
        nha_la(c, 40, 1185, 470, 330, random.Random(72))

    def rao(c):
        if not ro: c.rectangle(-170, DAT - 6, 1420, 140); c.set_source_rgba(*rgb('#cfae7c')); c.fill()   # dải đất liền rào: che khe khi máy quay lia dọc
        rng = random.Random(73); hang_rao_tre(c, -170, 1250, 1255, rng)
        day_den(c, -170, 560, 1150, 0.0, vong=30, so=12, nhay=False)

    def dat(c):
        if ro: return _san_co(c, chieu)
        c.rectangle(-170, DAT, 1420, H - DAT)
        g = cairo.LinearGradient(0, DAT, 0, H); g.add_color_stop_rgba(0, *rgb('#cfae7c')); g.add_color_stop_rgba(1, *rgb('#a7804f'))
        c.set_source(g); c.fill()
        rng = random.Random(74)
        for i in range(90):                              # cỏ lún phún + sỏi
            x = rng.uniform(-160, 1240); y = rng.uniform(DAT + 10, H - 20); k = 0.5 + (y - DAT) / (H - DAT)
            if rng.random() < 0.7:
                for j in range(4):
                    c.move_to(x, y); c.line_to(x + rng.uniform(-10, 10) * k, y - rng.uniform(10, 26) * k)
                    c.set_source_rgba(*rgb(rng.choice(['#7a9a3a', '#8aab45']))); c.set_line_width(3 * k); c.stroke()
            else:
                ellipse(c, x, y, 7 * k, 4 * k); c.set_source_rgba(0.55, 0.45, 0.35, 0.7); c.fill()

    def gon(c):
        cay_gon(c, 905, 1290, 1145, random.Random(75))

    def co_gan(c):
        rng = random.Random(76)
        for x in (-60, 30, 1060, 1150):
            for j in range(9):
                a = rng.uniform(-0.6, 0.6); L = rng.uniform(110, 190)
                c.move_to(x, 1960); c.curve_to(x + a * 30, 1960 - L * 0.5, x + a * L * 0.6, 1960 - L * 0.8, x + a * L, 1960 - L)
                c.set_source_rgba(*rgb(rng.choice(['#5f8f3a', '#6fa045', '#557f32']))); c.set_line_width(9); c.stroke()

    return AS.Canh(AS.troi(mat_troi=sun, chan_troi=CT, bang_mau=bang_mau if not ro else ('chieu_tim' if chieu else 'trua_xanh'), seed=7),
                   lop=(_vuon_xa(chieu) if ro else [AS.Lop(cay_xa, z=6, chat_lieu=0.4)]) + [AS.Lop(nha, z=2.4, chat_lieu=0.9), AS.Lop(rao, z=1.6, chat_lieu=0.6),
                        AS.Lop(dat, z=1.0, mo=0, chat_lieu=0.7)] + ([AS.Lop(gon, z=1.15, mo=0, chat_lieu=0.5)] if co_gon else []),
                   truoc=[] if ro else [AS.Lop(co_gan, z=0.6)], chan_troi=CT, mat_troi=sun, nuoc=False, hao_quang=0.3)


THONG_TIN['san_vuon'] = dict(chan_troi=1020, dat_y=1240, chan_nv=1560, gon=(905, 1290, 1145), mat_troi=(700, 300), huong_nang=(0.5, -0.85),
                             ghi_chu='sân đất y≥1240, chân nhân vật y≈1560; cây gòn gốc (905, 1290) cao 1145 ở z=1.15 – trái gòn vẽ động '
                                     'bằng ve_xa=[(1.15, ham)] tại dao_cu.gon_trai(905, 1290, 1145); dây đèn hàng rào y≈1150 (z=1.6)')
THONG_TIN['san_vuon_chieu'] = dict(THONG_TIN['san_vuon'], mat_troi=(230, 820), huong_nang=(-0.6, -0.7))
_DUNG['san_vuon'] = lambda: _san_vuon('trua')
_DUNG['san_vuon_chieu'] = lambda: _san_vuon('hoang_hon')
# vườn xoài (Hạt Gạo hái xoài, 21/12): sân vườn trưa, bỏ cây gòn để dựng cây xoài động (dao_cu.cay_xoai) ở mặt phẳng nhân vật
THONG_TIN['vuon_xoai'] = dict(THONG_TIN['san_vuon'], gon=None,
                              ghi_chu='như san_vuon nhưng không có cây gòn; cây xoài vẽ động bằng dao_cu.cay_xoai trong ve_nhan_vat')
_DUNG['vuon_xoai'] = lambda: _san_vuon('trua', co_gon=False)


# ------------------------------------------------------------------ gian bếp buổi sáng (Tập 9, Xưởng 23/12 trích ep09_noicom.py)
def _bep():
    import cairocffi as cairo
    from core import rgb, H
    from nang_cap import _el, INK
    SUN = (200, 560)

    def _tuong(c):
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.rectangle(-170, 0, 1420, 1400); c.rectangle(30, 330, 360, 460)
        g = cairo.LinearGradient(-170, 300, 1250, 1100)
        g.add_color_stop_rgba(0, *rgb('#6fb6ad')); g.add_color_stop_rgba(0.45, *rgb('#4d9a95')); g.add_color_stop_rgba(1, *rgb('#2f6f74'))
        c.set_source(g); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        rng = random.Random(9)
        for _ in range(70):                              # vết sơn cũ
            _el(c, rng.uniform(-160, 1240), rng.uniform(0, 960), rng.uniform(20, 90), rng.uniform(8, 30))
            c.set_source_rgba(*(rgb(rng.choice(['#8accc2', '#2c6a6c']))[:3]), 0.10); c.fill()
        for j, y in enumerate(range(985, 1400, 74)):     # gạch men trắng ngà
            for x in range(-180 + 37 * (j % 2), 1260, 74):
                c.rectangle(x + 2, y + 2, 70, 70); c.set_source_rgba(*rgb(rng.choice(['#e8e0cc', '#ddd3bb', '#efe8d6', '#d3cbb4']))); c.fill()
                if rng.random() < 0.16:                  # gạch hoa
                    for k in range(4):
                        a = k * math.pi / 2 + math.pi / 4; _el(c, x + 37 + 13 * math.cos(a), y + 37 + 13 * math.sin(a), 10, 10)
                        c.set_source_rgba(*rgb('#3b7fa0')); c.fill()
                    _el(c, x + 37, y + 37, 6, 6); c.set_source_rgba(*rgb('#e8a83a')); c.fill()
        c.rectangle(-170, 968, 1420, 18); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
        # cửa sổ gỗ + song
        go, dam = rgb('#9a6337'), rgb('#5e3a1e')
        for (x, y, w, h) in ((12, 312, 396, 22), (12, 780, 396, 26), (12, 312, 22, 480), (386, 312, 22, 480)):
            c.rectangle(x, y, w, h); c.set_source_rgba(*go); c.fill_preserve(); c.set_source_rgba(*dam); c.set_line_width(3); c.stroke()
        for x in (105, 185, 265, 345):
            c.rectangle(x - 5, 334, 10, 446); c.set_source_rgba(*go); c.fill()
        c.rectangle(-10, 806, 440, 20); c.set_source_rgba(*rgb('#7a4a28')); c.fill()
        for i, x in enumerate((60, 330)):                # chậu hành trên bệ cửa
            c.move_to(x - 34, 746); c.line_to(x + 34, 746); c.line_to(x + 25, 806); c.line_to(x - 25, 806); c.close_path()
            c.set_source_rgba(*rgb('#c8653a')); c.fill_preserve(); c.set_source_rgba(*dam); c.stroke()
            for k in range(9):
                a = rng.uniform(-0.5, 0.5); L = rng.uniform(60, 120)
                c.move_to(x + rng.uniform(-22, 22), 748); c.curve_to(x + a * 20, 748 - L * 0.5, x + a * 50, 748 - L * 0.8, x + a * 100, 748 - L)
                c.set_source_rgba(*rgb(rng.choice(['#5f9f3a', '#7dbb4a', '#478a34']))); c.set_line_width(7); c.stroke()
        # kệ gỗ + hũ, treo vá, rổ
        for y in (560, 800):
            c.rectangle(560, y, 640, 22); c.set_source_rgba(*rgb('#8a5a33')); c.fill()
            c.rectangle(560, y + 22, 640, 10); c.set_source_rgba(0.1, 0.12, 0.12, 0.35); c.fill()
        for x, y, w, h, m, n in ((600, 560, 84, 120, '#d9a441', '#8a4b2a'), (706, 560, 70, 90, '#c94f3d', '#6d2a22'), (800, 560, 100, 140, '#e9dcc0', '#8a5a33'),
                                 (930, 560, 76, 104, '#7fae58', '#3f6a35'), (1030, 560, 90, 126, '#c9793a', '#6b3a1c'),
                                 (620, 800, 96, 100, '#e7ddcb', '#4a77a8'), (744, 800, 72, 130, '#a9432f', '#5a231a'), (842, 800, 96, 88, '#e0b45a', '#8a5a33')):
            g = cairo.LinearGradient(x, 0, x + w, 0); r0 = rgb(m)
            g.add_color_stop_rgba(0, *[min(1, v * 1.12) for v in r0[:3]], 1); g.add_color_stop_rgba(1, *[v * 0.72 for v in r0[:3]], 1)
            c.move_to(x + 8, y - h); c.curve_to(x - 6, y - h * 0.7, x - 4, y, x + 6, y); c.line_to(x + w - 6, y); c.curve_to(x + w + 4, y, x + w + 6, y - h * 0.7, x + w - 8, y - h)
            c.close_path(); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK, 1); c.set_line_width(3); c.stroke()
            c.rectangle(x + 4, y - h - 18, w - 8, 20); c.set_source_rgba(*rgb(n)); c.fill()
        for i, x in enumerate((980, 1050, 1120)):        # vá, chảo treo
            c.move_to(x, 832); c.line_to(x, 905); c.set_source_rgba(*rgb('#5b4a3c')); c.set_line_width(9); c.stroke()
            _el(c, x, 925, 26 + 4 * i, 26 + 4 * i); c.set_source_rgba(*rgb('#4c4f55')); c.fill_preserve(); c.set_source_rgba(0.15, 0.15, 0.17, 1); c.set_line_width(3); c.stroke()
            _el(c, x - 8, 917, 8, 8); c.set_source_rgba(1, 1, 1, 0.35); c.fill()

    def _do_ban(c):
        """Đồ đặt cuối bàn: bình thủy, chai nước mắm, rổ trứng – hơi nhoè."""
        c.save()
        g = cairo.LinearGradient(985, 0, 1115, 0); g.add_color_stop_rgba(0, *rgb('#f08a9a')); g.add_color_stop_rgba(1, *rgb('#a83f56'))
        c.rectangle(985, 1090, 130, 270); c.set_source(g); c.fill()
        c.move_to(995, 1090); c.line_to(1105, 1090); c.line_to(1080, 1030); c.line_to(1020, 1030); c.close_path(); c.set_source_rgba(*rgb('#d9dde0')); c.fill()
        for k in range(3):
            _el(c, 1050 + 18 * math.cos(k * 2.1), 1220 + 18 * math.sin(k * 2.1), 17, 17); c.set_source_rgba(1, 0.93, 0.6, 1); c.fill()
        c.move_to(-60, 1360); c.line_to(-60, 1180); c.curve_to(-60, 1140, -35, 1140, -35, 1090); c.line_to(-5, 1090); c.curve_to(-5, 1140, 20, 1140, 20, 1180); c.line_to(20, 1360); c.close_path()
        g = cairo.LinearGradient(-60, 0, 20, 0); g.add_color_stop_rgba(0, *rgb('#b05a1e')); g.add_color_stop_rgba(1, *rgb('#5a260c')); c.set_source(g); c.fill()
        c.rectangle(-58, 1220, 76, 80); c.set_source_rgba(*rgb('#f3e3b8')); c.fill()
        c.rectangle(-38, 1072, 36, 24); c.set_source_rgba(*rgb('#c0392b')); c.fill()
        for i, x in enumerate((95, 150, 205, 122, 178)):
            _el(c, x, 1305 - 34 * (i > 2), 32, 40); c.set_source_rgba(*rgb('#f0d3ae' if i % 2 else '#e8bd92')); c.fill_preserve(); c.set_source_rgba(*INK, 0.7); c.set_line_width(2.5); c.stroke()
        c.move_to(50, 1300); c.line_to(250, 1300); c.line_to(225, 1365); c.line_to(75, 1365); c.close_path(); c.set_source_rgba(*rgb('#b98a4a')); c.fill()
        for k in range(9):
            c.move_to(55 + 23 * k, 1302); c.line_to(76 + 18 * k, 1364); c.set_source_rgba(*rgb('#7d5a2a')); c.set_line_width(4); c.stroke()
        c.restore()

    def _ban(c):
        c.rectangle(-170, 1355, 1420, 330); g = cairo.LinearGradient(0, 1355, 0, 1685)
        g.add_color_stop_rgba(0, *rgb('#a9692f')); g.add_color_stop_rgba(0.5, *rgb('#c98642')); g.add_color_stop_rgba(1, *rgb('#b87437')); c.set_source(g); c.fill()
        rng = random.Random(5)
        for x in range(-900, 2000, 190):                 # ván gỗ theo phối cảnh
            c.move_to(540 + (x - 540) * 0.72, 1355); c.line_to(540 + (x - 540) * 1.12, 1685); c.set_source_rgba(0.28, 0.14, 0.05, 0.55); c.set_line_width(4); c.stroke()
        for _ in range(80):
            y = rng.uniform(1362, 1680); x = rng.uniform(-160, 1240); L = rng.uniform(20, 90)
            c.move_to(x, y); c.line_to(x + (x - 540) * 0.08, y + L * 0.4); c.set_source_rgba(0.3, 0.15, 0.05, 0.22); c.set_line_width(rng.uniform(2, 5)); c.stroke()
        # nắng cửa sổ hắt trên bàn
        for i in range(4):
            x = 60 + i * 95; c.move_to(x, 1360); c.line_to(x + 70, 1360); c.line_to(x + 150, 1680); c.line_to(x + 60, 1680); c.close_path()
            c.set_source_rgba(1, 0.88, 0.55, 0.22); c.fill()
        c.rectangle(-170, 1685, 1420, 44); c.set_source_rgba(*rgb('#8a4f22')); c.fill()
        c.rectangle(-170, 1685, 1420, 6); c.set_source_rgba(*rgb('#e0a662')); c.fill()
        c.rectangle(-170, 1729, 1420, H - 1729); g = cairo.LinearGradient(0, 1729, 0, H)
        g.add_color_stop_rgba(0, *rgb('#3d2413')); g.add_color_stop_rgba(1, *rgb('#6b4124')); c.set_source(g); c.fill()
        for x in range(-160, 1250, 235):
            c.rectangle(x, 1765, 205, 200); c.set_source_rgba(0.55, 0.34, 0.18, 0.6); c.fill()

    def _truoc(c):
        """Tiền cảnh nhoè: chén, đũa góc trái; ớt, lá góc phải."""
        c.move_to(-160, 1700); c.curve_to(-150, 1900, 170, 1900, 185, 1700); c.close_path(); c.set_source_rgba(*rgb('#f0ece0')); c.fill()
        c.move_to(-150, 1745); c.curve_to(-60, 1770, 80, 1770, 172, 1745); c.set_source_rgba(*rgb('#3b6fb6')); c.set_line_width(14); c.stroke()
        for d in (0, 34):
            c.move_to(20 + d, 1705); c.line_to(235 + d, 1652 + d * 0.4); c.set_source_rgba(*rgb('#7a3f1c')); c.set_line_width(15); c.stroke()
        for x, y, a in ((1010, 1790, -0.3), (1100, 1740, -0.7)):
            c.save(); c.translate(x, y); c.rotate(a); c.move_to(-90, 0); c.curve_to(-60, -45, 60, -40, 100, 10); c.curve_to(50, 30, -50, 45, -90, 0)
            c.set_source_rgba(*rgb('#d2342a')); c.fill(); c.move_to(-90, 0); c.line_to(-130, -22); c.set_source_rgba(*rgb('#4c8a35')); c.set_line_width(13); c.stroke(); c.restore()

    def _vuon(c):
        """Vườn cau, chuối ngoài cửa sổ."""
        c.rectangle(-170, 660, 1420, 300); c.set_source_rgba(*rgb('#9cc46a')); c.fill()
        c.save(); c.scale(0.6, 0.6); N.hang_cay(c, -280, 1100, 1130, random.Random(3), cao=(260, 420)); c.restore()

    cu = AS.Lop.mau_suong; AS.Lop.mau_suong = AS._hex('#cfe3d6')          # sương xanh ngoài vườn, trả lại màu cũ sau khi dựng
    try:
        k = AS.Canh(AS.troi(mat_troi=SUN, chan_troi=900, bang_mau='trua', seed=4),
                    lop=[AS.Lop(_vuon, z=5, mo=2.0, chat_lieu=0.3), AS.Lop(_tuong, z=1.9, mo=1.6, suong=0.04, chat_lieu=0.7),
                         AS.Lop(_do_ban, z=1.2, mo=2.2, suong=0.0, chat_lieu=0.3), AS.Lop(_ban, z=1.0, mo=0, chat_lieu=0.8)],
                    truoc=[AS.Lop(_truoc, z=0.62)], chan_troi=900, mat_troi=SUN, nuoc=False, hao_quang=0.22, bao_hoa=1.12, toi_vien=0.3)
    finally:
        AS.Lop.mau_suong = cu
    return k


THONG_TIN['bep'] = dict(chan_troi=900, mat_troi=(200, 560), huong_nang=(-0.55, -0.8), ban_y=(1355, 1685), chan_nv=1566, noi=(610, 1562, 1.0),
                        ghi_chu='gian bếp sáng: tường xanh, gạch men, cửa sổ nắng bên trái, kệ hũ bên phải; mặt bàn gỗ y 1355–1685, chân nhân vật '
                                'y≈1566; nồi cơm điện đặt (610, 1562) bằng dao_cu.noi_sau / noi_truoc / nap; máy quay đừng lia quá x -155..1238')
_DUNG['bep'] = _bep
