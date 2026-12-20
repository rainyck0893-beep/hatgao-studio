"""Tập 6 – Hạt Gạo và chú Trâu (Duet 20/12). Gag: cưỡi trâu như anh hùng → trâu nằm đằm bùn → thành 'gạo lứt'."""
import math
from core import ease, lerp
from fx import pop_text, caption_pop, mo_hoi
from dao_cu import trau, vung_bun
from nang_cap import gao2, nep2, bot, hau_ky, ve_chu_len, _el
import boi_canh as BC
import cairocffi as cairo

HN = BC.THONG_TIN['ruong_lua']['huong_nang']
TX, TY, TS = 880, 1575, 140          # trâu: điểm đất, nửa dài thân
BX, BY = 860, 1580                   # vũng bùn
SIT = TY - 172 * TS / 100 - 44       # tâm Hạt Gạo khi ngồi trên lưng
MOC = [(0, (300, 1400), (540, 1150), 2.2), (1.4, (560, 1390), (540, 1150), 1.25), (2.6, (560, 1390), (540, 1150), 1.25),
       (3.5, (820, 1300), (540, 1120), 1.6), (6.0, (820, 1300), (540, 1120), 1.75), (7.55, (800, 1300), (540, 1120), 1.7),
       (7.7, (870, 1290), (540, 980), 2.7), (8.15, (870, 1290), (540, 980), 2.7), (8.45, (800, 1430), (540, 1150), 1.3),
       (9.4, (800, 1430), (540, 1150), 1.3), (10.1, (590, 1430), (540, 1150), 1.3), (12.6, (590, 1430), (540, 1150), 1.3),
       (14.4, (480, 1490), (540, 1050), 2.2)]


def tt(t):
    """Trạng thái mọi nhân vật ở giây t của cảnh chính."""
    g = dict(x=250, y=1441, rot=0, sq=1, bc='vui', look=(1, 0), tt_=(0, 0), tp=(0, 0), chan='dung', ndy=0, bun=0, mh=0)
    b = dict(nam=0, lan=0, bc='ngai', quay=0, bun=0)
    if t < 2.5:
        g.update(x=lerp(250, 430, ease(t / 2.5)), y=1441 - 9 * abs(math.sin(t * 7)), bc='vui' if t < 1.2 else 'thich',
                 tt_=(0.25 * math.sin(t * 7), 0), tp=(-0.25 * math.sin(t * 7), 0))
    elif t < 3.7:
        j = BC.nhay(t, 2.5, cao=260); p = ease(min(1, max(0, (t - 2.75) / 0.6)))
        g.update(x=lerp(430, 870, p), y=lerp(1441, SIT, p) + j['dy'], sq=j['squash'], ndy=j['non_dy'], bc='thich',
                 chan='bay' if j['bay'] else ('cuoi' if p > 0.9 else 'dung'), tt_=(0.8, 0), tp=(0.8, 0))
    elif t < 8.2:
        g.update(x=870, y=SIT, chan='cuoi', look=(-1, 0.3))
        if t < 4.6:
            g.update(bc='tu_hao', tp=(1.05, 0), tt_=(-1, 0))
        elif t < 5.4:
            g.update(bc='vui', tt_=(0.6, 0), y=SIT - 8 * abs(math.sin(t * 9)))
        elif t < 7.0:
            g.update(bc='ngai', y=SIT - 5 * abs(math.sin(t * 12)) * (t > 6.2))
        else:
            g.update(bc='to_mo' if t < 7.62 else 'hoang', mh=2 if t > 7.62 else 0, look=(0, 0.6))
        if t > 7.0:
            b.update(nam=0.45 * ease(min(1, (t - 7.0) / 0.6)))
            g['y'] = SIT + 62 * TS / 100 * b['nam']
    else:
        if t < 8.75:      # bị hất văng lên rồi rơi vào bùn
            p = (t - 8.2) / 0.55
            g.update(x=lerp(870, 510, p), y=lerp(SIT + 40, 1545, p) - 330 * math.sin(math.pi * p), rot=-6 * p,
                     bc='hoang', chan='bay', ndy=-40 * math.sin(math.pi * p))
        elif t < 9.3:
            p = ease((t - 8.75) / 0.55); g.update(x=510, y=lerp(1640, 1540, p), bc='nham', bun=1)
        else:
            g.update(x=510, y=1540 + 3 * math.sin(t * 3), bun=1, look=(-1, 0),
                     bc='ngai' if t < 10.6 else ('nham' if t < 11.8 else ('cuoi' if t < 13.4 else 'to_mo')))
            if t > 13.4:
                g.update(look=(0, 0), tp=(0.9 + 0.15 * math.sin(t * 10), 0))
        b.update(nam=lerp(0.45, 1.0, ease(min(1, (t - 8.2) / 0.25))), lan=-0.12 * ease(min(1, (t - 8.2) / 0.25)) + 0.05 * math.sin(t * 4) * (t > 8.6),
                 bc='thich' if t < 8.6 else 'cuoi' if t < 12.8 else 'vui', bun=min(1, (t - 8.3) * 4))
    if 6.0 < t < 8.2:
        b.update(quay=ease(min(1, (t - 6.0) / 0.6)), bc='thich')
    nep = None
    if t > 9.4:
        nx = lerp(150, 330, ease(min(1, (t - 9.4) / 0.7)))
        nep = dict(x=nx, y=1450 - 8 * abs(math.sin(t * 7)) * (t < 10.1) - 10 * abs(math.sin(t * 14)) * (10.3 < t < 12.2),
                   bc='to_mo' if t < 10.2 else ('cuoi' if t < 12.2 else 'vui'))
    return g, b, nep


def proj(cam, x, y):
    Z, (cx, cy) = cam['zoom'], cam['tam_zoom']
    return (x - cam['may_x'] - cx) * Z + cx + cam['rung'][0], (y - cy) * Z + cy + cam['rung'][1]


def ve_canh(t, T, chu, bc=None):
    g, b, nep = tt(t)
    if bc:
        g.update(bc=bc, mh=2)
    cam = BC.may(t, MOC, rung=BC.rung(t, 8.42, 18) if t > 8 else BC.rung(t, 3.37, 9))
    chop = 1.0 if (t % 3.1) < 0.12 else 0.0

    def nv(c):
        vung_bun(c, BX, BY, 330, 62, t)
        trau(c, TX, TY, TS, t, b['nam'], b['lan'], b['bc'], chop if b['bc'] == 'ngai' else 0, b['quay'], bun=b['bun'])
        if nep:
            nep2(c, nep['x'], nep['y'], 100, nep['bc'], (1, 0), chop, tay_p=(0.9, 0) if nep['bc'] == 'cuoi' else (0, 0), t=T)
        if g['bun'] < 0.5:
            gao2(c, g['x'], g['y'], 110, g['bc'], g['look'], chop, g['tt_'], g['tp'], g['chan'], g['sq'], g['rot'], g['ndy'], t=T, mo_hoi=g['mh'])
        vung_bun(c, BX, BY, 330, 62, t, truoc=True)
        if g['bun'] >= 0.5:      # Hạt Gạo lấm bùn đứng trong vũng: vẽ sau mép bùn, rồi phủ lại mép
            gao2(c, g['x'], g['y'], 110, g['bc'], g['look'], chop, g['tt_'], g['tp'], g['chan'], rot=g['rot'], t=T, bun=1)
            c.save(); c.rectangle(0, 1588, 1080, 200); c.clip(); vung_bun(c, BX, BY, 330, 62, t, truoc=True); c.restore()
        bot(c, BX - 40, BY, t, 8.4, n=90, luc=1.9, seed=6, mau=(0.5, 0.35, 0.2))
        bot(c, 510, 1585, t, 8.75, n=30, luc=1.0, seed=3, mau=(0.5, 0.35, 0.2))
    bong = [(g['x'], 1522, 42, 10, 0.4)] if t < 2.8 else []
    if nep:
        bong.append((nep['x'], 1522, 40, 10, 0.4))
    img = BC.lay('ruong_lua').ve(T, ve_nhan_vat=nv, bong=bong, huong_nang=HN, co_nv=1.4, **cam)
    ze = 1 + (cam['zoom'] - 1) * 0.3
    mt = (ze * (820 - 540) + 540, ze * (470 - 960) + 960 + cam['rung'][1] * 0.3)
    img = hau_ky(img, mt, T)
    return ve_chu_len(img, lambda c: chu(c, t, g, nep, cam))


def bong_thoai(c, text, x, y, dx, dy):
    """Bong bóng thoại 2 dòng, đuôi chỉ về (dx, dy)."""
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(52)
    ls = text.split('\n'); w = max(c.text_extents(l)[4] for l in ls) + 70; h = 66 * len(ls) + 40
    c.move_to(x - 40, y + h / 2 - 6); c.line_to(dx, dy); c.line_to(x + 30, y + h / 2 - 6); c.close_path()
    c.set_source_rgba(1, 0.99, 0.95, 1); c.fill()
    from core import rrect, ghi_hop_chu
    rrect(c, x - w / 2, y - h / 2, w, h, 34); c.set_source_rgba(1, 0.99, 0.95, 1); c.fill_preserve()
    c.set_source_rgba(0.42, 0.2, 0.06, 1); c.set_line_width(5); c.stroke()
    ghi_hop_chu(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, text, '#4a2f17', '#fffcf2', 'bong_thoai')
    for i, l in enumerate(ls):
        c.move_to(x - c.text_extents(l)[4] / 2, y - h / 2 + 72 + i * 66); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.show_text(l)


def chu_chinh(c, t, g, nep, cam):
    caption_pop(c, 'Hạt Gạo muốn cưỡi trâu\nnhư anh hùng!', t, 0.3, 2.3)
    pop_text(c, 'LÊN NÀO!', 300, 600, t, 2.55, 0.8, 88, stroke='#6b3410', bg='#ffd35a')
    pop_text(c, 'ĐI NÀO!', 330, 700, t, 4.0, 1.0, 92, stroke='#6b3410', bg='#ff9f43')
    pop_text(c, 'Ơ…?', 300, 720, t, 7.05, 0.5, 90, stroke='#6b3410', bg='#9ad0ff')
    pop_text(c, 'BÕM!', 560, 640, t, 8.42, 0.9, 120, stroke='#6b3410', bg='#c58b4e')
    if nep and 10.3 < t < 12.4:
        hx, hy = proj(cam, nep['x'] + 20, nep['y'] - 60)
        bong_thoai(c, 'Thành gạo lứt\nrồi kìa!', 450, 820, hx, hy)
    caption_pop(c, 'Bạn từng cưỡi trâu chưa?\nTheo dõi để xem tập sau!', t, 13.0, 15.3)


def scene_mo(c, t, dur):      # 1 s chớp trước cú hoảng rồi TUA LẠI
    def chu(c, tt_, g, nep, cam):
        pop_text(c, 'HẢ?!', 330, 640, t, 0.0, 0.45, 110, stroke='#6b3410', bg='#ff6b6b')
        if t > 0.5:
            pop_text(c, 'TUA LẠI…', 540, 600, t, 0.5, 0.6, 96, stroke='#2c3e50', bg='#dfe6e9')
            c.set_source_rgba(1, 1, 1, 0.25)
            for i in range(9):
                yy = (i * 230 + t * 2600) % 1920; c.rectangle(0, yy, 1080, 6); c.fill()
    global MOC
    goc = MOC; MOC = [(0, (500, 1480), (540, 1020), 2.3 - 0.2 * t)]
    try:
        img = ve_canh(9.3 + 0.1 * t, t, chu, 'hoang')
    finally:
        MOC = goc
    return img


def scene_chinh(c, t, dur):
    return ve_canh(t, 1.0 + t, chu_chinh)


SCENES = [(scene_mo, 1.0), (scene_chinh, 15.5)]
MOOD = 'vui'
# âm thanh lớp (giây toàn video = giây cảnh chính + 1)
SU_KIEN = [(0.08, 'hoang@gao'), (0.55, 'vut', 0.8), (1.75, 'go', 0.4), (2.25, 'go', 0.4), (2.75, 'go', 0.4), (3.0, 'go', 0.4),
           (3.55, 'pop', 0.7), (3.75, 'vut'), (4.42, 'bom', 0.6), (4.7, 'hihi@gao'), (5.0, 'pop', 0.8), (5.1, 'hayza@gao'),
           (6.6, 'oa@caphe', 0.8), (7.45, 'go', 0.5), (8.05, 'e@gao'), (8.7, 'hoang@gao'), (9.47, 'bom', 1.0),
           (9.82, 'bom', 0.7), (10.45, 'oa@caphe', 0.7), (11.2, 'haha@nep'), (12.0, 'hihi@nep'), (12.9, 'hayza@gao'),
           (13.4, 'oa@caphe', 0.6), (13.9, 'ting', 0.6)]
NHAC_CHU_DE = [(0.0, 'nhan'), (1.0, 'chu_ky'), (2.9, 'nen', 8.0), (8.0, 'chu_ky_cat'), (9.2, 'truot', 9.5), (14.1, 'ket')]
NHAC, NEN, LANG, NEN_KIEU = 0.55, 0.7, [], 'dong_que'
