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
                       lop=[AS.Lop(_bo_xa, z=6, mat_nuoc=CT, phan_chieu=0.55),
                            AS.Lop(_ghe_xa, z=3.2, mat_nuoc=1000),
                            AS.Lop(_ghe_giua, z=1.8, mat_nuoc=1150),
                            AS.Lop(_luc_binh_xa, z=1.4),
                            AS.Lop(_ghe_lon_sau, z=1.05, mat_nuoc=GHE_Y + 165, mo=0)],
                       truoc=[AS.Lop(_ghe_lon_truoc, z=1.0, mo=0), AS.Lop(_luc_binh_gan, z=0.55)],
                       chan_troi=CT, mat_troi=SUN)
    return CANH


def scene1(c, t, dur=5.0):
    canh = _canh()
    hoang = 2.5 < t < 4.4
    bob = 6 * math.sin(t * 3.1)
    gx, gy = 260 + 30 * min(t, 2.4), 1500 + bob

    def nv(c):
        # Hạt Nếp trên ghe hàng: cười ha hả, chỉ tay
        nx, ny = 900, 1055 + 4 * math.sin(t * 2.3)
        cuoi = t > 2.7
        nep(c, nx, ny, 230, eyes=-1 if cuoi else 1, smile=1.0 if cuoi else 0.5,
            arm_up=0.9 if cuoi else 0.2, rot=0.05 * math.sin(t * 9) if cuoi else 0)

    def truoc(c):
        # Hạt Gạo ngồi xuồng (đứng trước ghe hàng)
        sq = 1 + (0.08 * math.sin((t - 2.5) * 20) * max(0, 1 - (t - 2.5) * 2.5) if t > 2.5 else 0)
        if hoang:
            ve = 0.9 + 0.1 * math.sin(t * 40)
            vet_mo(c, gx - 60, gy - 10, 95, math.radians(170), math.radians(235), a=0.5)
            vet_mo(c, gx + 60, gy - 10, 95, math.radians(-55), math.radians(10), a=0.5)
            grain(c, gx, gy - 30 * ease((t - 2.5) / 0.2), 210, arm_up=ve, legs_sit=True, squash=sq,
                  mouth='hoang', kieu_mat='tron', brows='up', hat_tilt=-0.12)
            mo_hoi(c, gx - 95, gy - 150, 16); mo_hoi(c, gx + 92, gy - 165, 13)
        else:
            grain(c, gx, gy, 210, legs_sit=True, smile=0.7, look=0.6 if t > 1.8 else 0, arm_up=0.15)
            mai_cheo_ang = 0.55 + 0.35 * math.sin(t * 3.1)
            N.mai_cheo(c, gx + 40, gy + 10, 240, mai_cheo_ang)
        N.xuong_nho(c, gx - 10, 1580, 470, 90, random.Random(2))

    def chu(c):
        caption_pop(c, 'Đi chợ nổi sớm…\nmà ai cũng chỉ mình?!', t, 0.2, 4.6, y=430, size=54)
        pop_text(c, 'HẢ?!', gx + 30, 1190, t, 2.55, hold=1.3, size=120, col='#ffffff', stroke='#c0392b')

    return canh.ve(t, ve_nhan_vat=nv, ve_truoc=truoc, ve_chu=chu, may_x=-20 + 26 * t,
                   bong=[(gx - 10, 1672, 240, 20, 0.35)], zoom=1.0 + 0.04 * ease((t - 2.5) / 0.4) if t > 2.5 else 1.0,
                   tam_zoom=(gx, 1400), huong_nang=(0.45, -0.9), co_nv=1.6)


SCENES = [(scene1, 5.0)]
MOOD = 'vui'
SFX = [(2.55, 'boing')]
