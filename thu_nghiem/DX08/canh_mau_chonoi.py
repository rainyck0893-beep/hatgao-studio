"""ĐX08 – cảnh mẫu 5 giây: chợ nổi lúc bình minh, Hạt Gạo chèo xuồng, Hạt Nếp trên ghe hàng
cạnh cây bẹo. Dùng đủ bộ ánh sáng + nền chi tiết + biểu cảm mới. Chạy từ thư mục engine:
    cd skill/kenh-zza-shorts/engine && python3 make.py ../../../thu_nghiem/DX08/canh_mau_chonoi out.mp4
(make.py nạp module theo tên, nên chép file này vào engine hoặc thêm đường dẫn vào sys.path.)"""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'skill', 'kenh-zza-shorts', 'engine'))
from core import *
from fx import *
import anh_sang as AS
import nen_chi_tiet as N
from ep01_hatnep import nep

CT = 860                 # chân trời
SUN = (790, 640)
GHE_Y = 1200             # mạn ghe hàng lớn


def _bo_xa(c):
    rng = random.Random(11)
    c.save(); c.scale(0.5, 0.5)
    N.hang_cay(c, -380, 2500, CT * 2 - 40, rng, cao=(200, 320))
    N.hang_nha(c, -360, 2480, CT * 2, rng, cao=(120, 200))
    c.restore()


def _bo_trung(c):
    rng = random.Random(14)
    c.save(); c.scale(0.8, 0.8)
    N.hang_cay(c, -260, 330, 1215, rng, cao=(220, 320))
    N.hang_nha(c, -250, 300, 1240, rng, cao=(170, 240))
    c.restore()


def _luc_binh_giua(c):
    rng = random.Random(33)
    for x, y, sz in ((560, 1720, 120), (1010, 1650, 90)):
        N.luc_binh(c, x, y, sz, rng)


def _ghe_xa(c):
    rng = random.Random(5)
    for x, s in ((40, 0.42), (520, 0.38), (1020, 0.44)):
        c.save(); c.translate(x, 975); c.scale(s, s); N.ghe_go(c, 0, 0, 760, 140, rng, mau='#6e4428'); c.restore()


def _ghe_giua(c):
    rng = random.Random(9)
    c.save(); c.translate(-40, 1085); c.scale(0.62, 0.62); N.ghe_go(c, 0, 0, 760, 150, rng, mau='#7d4b2b'); c.restore()


def _ghe_lon_sau(c):
    rng = random.Random(21)
    N.cay_beo(c, 620, GHE_Y + 10, 660, rng)
    N.ghe_go(c, 860, GHE_Y, 820, 170, rng, mau='#7a4a2a')


def _ghe_lon_truoc(c):
    rng = random.Random(21)
    N.ghe_go(c, 860, GHE_Y, 820, 170, rng, mau='#7a4a2a', mui=False, hang=False)


def _luc_binh_gan(c):
    rng = random.Random(31)
    for x, y, sz in ((900, 1830, 170), (80, 1880, 130), (620, 1905, 110)):
        N.luc_binh(c, x, y, sz, rng)


def _luc_binh_xa(c):
    rng = random.Random(32)
    for x, y, sz in ((160, 1240, 60), (520, 1330, 70), (1000, 1420, 60)):
        N.luc_binh(c, x, y, sz, rng, hoa=False)


CANH = None


def _canh():
    global CANH
    if CANH is None:
        CANH = AS.Canh(AS.troi(mat_troi=SUN, chan_troi=CT, seed=4),
                       lop=[AS.Lop(_bo_xa, z=6, mat_nuoc=CT, phan_chieu=0.55, chat_lieu=0.6),
                            AS.Lop(_ghe_xa, z=3.2, mat_nuoc=1000, chat_lieu=0.8),
                            AS.Lop(_bo_trung, z=2.4, mat_nuoc=992, chat_lieu=1.0),
                            AS.Lop(_ghe_giua, z=1.8, mat_nuoc=1150, chat_lieu=1.0),
                            AS.Lop(_luc_binh_xa, z=1.4),
                            AS.Lop(_ghe_lon_sau, z=1.05, mat_nuoc=GHE_Y + 165, mo=0, chat_lieu=1.0)],
                       truoc=[AS.Lop(_ghe_lon_truoc, z=1.0, mo=0, chat_lieu=1.0), AS.Lop(_luc_binh_giua, z=0.8), AS.Lop(_luc_binh_gan, z=0.55)],
                       chan_troi=CT, mat_troi=SUN)
    return CANH


def khach(c, x, y, s, chi=1.0, mau='#5d8a6a', huong=-1, kieu=0):
    """Khách đi chợ tí hon không mặt (đầu tròn, áo màu), tay chỉ về phía huong (-1 = trái)."""
    c.save(); c.translate(x, y); c.scale(s / 100, s / 100)
    rrect(c, -30, -10, 60, 70, 22); c.set_source_rgb(*rgb(mau)[:3]); c.fill_preserve()
    c.set_source_rgba(0.2, 0.15, 0.1, 0.8); c.set_line_width(3); c.stroke()
    ellipse(c, 0, -40, 28, 30); c.set_source_rgb(*rgb('#f0c9a0')[:3]); c.fill_preserve(); c.stroke()
    if kieu == 1:                             # nón lá
        c.move_to(0, -98); c.line_to(-46, -56); c.curve_to(-20, -50, 20, -50, 46, -56); c.close_path()
        c.set_source_rgb(*rgb('#e8c77a')[:3]); c.fill_preserve(); c.set_source_rgba(0.45, 0.3, 0.1, 0.9); c.set_line_width(2.5); c.stroke()
    elif kieu == 2:                           # tóc búi
        ellipse(c, 0, -58, 26, 14); c.set_source_rgb(0.15, 0.1, 0.08); c.fill(); ellipse(c, 14, -70, 10, 9); c.fill()
    elif kieu == 3:                           # mũ vải
        ellipse(c, 0, -60, 34, 9); c.set_source_rgb(*rgb('#7a8f5a')[:3]); c.fill(); ellipse(c, 0, -66, 22, 12); c.fill()
    for ex in (-9, 9):                       # mặt cười híp
        c.move_to(ex - 5, -42); c.curve_to(ex - 2, -48, ex + 2, -48, ex + 5, -42)
        c.set_source_rgba(0.25, 0.15, 0.1, 1); c.set_line_width(3); c.stroke()
    c.move_to(-9, -30); c.curve_to(-5, -20, 5, -20, 9, -30); c.close_path(); c.set_source_rgb(0.55, 0.2, 0.2); c.fill()
    for ex in (-17, 17):
        ellipse(c, ex, -32, 5, 3); c.set_source_rgba(1, 0.5, 0.55, 0.6); c.fill()
    ang = math.radians(lerp(40, -25, chi)); ax = huong * math.cos(ang); ay = math.sin(ang)
    c.move_to(huong * 22, 0); c.line_to(huong * 22 + ax * 52, ay * 52)
    c.set_source_rgba(0.2, 0.15, 0.1, 0.9); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    ellipse(c, huong * 22 + ax * 56, ay * 56, 7, 7); c.set_source_rgb(*rgb('#f0c9a0')[:3]); c.fill()
    c.restore()


def scene1(c, t, dur=5.0):
    canh = _canh()
    # ---- nhịp: chèo (0–2.2) · lấy đà (2.2–2.45) · bật (2.45–3.05) · tiếp đất (3.05–3.4) · hoảng (3.4–5)
    bob = 6 * math.sin(t * 3.1)
    gx = 270 + 26 * min(t, 2.2); base_y = 1500 + bob
    if t < 2.2:
        gy, sq, ve_hoang = base_y, 1.0, False
    elif t < 2.45:
        p = (t - 2.2) / 0.25; gy, sq, ve_hoang = base_y + 30 * ease(p), 1 - 0.3 * ease(p), False
    elif t < 3.05:
        p = (t - 2.45) / 0.6
        cao = math.sin(math.pi * min(1.0, p * 1.15)) if p < 0.43 else (1.0 if p < 0.57 else math.sin(math.pi * (0.5 + (p - 0.57) / 0.86)))
        gy = base_y - 220 * cao; sq = 1.2 - 0.2 * min(1, p * 2.2); ve_hoang = True
    elif t < 3.4:
        p = (t - 3.05) / 0.35; gy = base_y + 14 * math.sin(math.pi * p); sq = 1 - 0.2 * math.sin(math.pi * p) * (1 - p); ve_hoang = True
    else:
        gy, sq, ve_hoang = base_y, 1 + 0.03 * math.sin(t * 25) * max(0, 1 - (t - 3.4)), True
    lac = 0.0
    if t > 3.05:
        lac = 0.09 * math.sin((t - 3.05) * 13) * math.exp(-(t - 3.05) * 2.2)     # ghe chòng chành
    chi = ease((t - 1.5) / 0.5)
    cam = {}

    def nv(c):
        # khách trên ghe giữa (z≈1.8): bù thị sai để đi cùng ghe
        # 2 khách to trên ghe hàng, chỉ lệch nhịp
        for i, (x, y, mau) in enumerate(((700, 1150, '#d98a3a'), (1040, 1160, '#6a8fc4'))):
            ch = ease((t - 1.7 - 0.2 * i) / 0.3); lui = 0.3 * math.sin(math.pi * min(1, max(0, (t - 1.5 - 0.2 * i) / 0.25)))
            khach(c, x, y + 3 * math.sin(t * 3 + i), 120, chi=ch - lui, mau=mau, huong=-1, kieu=(1, 2)[i])
        # Hạt Nếp trên ghe hàng: chỉ tay về Hạt Gạo rồi cười ha hả
        nx, ny = 900, 1055 + 4 * math.sin(t * 2.3)
        cuoi = t > 2.9
        nep(c, nx, ny, 230, eyes=-1 if cuoi else 1, smile=1.0 if cuoi else 0.55,
            arm_up=0.5 * chi + (0.25 * math.sin(t * 14) if cuoi else 0), rot=(0.06 * math.sin(t * 10) if cuoi else -0.06 * chi))

    def khach_xa(c):
        for i, (x, y, mau, s_) in enumerate(((150, 1035, '#5d8a6a', 74), (218, 1048, '#c4664f', 62), (285, 1030, '#4f6f9a', 80))):
            ch = ease((t - 1.45 - 0.12 * i) / 0.35); lui = 0.25 * math.sin(math.pi * min(1, max(0, (t - 1.3 - 0.12 * i) / 0.3)))
            khach(c, x, y + 2 * math.sin(t * 4 + i), s_, chi=ch - lui + 0.08 * math.sin(t * 6 + i), mau=mau, huong=1, kieu=i + 1)

    def truoc(c):
        # xuồng + Hạt Gạo (trước ghe hàng)
        c.save(); c.translate(gx - 10, 1625); c.rotate(lac); c.translate(-(gx - 10), -1625)
        if ve_hoang:
            a_ = 0.9 + 0.1 * math.sin(t * 40)
            if 2.45 < t < 3.3:
                vet_mo(c, gx - 62, gy - 12, 100, math.radians(150), math.radians(235), a=0.55, day=5)
                vet_mo(c, gx + 62, gy - 12, 100, math.radians(-55), math.radians(30), a=0.55, day=5)
                speed_lines(c, gx, gy + 140, math.radians(90), n=5, length=120, spread=110, t=t, a=0.45)
            # nón trễ: lúc bật lên nón tụt lại, lúc rơi xuống nón bay lên rồi nảy về
            if t < 2.7:
                ndy = 10 * math.sin(math.pi * (t - 2.45) / 0.25)
            elif t < 3.25:
                ndy = -48 * math.sin(math.pi * (t - 2.7) / 0.55)
            else:
                ndy = 6 * math.sin((t - 3.25) * 22) * math.exp(-(t - 3.25) * 6)
            grain(c, gx, gy, 220, arm_up=a_, legs_sit=t > 3.05, squash=sq, mouth='hoang', kieu_mat='tron',
                  brows='up', hat_tilt=-0.35 * math.sin(min(1, (t - 2.45) / 0.6) * math.pi) - 0.1, non_dy=ndy)
            mo_hoi(c, gx - 100, gy - 160, 17); mo_hoi(c, gx + 98, gy - 175, 14)
        else:
            grain(c, gx, gy, 220, legs_sit=True, squash=sq, smile=0.7, look=0.7 * chi, arm_up=0.15 if t < 2.2 else 0.0,
                  brows='up' if t > 1.8 else None)
            if t < 2.2:
                N.mai_cheo(c, gx + 42, gy + 12, 250, 0.55 + 0.35 * math.sin(t * 3.1))
        N.xuong_nho(c, gx - 10, 1585, 480, 92, random.Random(2))
        c.restore()
        if 3.05 < t < 3.9:      # nước bắn khi tiếp đất
            dust(c, gx - 230, 1660, t, 3.05, dur=0.7, n=8, size=30, r0=26, col=(0.86, 0.95, 1.0))
            dust(c, gx + 220, 1660, t, 3.08, dur=0.7, n=8, size=30, r0=26, col=(0.86, 0.95, 1.0))

    def chu(c):
        caption_pop(c, 'Đi chợ nổi sớm…\nmà ai cũng chỉ mình?!', t, 0.2, 4.6, y=420, size=54)
        pop_text(c, 'HẢ?!', 700, 760, t, 2.5, hold=1.4, size=130, col='#ffffff', stroke='#c0392b', bg='#ffd84a')

    # ---- máy quay (khung_may): cận Hạt Gạo → lùi thấy chợ + khách chỉ → đẩy vào mặt khi hoảng → lùi thấy cả hai
    G = (gx, 1430); TOAN = (620, 1250)
    if t < 1.4:
        k = ease(t / 1.4); F = (lerp(G[0], TOAN[0], k), lerp(G[1], TOAN[1], k)); S = (lerp(470, 540, k), lerp(1250, 1180, k)); Z = lerp(1.5, 1.0, k)
    elif t < 2.45:
        F, S, Z = TOAN, (540, 1180), 1.0
    elif t < 2.85:
        k = ease((t - 2.45) / 0.4); F = (lerp(TOAN[0], G[0], k), lerp(TOAN[1], G[1] - 80, k)); S = (lerp(540, 480, k), lerp(1180, 1180, k)); Z = lerp(1.0, 1.7, k)
    elif t < 3.7:
        F, S, Z = (G[0], G[1] - 80), (480, 1180), 1.7
    else:
        k = ease((t - 3.7) / 1.0); F = (lerp(G[0], 560, k), lerp(G[1] - 80, 1290, k)); S = (lerp(480, 540, k), lerp(1180, 1180, k)); Z = lerp(1.7, 1.2, k)
    rung = (0.0, 0.0)
    if 3.05 < t < 3.5:
        k_ = (3.5 - t) / 0.45; rung = (12 * k_ * math.sin(t * 71), 10 * k_ * math.cos(t * 59))
    cam.update(AS.khung_may(F, S, Z, rung))
    return canh.ve(t, ve_nhan_vat=nv, ve_truoc=truoc, ve_chu=chu, ve_xa=[(1.8, khach_xa)], **cam,
                   bong=[(gx - 10, 1672, 250, 20, 0.4), (860, 1372, 420, 16, 0.5), (215, 1162, 200, 10, 0.35)],
                   huong_nang=(0.45, -0.9), co_nv=1.6)


SCENES = [(scene1, 5.0)]
MOOD = 'vui'
SFX = [(2.45, 'boing'), (3.05, 'pop')]
