"""Tập 5 – Noel miền Tây không có tuyết (Mùa lễ). Hạt Gạo chờ tuyết; chỉ có nắng, đá bào thì tan; cuối cùng bông gòn bay như tuyết.
Bối cảnh mới: BC.lay('san_vuon' | 'san_vuon_chieu'). Nhạc 120 BPM (--seed 5), cảnh 4/4/6/4/6/6 giây."""
import math
from core import *
from fx import *
from dao_cu import bong, bong_gon_bay, trai_gon, gon_trai, thiep_noel, ly_da_bao, day_den, vet_toc, hat_mua, sun_face, chop
from ep01_hatnep import nep
import boi_canh as BC

GY, NY, SY = 1390, 1400, 1410                   # tâm Hạt Gạo đứng / Hạt Nếp / Hạt Gạo ngồi (chân ≈ 1560)
M = ((560, 1350), (540, 1200), 1.3)              # máy trung cảnh chuẩn (không hở đáy khi zoom ≥ 1,27)
P = gon_trai(*BC.THONG_TIN['san_vuon']['gon'])
CHU = dict(col='#ffffff', stroke='#6b3410')
HN = BC.THONG_TIN['san_vuon']['huong_nang']; HC = BC.THONG_TIN['san_vuon_chieu']['huong_nang']


def trai(t, tb=None):
    def f(c):
        for i, (x, y) in enumerate(P):
            n = 0.0 if tb is None else ease((t - tb - 0.06 * (i % 5)) / 0.25)
            trai_gon(c, x, y, 64, nut=n, lac=0.06 * math.sin(t * 2 + i) + (0.25 * math.sin(t * 9) * max(0, 1 - abs(t - 2.6) * 2) if tb else 0))
    return f


def bung(c, t, tb):
    """Bông gòn bung từ trái rồi bay toả xuống."""
    x_ = t - tb
    if x_ < 0:
        return
    for i, (x, y) in enumerate(P):
        for k in range(3):
            a = i * 2.1 + k * 2.4; v = 160 + 60 * k
            px = x + math.cos(a) * v * (1 - math.exp(-x_ * 2)) + 30 * math.sin(x_ * 2 + i + k)
            bong(c, px, y + 60 + 70 * x_ + math.sin(a) * 40 * min(1, x_ * 2), 26 + 8 * k)


def hai_ban(c, t, gx=400, nx=720, nhay=True, cao=120):
    """Hạt Gạo và Hạt Nếp nhảy múa vui (cảnh 1 và 6); nón Hạt Gạo dính bông trắng."""
    h1 = hop(t + 0.15, 0.6) * cao if nhay else 0; h2 = hop(t + 0.45, 0.6) * 100 if nhay else 0
    grain(c, gx, GY - h1, 230, star=True, smile=1.0, mouth='cuoi_to', arm_up=0.9 + 0.1 * math.sin(t * 14), squash=squash_from_hop(t + 0.15, 0.6))
    bong(c, gx + 4, GY - h1 - 212, 24)
    nep(c, nx, NY - h2, 215, eyes=-1, smile=1.0, arm_up=0.9, wave=t * 11, squash=squash_from_hop(t + 0.45, 0.6), rot=0.15 * math.sin(t * 5))


def scene1(c, t, dur=4.0):
    tl = t if t < 2.4 else 2.4 - (t - 2.4) * 1.6       # 2,4 s: TUA LẠI – mọi chuyển động chạy ngược

    def truoc(c):
        hai_ban(c, tl)
        bong_gon_bay(c, tl + 8, -100, 1180, 150, 1900, n=40, seed=5, toc=150, r=(26, 52))

    def chu(c):
        caption_pop(c, 'Noel miền Tây…\ncó tuyết thiệt hả?!', t, -0.3, 2.2, y=420, size=54)
        pop_text(c, 'TUYẾT!!!', 540, 780, t, -0.3, hold=1.9, size=100, bg='#8fd3ff', rot=0.06, **CHU)
        if t >= 2.4:
            c.set_source_rgba(0.15, 0.1, 0.25, 0.18); c.paint()
        caption_pop(c, 'Khoan! Tua lại\nsáng hôm đó…', t, 2.5, 3.8, y=420, size=54)
        pop_text(c, 'TUA LẠI', 540, 820, t, 2.5, hold=1.1, size=96, bg='#ffd84a', rot=-0.06, **CHU)
        chop(c, t, 2.4, 0.9); dip(c, t, dur, fin=0.0, fout=0.22, col='#ffffff')

    cam = BC.may(t, [(0, *M[:2], 1.35)], rung=BC.rung(t, -0.1, 14, 0.5))
    return BC.lay('san_vuon_chieu').ve(t, ve_truoc=truoc, ve_chu=chu, ve_xa=[(1.15, trai(t, -9))], huong_nang=HC, co_nv=1.4,
                                       bong=[(400, 1562, 105, 15, 0.4), (720, 1562, 105, 15, 0.4)], **cam)


def scene2(c, t, dur=4.0):
    j = BC.nhay(t, 1.75, cao=160)
    nx = lerp(1180, 760, ease((t - 2.3) / 0.5))

    def truoc(c):
        if t < 2.0:
            s = max(0.3, back(t / 0.35, 2.2))
            thiep_noel(c, 600, 1300, 250 * s, rot=-0.1 + 0.03 * math.sin(t * 4), t=t)
        else:
            x_ = t - 2.0; thiep_noel(c, 600 + 200 * x_, 1300 - 500 * x_ + 900 * x_ * x_, 220, rot=-0.1 + 3 * x_, t=t)
        grain(c, 380, GY + j['dy'], 230, star=0.35 < t < 1.75, mouth='o' if t < 1.75 else 'cuoi_to', smile=1.0, brows='up',
              arm_up=0.35 if t < 1.75 else 0.95, squash=j['squash'], non_dy=j['non_dy'], look=0.6 if t < 1.75 else 0)
        nep(c, nx, NY + 6 * math.sin(t * 9), 215, eyes=1, smile=0.15, arm_up=0.1, look=-0.8, rot=0.06 * math.sin(t * 6))
        if j['dat']:
            dust(c, 380, 1560, t, 2.6, dur=0.6)

    def chu(c):
        caption_pop(c, 'Thiệp Noel có tuyết trắng…\nđẹp quá trời!', t, 0.05, 1.65, y=420, size=54)
        caption_pop(c, 'Hạt Gạo quyết chờ\ntuyết rơi ở miền Tây!', t, 1.95, 3.85, y=420, size=54)
        pop_text(c, 'QUYẾT RỒI!', 660, 720, t, 2.0, hold=1.0, size=58, bg='#ffd84a', rot=-0.05, **CHU)
        pop_text(c, '?', 770, 960, t, 3.0, hold=0.8, size=110, bg='#8fd3ff', rot=0.1, **CHU)
        dip(c, t, dur, fin=0.0, fout=0.22, col='#ffffff')

    cam = BC.may(t, [(0, (490, 1330), (540, 1200), 1.6), (1.7, (490, 1330), (540, 1200), 1.6), (2.3, (580, 1350), (540, 1200), 1.3)],
                 rung=BC.rung(t, 2.6, 10))
    return BC.lay('san_vuon').ve(t, ve_truoc=truoc, ve_chu=chu, ve_xa=[(1.15, trai(t))], huong_nang=HN, co_nv=1.4,
                                 bong=[(380, 1562, 105, 15, 0.4), (nx, 1562, 100, 15, 0.4)], **cam)


def scene3(c, t, dur=6.0):
    tan = ease((t - 4.0) / 1.2)                          # "tan chảy" vì nóng

    def mat_troi(c):
        sun_face(c, 700, 300, 100 + 10 * math.sin(t * 7), t)

    def truoc(c):
        grain(c, 400, SY + 30 * tan, 230, legs_sit=True, squash=1 - 0.2 * tan + 0.02 * math.sin(t * 3), mouth='wavy' if t > 2 else None,
              smile=0.3, brows='worried' if t > 2 else None, eyes=1 if t < 4 else 0.45, hat_tilt=-0.15)
        nep(c, 700, NY + 12 + 20 * tan, 215, eyes=0.45 if t > 3 else 1, smile=0.2, sweat=t > 2.5, squash=1 - 0.15 * tan, arm_up=0.6 * abs(math.sin(t * 6)))
        if t > 2.5:
            mo_hoi(c, 300, SY - 170, 18); mo_hoi(c, 505, SY - 140 + 10 * (t % 0.7), 15)

    def chu(c):
        caption_pop(c, 'Chờ hoài… chờ hoài…\nchỉ có nắng chang chang!', t, 0.05, 5.75, y=600, size=54)
        pop_text(c, 'NÓNG QUÁ!', 380, 1040, t, 2.75, hold=1.3, size=80, bg='#ff8a3d', rot=-0.06, **CHU)
        dip(c, t, dur, fin=0.0, fout=0.22, col='#ffffff')

    cam = BC.may(t, [(0, *M), (1.6, *M), (2.4, (560, 1300), (540, 1300), 1.15), (3.9, (560, 1300), (540, 1300), 1.15),
                     (4.6, (550, 1360), (540, 1200), 1.45)], rung=BC.rung(t, 4.25, 8, 0.8))
    return BC.lay('san_vuon').ve(t, ve_truoc=truoc, ve_chu=chu, ve_xa=[(6.0, mat_troi), (1.15, trai(t))], huong_nang=HN, co_nv=1.4,
                                 bong=[(400, 1562, 110, 15, 0.45), (700, 1562, 105, 15, 0.45)], **cam)


def scene4(c, t, dur=4.0):
    nx = lerp(1200, 700, ease(t / 0.6)); uot = t > 2.25

    def truoc(c):
        if t < 0.6:
            vet_toc(c, nx + 100, 1330, math.pi, n=5, length=220, spread=160, t=t)
        if t < 1.25:
            ly_da_bao(c, nx - 110 if t < 0.9 else lerp(nx - 110, 480, ease((t - 0.9) / 0.3)), 1420, 120, nghieng=-0.2)
        nep(c, nx, NY + 8 * math.sin(t * 12), 215, eyes=-1 if uot else 1, smile=1.0, arm_up=0.5 if t < 0.9 else (0.9 if uot else 0.2),
            wave=t * 12 if uot else 0)
        h = hop(t, 0.5) * 60 if t < 1.0 else 0
        grain(c, 400, GY - h + (14 if uot else 0), 230, arm_up=1.0 if 1.0 < t < 2.25 else 0.4, smile=1.0, eyes=-1 if t < 1.25 else 1,
              mouth='cuoi_to' if t < 2.25 else 'wavy', brows='worried' if uot else 'up', squash=0.88 if uot else squash_from_hop(t, 0.5),
              kieu_mat='tron' if 2.0 < t < 2.6 else None, hat_tilt=0.25 if uot else 0)
        x_ = t - 1.25
        if 0 <= x_ < 0.75:                                # đá bào bay lên rồi tan
            for i in range(14):
                a = -math.pi / 2 + (i - 6.5) * 0.12; v = 900 + 60 * (i % 4)
                px = 450 + math.cos(a) * v * x_; py = 1200 + math.sin(a) * v * x_ + 900 * x_ * x_
                s_ = 24 * (1 - ease((x_ - 0.45) / 0.3))
                c.rectangle(px - s_, py - s_, 2 * s_, 2 * s_); c.set_source_rgba(0.92, 0.97, 1, 0.95); c.fill_preserve()
                c.set_source_rgba(0.35, 0.6, 0.85, 0.9); c.set_line_width(4); c.stroke()
        if 1.85 < t < 2.4:
            hat_mua(c, t, 280, 530, 700, 1300, n=18, seed=4, toc=1600, a=0.8)
        if uot:
            for k in range(4):
                mo_hoi(c, 320 + 52 * k, GY - 70 + ((t * 90 + k * 37) % 130), 13)
            ellipse(c, 400, 1568, 170, 20); c.set_source_rgba(0.55, 0.78, 0.95, 0.55); c.fill()
            dust(c, 400, 1540, t, 2.25, dur=0.6, n=8, col=(0.75, 0.9, 1.0))

    def chu(c):
        caption_pop(c, 'Tung đá bào lên…\nlàm tuyết nhân tạo!', t, 0.05, 1.75, y=420, size=54)
        caption_pop(c, '…tan thành nước\nhết trơn!', t, 2.05, 3.85, y=420, size=54)
        pop_text(c, 'ƯỚT NHẸP!', 540, 860, t, 2.25, hold=1.3, size=90, bg='#8fd3ff', rot=0.06, **CHU)
        dip(c, t, dur, fin=0.0, fout=0.22, col='#ffffff')

    cam = BC.may(t, [(0, *M), (1.2, *M), (1.6, (500, 1150), (540, 1250), 1.05), (2.2, (480, 1360), (540, 1200), 1.35)],
                 rung=BC.rung(t, 2.32, 12))
    return BC.lay('san_vuon').ve(t, ve_truoc=truoc, ve_chu=chu, ve_xa=[(1.15, trai(t))], huong_nang=HN, co_nv=1.4,
                                 bong=[(400, 1562, 105, 15, 0.4), (nx, 1562, 100, 15, 0.4)], **cam)


def scene5(c, t, dur=6.0):
    nhin = t > 3.3

    def xa(c):
        bung(c, t, 3.0)

    def truoc(c):
        if 2.2 < t < 3.2:
            vet_toc(c, 700, 1250, math.pi, n=6, length=260, spread=500, t=t, a=0.6)
        grain(c, 580, SY, 230, legs_sit=True, eyes=1, star=t > 4.2,
              smile=0.15 if not nhin else 1.0, mouth='o' if 3.3 < t < 4.2 else ('cuoi_to' if t > 4.2 else 'wavy'), arm_up=0.9 if t > 4.4 else 0.0,
              brows='worried' if t < 3.3 else 'up', squash=1 + 0.02 * math.sin(t * 2.5), hat_tilt=-0.2 * ease((t - 3.3) / 0.3))
        nep(c, 300, NY + 10, 215, eyes=0.1 if t < 3.4 else 1, smile=0.3 if t < 3.4 else 1.0, arm_up=0.8 if t > 4.4 else 0)
        if t < 3.4:
            zzz(c, 350, NY - 190, t); vet_toc(c, 1000, 900, math.pi, n=3, length=120, spread=300, t=t, a=0.25) if t < 2.2 else None
        if t > 3.6:
            bong_gon_bay(c, t, -100, 1180, 100, 1900, n=int(min(34, (t - 3.6) * 22)), seed=8, toc=130, r=(24, 48))

    def chu(c):
        caption_pop(c, 'Chiều rồi…\nvẫn chẳng có tuyết…', t, 0.05, 2.15, y=420, size=54)
        caption_pop(c, 'Gió chiều thổi… trái gòn\nnứt bung bông trắng!', t, 2.45, 5.85, y=420, size=52)
        pop_text(c, 'BỤP!', 330, 820, t, 3.0, hold=0.9, size=100, bg='#ffd84a', rot=-0.08, **CHU)
        pop_text(c, 'TUYẾT?!', 540, 770, t, 4.5, hold=1.2, size=96, bg='#8fd3ff', rot=0.06, **CHU)
        dip(c, t, dur, fin=0.0, fout=0.22, col='#ffffff')

    cam = BC.may(t, [(0, (450, 1350), (540, 1200), 1.3), (2.2, (450, 1350), (540, 1200), 1.3), (2.9, (700, 1080), (580, 1200), 1.0),
                     (3.9, (700, 1080), (580, 1200), 1.0), (4.5, (580, 1360), (540, 1200), 1.5)], rung=BC.rung(t, 3.0, 10))
    return BC.lay('san_vuon_chieu').ve(t, ve_truoc=truoc, ve_chu=chu, ve_xa=[(1.15, trai(t, 3.0)), (1.15, xa)], huong_nang=HC, co_nv=1.4,
                                       bong=[(580, 1570, 120, 15, 0.4), (300, 1562, 105, 15, 0.4)], **cam)


def scene6(c, t, dur=6.0):
    def den(c):
        day_den(c, -170, 560, 1150, t, vong=30, so=12)

    def truoc(c):
        hai_ban(c, t, cao=80 if t < 2.4 else 120)
        bong_gon_bay(c, t + 3, -100, 1180, 150, 1900, n=40, seed=5, toc=150, r=(26, 52))

    def chu(c):
        caption_pop(c, 'Tuyết miền Tây là…\nbông gòn nè!', t, 0.05, 2.75, y=380, size=54)
        caption_pop(c, 'Noel chỗ bạn có lạnh không?\nBình luận nhé!\nTheo dõi để xem tập sau!', t, 3.0, 5.85, y=430, size=48)
        pop_text(c, 'NOEL VUI VẺ!', 670, 715, t, 0.5, hold=1.7, size=48, bg='#ff6b6b', rot=-0.05, **CHU)
        confetti(c, t, 0.5, cx=540, cy=950, n=50, seed=5)
        dip(c, t, dur, fin=0.0, fout=0.25, col='#ffffff')

    cam = BC.may(t, [(0, *M[:2], 1.4), (3.0, *M)], rung=BC.rung(t, 0.5, 10))
    return BC.lay('san_vuon_chieu').ve(t, ve_truoc=truoc, ve_chu=chu, ve_xa=[(1.6, den), (1.15, trai(t, -9))], huong_nang=HC, co_nv=1.4,
                                       bong=[(400, 1562, 105, 15, 0.4), (720, 1562, 105, 15, 0.4)], **cam)


SCENES = [(scene1, 4.0), (scene2, 4.0), (scene3, 6.0), (scene4, 4.0), (scene5, 6.0), (scene6, 6.0)]
MOOD = 'vui'
# lưới nửa phách 0,25 s (120 BPM); va chạm +2 khung (0,067 s). Cảnh bắt đầu: 0 · 4 · 8 · 14 · 18 · 24
SFX = [(0.0, 'whoosh'), (0.0, 'pop'), (0.5, 'cheer', 0.6), (2.5, 'slide'), (2.5, 'pop', 0.7),
       (4.0, 'whoosh', 0.6), (4.25, 'plink'), (6.0, 'pop'), (6.667, 'thud', 0.7), (7.0, 'plink'),
       (8.0, 'whoosh', 0.5), (10.75, 'sizzle', 0.7), (10.75, 'pop'), (12.25, 'slide', 0.7), (12.25, 'pop', 0.6),
       (14.0, 'whoosh'), (14.0, 'pop', 0.6), (15.25, 'whoosh'), (16.25, 'plink'), (16.317, 'thud', 0.7), (16.25, 'pop', 0.7),
       (20.25, 'whoosh'), (21.067, 'crack'), (21.067, 'pop'), (21.067, 'thud'), (22.5, 'ding'), (22.5, 'pop', 0.7),
       (24.0, 'whoosh', 0.6), (24.5, 'fanfare', 0.7), (24.5, 'pop'), (24.5, 'cheer', 0.6), (27.0, 'pop', 0.6), (29.5, 'ding', 0.7)]
