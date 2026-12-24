"""ĐX08 – Bộ ánh sáng và chiều sâu 2.5D (chạy CPU, OpenCV + cairo).

Ý tưởng: dựng cảnh thành nhiều LỚP theo độ sâu z (z=1 là mặt phẳng nhân vật, z>1 ở xa, z<1 ở gần
máy quay). Mỗi lớp vẽ MỘT lần bằng cairo, rồi tự phủ sương và làm mờ theo độ xa. Mỗi khung chỉ
ghép các lớp (có thị sai khi máy quay trượt), nước phản chiếu có gợn, bóng đổ mềm, tô bóng nhân vật,
chỉnh màu ấm và hào quang. Chữ vẽ sau cùng nên luôn sắc nét.

Dùng trong file tập (xem SKILL.md mục 3c):
    import anh_sang as AS, nen_chi_tiet as N
    CANH = AS.Canh(AS.troi(mat_troi=(760, 640), chan_troi=820),
                   lop=[AS.Lop(ve_nha, z=5, mat_nuoc=820), AS.Lop(ve_ghe_xa, z=2.2, mat_nuoc=960)],
                   truoc=[AS.Lop(ve_ghe_gan, z=0.7)], chan_troi=820, mat_troi=(760, 640))
    def scene1(c, t, dur):
        return CANH.ve(t, ve_nhan_vat=lambda c: grain(c, 400, 1200, 160),
                       bong=[(400, 1278, 70, 14, 0.45)], ve_chu=lambda c: caption_pop(c, '...', t, 0.2, 4.5),
                       may_x=40 * t)          # máy quay trượt sang phải 40 px/giây
Hàm scene trả về ảnh BGR – core.frame() dùng thẳng ảnh này (không phủ giấy).

MÁY VẼ NỀN MÀU NƯỚC (nâng cấp 19/12, mặc định TẮT nên tập cũ không đổi):
    troi(..., mau_nuoc=1.0)          trời loang màu: vệt nước loang to nhỏ, mép loang đậm (hoa nước), mây mềm hơn
    Lop(..., mau_nuoc=1.0)           lớp kiểu màu nước: mép lượn run tay, màu đọng đậm ở mép, hạt màu lắng, màu trong hơn
    Lop(..., nguoc=(dx, dy, 0.8))    nắng ngược: viền sáng ấm ở mép lớp phía mặt trời (dx, dy: hướng tới mặt trời)
    Lop(..., phan_chieu_nhieu=True)  bóng nước gãy theo nhiễu kéo ngang (thay các dải sọc đều)
    Canh(..., giay=1.0)              vân giấy vẽ màu nước (thớ + hạt) phủ cả khung, nâng đáy tối như màu loãng
    Canh.xuat_lop(thu_muc)           xuất từng lớp ra PNG để xem/kiểm tra chiều sâu
Bối cảnh dựng sẵn dùng máy vẽ này: boi_canh 'cho_noi_vang'.

HÌNH MỚI (Lớp hình ảnh 23/12, mặc định TẮT nên tập cũ không đổi): nền có nét cọ, bóng đổ theo hướng nắng, nắng lọt qua tán lá,
tia nắng, bụi nắng, xoá phông khi cận, sáng dồn vào nhân vật. Bật cho bất kỳ bối cảnh nào:
    CANH = BC.lay('vuon_xoai', hinh_moi=True)                        # bối cảnh trong kho
    with AS.hinh_moi(san=1240, huong=(.5, -.85)): CANH = AS.Canh(...)  # bối cảnh tự dựng trong file tập
"""
import contextlib
import hashlib
import math
import os
import pickle
import tempfile
import time
import numpy as np
import cv2
import cairocffi as cairo
from core import W, H

LE = 160                       # lề ngang mỗi bên cho máy quay trượt (px)
WW = W + 2 * LE


# ------------------------------------------------------------------ tiện ích
def _hex(h):
    h = h.lstrip('#'); return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32)  # BGR


def _ve_cairo(ve, w=WW, h=H, dx=LE):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.translate(dx, 0); ve(c); s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w, :].copy()
    return a                      # BGRA nhân sẵn alpha (premultiplied)


def _nhieu(h, w, o, seed):
    """Nhiễu mượt 0..1 nhiều quãng tám (dựng mây, sương)."""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0; tong = 0
    for k in range(o):
        gh, gw = max(2, h // (64 >> k) if (64 >> k) else h), max(2, w // (64 >> k) if (64 >> k) else w)
        g = r.random((gh, gw)).astype(np.float32)
        out += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp; tong += amp; amp *= 0.5
    return np.clip(out / tong, 0, 1)


def _ghep(dst, src, y0=0, y1=None, x0=0):
    """Ghép lớp BGRA premultiplied src (đã cắt đúng cột) lên dst BGR trong khoảng dòng y0..y1."""
    y1 = dst.shape[0] if y1 is None else y1
    if y1 <= y0:
        return
    s = src[y0:y1]; d = dst[y0:y1]
    inv = 255 - s[:, :, 3]
    tmp = cv2.multiply(d, cv2.merge([inv, inv, inv]), scale=1 / 255.0)
    dst[y0:y1] = cv2.add(tmp, np.ascontiguousarray(s[:, :, :3]))


def _hang_co_noi_dung(a):
    rows = np.where(a[:, :, 3].max(axis=1) > 0)[0]
    return (int(rows[0]), int(rows[-1]) + 1) if len(rows) else (0, 0)


# ------------------------------------------------------------------ màu nước (19/12)
def _nhieu_mem(h, w, co, seed, keo=(1.0, 1.0)):
    """Nhiễu mượt -1..1, hạt cỡ 'co' px; keo=(sx, sy) kéo dãn hạt theo trục (vd. (4, 1) = vệt ngang)."""
    r = np.random.default_rng(seed)
    gh, gw = max(2, int(h / (co * keo[1]))), max(2, int(w / (co * keo[0])))
    g = cv2.resize(r.normal(0, 1, (gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return g / (np.abs(g).max() + 1e-6)


def mau_nuoc_lop(a, manh=1.0, seed=0, k=1):
    """Biến lớp BGRA premultiplied (float32) thành kiểu màu nước: mép lượn run tay, màu đọng ở mép,
    loang + hạt màu lắng, màu trong (pha nước) hơn. k: hệ số phóng của lớp (Lop.k)."""
    hh, ww = a.shape[:2]
    # 1) mép lượn: dời điểm ảnh theo nhiễu mượt (biên độ ~3 px)
    dx = _nhieu_mem(hh, ww, 26 * k, seed + 1) * 3.0 * k * manh
    dy = _nhieu_mem(hh, ww, 26 * k, seed + 2) * 3.0 * k * manh
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    a = cv2.remap(a, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    al = a[:, :, 3] / 255.0
    # 2) màu đọng ở mép mảng màu (vệt sậm mảnh phía trong mép)
    mep = np.clip(al - cv2.GaussianBlur(al, (0, 0), 3.5 * k), 0, 1)
    tong = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(a[:, :, :3].mean(axis=2), (0, 0), 1.5 * k), cv2.CV_32F)), (0, 0), 1.2 * k)
    tong = np.clip(tong / (np.percentile(tong[al > 0.5], 97) + 1e-6) if np.any(al > 0.5) else tong * 0, 0, 1)
    dam = 1 - manh * (0.55 * mep + 0.12 * tong)
    # 3) loang (vệt nước to) + hạt màu lắng (nhỏ)
    loang = _nhieu_mem(hh, ww, 90 * k, seed + 3) * 0.10 + _nhieu_mem(hh, ww, 34 * k, seed + 4) * 0.05
    hat = cv2.GaussianBlur(np.random.default_rng(seed + 5).normal(0, 1, (hh, ww)).astype(np.float32), (0, 0), 0.8 * k) * 0.04
    dam = dam * (1 + manh * (loang + hat))
    f = a[:, :, :3] * dam[..., None]
    # 4) màu trong hơn: pha nhẹ về màu giấy (theo alpha, giữ premultiplied)
    giay = np.float32([226, 240, 248])
    f = f * (1 - 0.06 * manh) + giay * al[..., None] * 0.06 * manh
    a[:, :, :3] = np.clip(f, 0, 255)
    return a


def van_giay(h, w, seed=7):
    """Hệ số nhân vân giấy màu nước (H, W, 1) quanh 1: hạt mịn + thớ giấy + gợn lớn."""
    r = np.random.default_rng(seed)
    min_ = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.9)
    tho = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=6, sigmaY=1.2)
    lon = _nhieu_mem(h, w, 160, seed + 1)
    v = 1 + 0.030 * min_ / (np.abs(min_).std() * 3 + 1e-6) + 0.035 * tho / (np.abs(tho).std() * 3 + 1e-6) + 0.025 * lon
    return v[..., None].astype(np.float32)


# ------------------------------------------------------------------ hình mới (23/12): nền nét cọ + ánh sáng theo hướng nắng
_HM = None                     # cấu hình đang bật trong khối 'with hinh_moi()'
HM_GOC = dict(huong=(0.5, -0.85),        # hướng tới mặt trời
              san=None,                   # y mặt đất (toạ độ cảnh); None = không có đất để hứng bóng
              net_co=1.0,                 # 0..1 nét cọ trên nền
              bong_do=0.50, do=(0.9, 0.30),   # đậm; (lệch ngang, độ dài) của bóng đổ so với chiều cao nhân vật
              bong_la=0.0, co_la=1.0,     # nắng lọt qua tán lá trên đất và trên nhân vật: đậm; cỡ đốm nắng
              tia=0.30, bui=26,           # tia nắng xiên; số hạt bụi nắng
              xoa_phong=1.0, don_sang=1.0,  # xoá phông khi máy vào cận; dồn sáng vào nhân vật
              tuoi=1.45,                  # trời tươi hơn (1 = như cũ)
              mau_bong=(0.80, 0.63, 0.60), mau_nang=(196, 232, 255))   # BGR: bóng ngả xanh tím; nắng ấm


@contextlib.contextmanager
def hinh_moi(**k):
    """Mọi troi/Lop/Canh dựng trong khối này dùng nét cọ và bộ ánh sáng mới. Tham số: xem HM_GOC."""
    global _HM
    cu = _HM; _HM = {**HM_GOC, **k}
    try:
        yield _HM
    finally:
        _HM = cu


def _huong_net(L, h, w, seed, luon=.45, theo_hinh=1.0):
    """Trường hướng nét cọ: chạy dọc theo mép hình (vuông góc gradient), chỗ phẳng thì đi gần ngang, lượn nhẹ (luon, radian)."""
    g = cv2.GaussianBlur(L, (0, 0), 3.0); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=5)
    a2 = np.arctan2(gy, gx) * 2; m = np.hypot(gx, gy); cx, cy = cv2.GaussianBlur(m * np.cos(a2), (0, 0), 7), cv2.GaussianBlur(m * np.sin(a2), (0, 0), 7)
    dong = _nhieu_mem(h, w, 260, seed + 5, keo=(1.8, 1.0)) * luon + math.pi / 2; nn = (float(np.percentile(m, 80)) * .9 + 2.0) / theo_hinh
    return 0.5 * np.arctan2(cy + nn * np.sin(2 * dong), cx + nn * np.cos(2 * dong)) + math.pi / 2


def _keo(n, C, S, dai, xx, yy, buoc=5):
    """Kéo ảnh/nhiễu dọc trường hướng (tích phân đường, LIC): mỗi bước dài gấp đôi nên vệt dài mà ít lượt."""
    k = max(1.0, dai / 2 ** buoc)
    for _ in range(buoc):
        dx, dy = (C * k).astype(np.float32), (S * k).astype(np.float32); A = cv2.remap(n, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); B = cv2.remap(n, xx - dx, yy - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        n = (n + A + B) / 3; k *= 1.9
    return n


def net_co(anh, manh=1.0, seed=0, co=16.0, rung=0.085, go=0.035, xe=3.2, theo_hinh=1.0, long_co=1.0):
    """Biến ảnh BGR float32 thành mảng màu bột có vệt cọ: gộp chi tiết vụn, kéo màu dọc theo hình, thêm nhát cọ đậm nhạt bám hướng hình,
    mép xơ như lông cọ và gờ màu rất nhẹ. Dựng một lần cho mỗi lớp nên không tốn thời gian mỗi khung.
    co: cỡ cọ (px); rung: đậm nhạt giữa các nhát; go: gờ màu; xe: độ xơ của mép (px)."""
    h, w = anh.shape[:2]; r = np.random.default_rng(seed); src = np.clip(anh, 0, 255).astype(np.uint8); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nho = cv2.resize(src, (w // 2, h // 2), interpolation=cv2.INTER_AREA); nho = cv2.bilateralFilter(nho, 7, 34, max(2.0, co * .35)); src2 = cv2.resize(nho, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    th = _huong_net(cv2.cvtColor(src2, cv2.COLOR_BGR2GRAY), h, w, seed, theo_hinh=theo_hinh); C, S = np.cos(th), np.sin(th); chuan = lambda n: n / (n.std() + 1e-6)
    def nhat(o, s_):                                             # nhát cọ cỡ o: ô nhiễu kéo dài theo hình, mép rõ ở một bên
        n = cv2.resize(r.normal(0, 1, (int(h / o) + 2, int(w / o) + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); return np.tanh(chuan(_keo(n, C, S, o * 2.6, xx, yy, 4)) * s_)
    long_ = chuan(_keo(cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), max(.8, co * .055)), C, S, co * 2.4, xx, yy, 5))      # lông cọ
    to, vua = nhat(co * 1.5, 1.5), nhat(co * .62, 1.3)
    lech = xe * (.62 * long_co * long_ + .9 * vua); f = cv2.remap(src2, xx - S * lech, yy + C * lech, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)       # mép xơ theo chiều ngang nét
    f = f * .45 + .55 * _keo(f, C, S, co * .55, xx, yy, 3)
    dam = 1 + rung * (.62 * to + .42 * vua + .12 * long_co * long_); am = (rung * 70 * (.6 * nhat(co * 2.2, 1.2) + .4 * vua))[..., None] * np.float32([-.55, .05, .6])          # nhát ấm, nhát lạnh cạnh nhau
    cao = to * 1.6 + vua * 1.2 + long_ * .5 * long_co; noi = np.clip(cv2.Sobel(cao, cv2.CV_32F, 1, 0, ksize=3) * .35 - cv2.Sobel(cao, cv2.CV_32F, 0, 1, ksize=3) * .55, -1.6, 1.6)
    out = (f * dam[..., None] + am) * (1 + go * noi)[..., None]
    return np.clip(anh * (1 - manh) + out * manh, 0, 255)


def _net_co_lop(a, manh, seed, k, z=1.0):
    """Nét cọ cho lớp BGRA premultiplied: loang màu ra ngoài mép trước khi vẽ để mép không viền đen, giữ alpha gốc (run tay rất nhẹ)."""
    ys, xs = np.where(a[::8, ::8, 3] > 0)
    if not len(ys):
        return a
    hh, ww = a.shape[:2]; y0, y1, x0, x1 = max(0, ys.min() * 8 - 16), min(hh, ys.max() * 8 + 24), max(0, xs.min() * 8 - 16), min(ww, xs.max() * 8 + 24)
    f = a[y0:y1, x0:x1]; tl = 2 if k > 1 else 1                  # lớp vẽ gấp đôi: vẽ cọ ở nửa cỡ rồi phóng, trả lại chi tiết sắc từ bản gốc
    al = f[:, :, 3:4] / 255.0; n = cv2.resize(f, None, fx=1 / tl, fy=1 / tl, interpolation=cv2.INTER_AREA) if tl > 1 else f; an = n[:, :, 3:4] / 255.0
    rong, ar = n[:, :, :3].copy(), an[:, :, 0].copy()
    for sg in (3, 9, 27):                                        # lấp màu quanh mép
        bl, ba = cv2.GaussianBlur(rong, (0, 0), sg), cv2.GaussianBlur(ar, (0, 0), sg); m = np.clip(1 - ar, 0, 1); rong = rong + bl * m[..., None]; ar = ar + ba * m
    mau = rong / np.maximum(ar, 1e-3)[..., None]; mau = np.where(ar[..., None] > .02, mau, 0)
    ve = net_co(mau, 1.0, seed, co=26, rung=.11, theo_hinh=.35, long_co=.45) if z < 1.4 else net_co(mau, 1.0, seed, co=10, rung=.07, xe=1.6)      # lớp xa: cọ nhỏ để nhà cửa không bị nhoè nét
    if tl > 1:
        chi_tiet = f[:, :, :3] / np.maximum(al, 1e-2) - cv2.resize(cv2.resize(mau, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR)
        ve = cv2.resize(ve, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC) + np.clip(chi_tiet, -70, 70) * .38 * (al > .5)
    manh = manh * (.62 if z < 1.4 else 1.0)                      # đất gần: giữ một phần hoạ tiết sắc, khỏi giống ảnh rung
    a[y0:y1, x0:x1, :3] = f[:, :, :3] * (1 - manh) + np.clip(ve, 0, 255) * al * manh
    return a


def _bo(f):
    try: os.remove(f)
    except OSError: pass


def _con_dung(khoa_):
    """Tiến trình giữ khoá còn sống không. Khoá vừa tạo chưa kịp ghi pid thì coi như còn."""
    try:
        pid = open(khoa_).read().strip()
        if not pid: return time.time() - os.path.getmtime(khoa_) < 5
        os.kill(int(pid), 0); return True
    except PermissionError: return True
    except (OSError, ValueError): return False


def nho_dia(ten, khoa, dung):
    """Nhớ thứ dựng nặng (Canh, VatCo) trên đĩa tạm, để 4 tiến trình render và các lần xem khung sau khỏi dựng lại. Đổi mã engine là tự dựng mới.
        CANH = AS.nho_dia('bien_tap12', 'v1', dung_canh)      # bối cảnh tự dựng trong file tập: sửa hàm dựng thì đổi 'v1' thành 'v2'
    Đặt HATGAO_KHONG_NHO=1 để tắt. Thư mục tạm của máy, không đưa vào kho."""
    if os.environ.get('HATGAO_KHONG_NHO'):
        return dung()
    g = os.path.dirname(os.path.abspath(__file__)); h = hashlib.sha256(khoa.encode())
    for f in ('anh_sang.py', 'boi_canh.py', 'nen_chi_tiet.py', 'dao_cu.py', 'core.py'):
        h.update(open(os.path.join(g, f), 'rb').read())
    tm = os.path.join(tempfile.gettempdir(), f'hatgao_nho_{os.getuid()}'); os.makedirs(tm, mode=0o700, exist_ok=True); p = os.path.join(tm, f'{ten}_{h.hexdigest()[:16]}.pkl')
    if os.stat(tm).st_uid != os.getuid():
        return dung()
    def doc():                                                   # None: chưa có, hoặc file hỏng (bỏ đi, dựng lại)
        try:
            with open(p, 'rb') as fp: return (pickle.load(fp),)
        except FileNotFoundError: return None
        except Exception: _bo(p); return None

    khoa_ = p + '.dang'; giu = False                             # tiến trình đầu dựng và ghi pid vào khoá, các tiến trình khác chờ
    for _ in range(600):
        k = doc()
        if k: return k[0]
        try:
            q = os.open(khoa_, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(q, str(os.getpid()).encode()); os.close(q); giu = True; break
        except FileExistsError:
            if not _con_dung(khoa_): _bo(khoa_)                  # lần dựng trước bị ngắt giữa chừng: gỡ khoá, khỏi chờ
            time.sleep(.2)
        except OSError: break                                    # không ghi được đĩa tạm: cứ dựng, không nhớ
    try:
        k = dung(); tam = p + f'.{os.getpid()}'
        try:
            with open(tam, 'wb') as fp: pickle.dump(k, fp, protocol=5)
            os.replace(tam, p)
        except OSError: _bo(tam)                                 # đầy đĩa: vẫn trả nền vừa dựng
    finally:
        if giu: _bo(khoa_)
    return k


class VatCo:
    """Đạo cụ lớn vẽ bằng cọ MỘT lần rồi đặt lại mỗi khung (cây, nhà, thùng…): nhanh hơn vẽ lại và cùng chất với nền.
        CAY = AS.VatCo(lambda c: tan_la(c, 0, 0, ...), hop=(-420, -600, 420, 60))     # toạ độ riêng quanh gốc (0, 0)
        CAY.ve(c, x, y, rot=.02 * math.sin(t))                                         # trong ve_nhan_vat / ve_truoc"""
    def __init__(self, ve, hop, k=1.5, net=1.0, seed=3, co=12, rung=.08, xe=2.0):
        x0, y0, x1, y1 = hop; w, h = int((x1 - x0) * k), int((y1 - y0) * k); a = _ve_cairo(lambda c: (c.scale(k, k), c.translate(-x0, -y0), ve(c)), w, h, 0).astype(np.float32)
        if net > 0:
            al = a[:, :, 3:4] / 255; rong, ar = a[:, :, :3].copy(), al[:, :, 0].copy()
            for sg in (3, 9, 27):
                m = np.clip(1 - ar, 0, 1); b, ba = cv2.GaussianBlur(rong, (0, 0), sg), cv2.GaussianBlur(ar, (0, 0), sg); rong += b * m[..., None]; ar += ba * m
            a[:, :, :3] = a[:, :, :3] * (1 - net) + net_co(rong / np.maximum(ar, 1e-3)[..., None], 1.0, seed, co=co, rung=rung, xe=xe) * al * net
        self.a = np.ascontiguousarray(np.clip(a, 0, 255).astype(np.uint8)); self.a[:, :, :3] = np.minimum(self.a[:, :, :3], self.a[:, :, 3:4])
        self.k, self.x0, self.y0 = k, x0, y0; self._mat()

    def _mat(self):
        h, w = self.a.shape[:2]; self.a = np.array(self.a); self.mat = cairo.ImageSurface.create_for_data(memoryview(self.a.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)

    def __getstate__(self):
        return {q: v for q, v in self.__dict__.items() if q != 'mat'}

    def __setstate__(self, d):
        self.__dict__.update(d); self._mat()

    def ve(self, c, x=0.0, y=0.0, rot=0.0, sx=1.0, sy=1.0, xien=0.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.transform(cairo.Matrix(1, 0, xien, 1, 0, 0)); c.scale(sx / self.k, sy / self.k); c.set_source_surface(self.mat, self.x0 * self.k, self.y0 * self.k); c.paint(); c.restore()


def _ban_do_la(co=1.0, seed=3):
    """Bản đồ nắng lọt qua tán lá (0 = bóng lá, 1 = nắng), 1024×1024, soi gương nối liền."""
    n = 1024; r = np.random.default_rng(seed); m = np.full((n, n), 255, np.uint8)
    for _ in range(int(150 / co)):                               # chùm lá
        cx, cy = r.uniform(0, n, 2); a0 = r.uniform(0, 6.28)
        for _ in range(r.integers(7, 15)):
            a = a0 + r.normal(0, 1.0); d = abs(r.normal(0, 40)) * co; L = r.uniform(26, 58) * co
            cv2.ellipse(m, (int(cx + d * math.cos(a)), int(cy + d * math.sin(a))), (int(L), int(L * r.uniform(.24, .4))), math.degrees(a), 0, 360, 0, -1, cv2.LINE_AA)
    for _ in range(int(90 / co)):                                # đốm nắng tròn (ảnh mặt trời lọt kẽ lá)
        cv2.circle(m, tuple(int(v) for v in r.uniform(0, n, 2)), int(r.uniform(7, 20) * co), 255, -1, cv2.LINE_AA)
    f = m.astype(np.float32) / 255; return .60 * cv2.GaussianBlur(f, (0, 0), 5 * co) + .40 * cv2.GaussianBlur(f, (0, 0), 16 * co)


# ------------------------------------------------------------------ trời
BANG_MAU = {
    'binh_minh': dict(dinh='#86b2dc', giua='#f2cdb8', chan='#fde3bd', nang='#fff3d2', may_sang='#ffd7c2', may_toi='#d49fb0'),
    'trua':      dict(dinh='#7fb2e0', giua='#bcd9ee', chan='#e9f2f4', nang='#fffbe8', may_sang='#ffffff', may_toi='#c9d6e6'),
    'trua_xanh': dict(dinh='#3f8fd6', giua='#79bdec', chan='#bfe3ee', nang='#fff6d2', may_sang='#ffffff', may_toi='#a9c3e0', quang=.62),      # trời trong, chân trời vẫn còn màu (Xưởng 24/12)
    'chieu_tim': dict(dinh='#5a63b4', giua='#d9859a', chan='#f7b27c', nang='#ffd98f', may_sang='#ffb08e', may_toi='#7d5b96', quang=.75),
    'hoang_hon': dict(dinh='#6f7fb5', giua='#e8a58a', chan='#ffcf8f', nang='#ffe3a0', may_sang='#f7a98a', may_toi='#8f6f95'),
}


def troi(mat_troi=(760, 640), chan_troi=820, bang_mau='binh_minh', may=True, seed=1, mau_nuoc=0.0):
    """Ảnh trời BGR rộng WW: chuyển màu đỉnh→chân trời, quầng mặt trời, mây mềm sáng viền.
    mau_nuoc > 0: nền loang kiểu màu nước (vệt loang, mép loang đậm, mây nhoè)."""
    m = BANG_MAU[bang_mau]
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    f = np.clip(ys * H / max(1, chan_troi), 0, 1)
    dinh, giua, chan = _hex(m['dinh']), _hex(m['giua']), _hex(m['chan'])
    t1 = np.clip(f / 0.6, 0, 1)[..., None]; t2 = np.clip((f - 0.6) / 0.4, 0, 1)[..., None]
    col = dinh * (1 - t1) + giua * t1
    col = col * (1 - t2) + chan * t2
    img = np.repeat(col, WW, axis=1).astype(np.float32)          # (H, WW, 3)
    sx, sy = mat_troi[0] + LE, mat_troi[1]
    yy, xx = np.mgrid[0:H, 0:WW].astype(np.float32)
    d = np.sqrt((xx - sx) ** 2 + ((yy - sy) * 1.25) ** 2)
    nang = _hex(m['nang'])
    quang = (np.exp(-d / 520.0) * 0.75 * m.get('quang', 1.0) + np.exp(-d / 140.0) * 0.6)[..., None]
    img = img + (nang - img) * np.clip(quang, 0, 1)
    if may:
        q = 4; h4, w4 = H // q, WW // q
        r = np.random.default_rng(seed)
        mat = np.zeros((h4, w4), np.float32)
        for _ in range(int(WW / 170)):                       # mây cụm: nhiều chấm tròn, đáy phẳng
            cx = r.uniform(0, w4); cy = r.uniform(0.12, 0.72) * chan_troi / q
            rr = r.uniform(18, 38) * (0.6 + cy * q / chan_troi * 0.7)
            m1 = np.zeros_like(mat)
            for k in range(r.integers(7, 14)):
                px = cx + r.normal(0, rr * 1.2); py = cy - abs(r.normal(0, rr * 0.45))
                cv2.circle(m1, (int(px), int(py)), int(rr * r.uniform(0.45, 0.95)), 1.0, -1, cv2.LINE_AA)
            m1[int(cy + rr * 0.15):] = 0                     # đáy phẳng
            mat = np.maximum(mat, m1 * r.uniform(0.55, 0.95))
        mat = cv2.GaussianBlur(mat, (0, 0), 3.2)
        dx_ = int(np.sign(sx / q - w4 / 2) or 1)
        lech = np.roll(mat, (-5, 5 * dx_), axis=(0, 1))       # phía quay về mặt trời
        toi = np.clip(mat - lech, 0, 1) + np.clip(mat * 0.35 - 0.05, 0, 1) * 0.0
        sang = np.clip(mat - np.roll(mat, (5, -5 * dx_), axis=(0, 1)), 0, 1)
        mat = cv2.resize(mat, (WW, H), interpolation=cv2.INTER_CUBIC)[..., None]
        toi = cv2.resize(cv2.GaussianBlur(toi, (0, 0), 2), (WW, H), interpolation=cv2.INTER_CUBIC)[..., None]
        sang = cv2.resize(cv2.GaussianBlur(sang, (0, 0), 1.5), (WW, H), interpolation=cv2.INTER_CUBIC)[..., None]
        tt = np.clip(toi * 2.2, 0, 1)
        may_col = _hex(m['may_sang']) * (1 - tt) + _hex(m['may_toi']) * tt
        may_col = may_col + (np.float32([235, 250, 255]) - may_col) * np.clip(sang * 2.5, 0, 1)
        gan_nang = np.clip(1 - d / 700.0, 0, 1)[..., None]
        may_col = may_col + (nang - may_col) * gan_nang * 0.5
        img = img * (1 - mat * 0.9) + may_col * mat * 0.9
    if mau_nuoc > 0:      # loang màu nước: vệt loang to + "hoa nước" (mép loang đậm) + mây nhoè vào nền
        q = 4; h4, w4 = H // q, WW // q
        n1 = _nhieu_mem(h4, w4, 70, seed + 11, keo=(1.6, 1.0)); n2 = _nhieu_mem(h4, w4, 22, seed + 12)
        hoa = np.abs(n1 - 0.25) < 0.045                                  # đường viền vệt loang
        hoa = cv2.GaussianBlur(hoa.astype(np.float32), (0, 0), 1.2)
        k = (1 + mau_nuoc * (0.07 * n1 + 0.03 * n2) - mau_nuoc * 0.10 * hoa)
        k = cv2.resize(k, (WW, H), interpolation=cv2.INTER_CUBIC)[..., None]
        img = img * k
        img = cv2.GaussianBlur(img, (0, 0), 2.2 * mau_nuoc)              # mây và nền nhoè như vẽ ướt
    if _HM and _HM['net_co'] > 0:
        img = net_co(img.mean(axis=2, keepdims=True) * (1 - _HM['tuoi']) + img * _HM['tuoi'], 0.85 * _HM['net_co'], seed + 40, co=44, rung=0.035, go=.012, xe=5)      # trời: nét to, êm
    # đĩa mặt trời
    img += (np.clip(1 - d / 46.0, 0, 1) ** 0.6)[..., None] * (255 - img) * 0.95
    return np.clip(img, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ lớp theo độ sâu
class Lop:
    """Một lớp cảnh vẽ 1 lần. z: độ sâu (1 = mặt phẳng nhân vật). mat_nuoc: y mặt nước của lớp
    (có thì tạo bóng phản chiếu). suong/mo: None = tự tính theo z."""
    mau_suong = _hex('#f4dcc6')

    def __init__(self, ve, z=1.0, mat_nuoc=None, phan_chieu=0.5, suong=None, mo=None, k=None, chat_lieu=0.0,
                 mau_nuoc=0.0, nguoc=None, phan_chieu_nhieu=False):
        """mau_nuoc: 0..1 kiểu màu nước (mau_nuoc_lop). nguoc=(dx, dy, manh): viền nắng ngược phía mặt trời.
        phan_chieu_nhieu: bóng nước gãy theo nhiễu thay vì sọc đều."""
        self.z = z; self.par = 1.0 / z
        self.k = k if k is not None else (2 if z < 2 else 1)       # lớp gần vẽ gấp đôi để zoom vẫn nét
        a = _ve_cairo(ve) if self.k == 1 else _ve_cairo(lambda c: (c.scale(self.k, self.k), ve(c)),
                                                          WW * self.k, H * self.k, LE * self.k)
        a = a.astype(np.float32)
        if chat_lieu > 0:     # vân/nhiễu chất liệu: hạt mịn + vệt ngang (gỗ, vách, mái) – nhân trong vùng có hình
            hh, ww = a.shape[:2]; r = np.random.default_rng(int(z * 100))
            min_ = cv2.GaussianBlur(r.normal(0, 1, (hh, ww)).astype(np.float32), (0, 0), 0.9 * self.k)
            vet = cv2.GaussianBlur(r.normal(0, 1, (hh // 8, ww // 2)).astype(np.float32), (0, 0), sigmaX=2.5, sigmaY=0.6)
            vet = cv2.resize(vet, (ww, hh), interpolation=cv2.INTER_CUBIC)
            bl = cv2.resize(r.normal(0, 1, (max(2, hh // 60), max(2, ww // 60))).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC)
            m = 1 + chat_lieu * (0.07 * min_ + 0.10 * vet + 0.08 * bl)
            a[:, :, :3] *= m[..., None]
        if _HM and _HM['net_co'] > 0:
            a = _net_co_lop(a, _HM['net_co'], int(z * 53), self.k, z)
        if mau_nuoc > 0:
            a = mau_nuoc_lop(a, mau_nuoc, seed=int(z * 37), k=self.k)
        if nguoc:              # nắng ngược: mép phía mặt trời sáng ấm (viền sáng mảnh + toả nhẹ)
            ndx, ndy, nm = nguoc; al_ = a[:, :, 3] / 255.0; d_ = 6 * self.k
            M = np.float32([[1, 0, ndx * d_], [0, 1, ndy * d_]])
            vien = np.clip(al_ - cv2.warpAffine(al_, M, (al_.shape[1], al_.shape[0]), borderValue=0), 0, 1)
            vien = cv2.GaussianBlur(vien, (0, 0), 1.6 * self.k) * al_
            a[:, :, :3] += vien[..., None] * np.float32([150, 215, 255]) * nm
        h = (1 - math.exp(-0.16 * (z - 1))) if suong is None and z > 1 else (suong or 0.0)
        if h > 0:
            al = a[:, :, 3:4] / 255.0
            a[:, :, :3] = a[:, :, :3] * (1 - h) + Lop.mau_suong * al * h
        sig = mo if mo is not None else (1.1 * math.log(z) if z > 1.2 else (5.5 * -math.log(z) if z < 0.85 else 0))
        if sig > 0.3:
            a = cv2.GaussianBlur(a, (0, 0), sig * self.k)
        a = np.clip(a, 0, 255).astype(np.uint8)
        self.big = a if self.k > 1 else None
        self.img = a if self.k == 1 else cv2.resize(a, (WW, H), interpolation=cv2.INTER_AREA)
        self.y0, self.y1 = _hang_co_noi_dung(self.img)
        self.refl = None
        if mat_nuoc is not None:
            yw = int(mat_nuoc); top = max(0, 2 * yw - H)
            src = self.img[top:yw][::-1].astype(np.float32)          # lật quanh mặt nước
            r = np.zeros_like(self.img, np.float32); n = min(len(src), H - yw)
            r[yw:yw + n] = src[:n]
            r = cv2.GaussianBlur(r, (0, 0), sigmaX=2.0, sigmaY=4.0)
            yy = np.arange(H, dtype=np.float32) - yw
            fade = np.clip(1 - yy / 380.0, 0, 1)
            # vệt gợn: dải sáng/tối xen kẽ dày dần theo khoảng cách → bóng gãy như mặt nước thật
            rr = np.random.default_rng(int(yw))
            if phan_chieu_nhieu:   # bóng gãy theo nhiễu kéo ngang: dày dần về gần, không thành dải đều
                n_ = _nhieu_mem(H, WW, 9, int(yw) + 3, keo=(9.0, 1.0))
                bac = np.clip((yy[:, None] / 380.0), 0, 1)
                gon = np.clip(0.72 + 0.5 * n_ - 0.25 * bac * (n_ < -0.2), 0, 1) * fade[:, None]
                gon = gon[..., None]
            else:
                gon = np.clip(0.66 + 0.34 * np.sin(yy * (0.2 - 0.00018 * np.clip(yy, 0, 400)) + 2.2 * np.sin(yy * 0.037) + rr.uniform(0, 6)) * (0.6 + 0.4 * np.sin(yy * 0.011)), 0, 1)
                gon = (gon * fade)[:, None, None]
            r *= phan_chieu * gon
            r[:, :, :3] = r[:, :, :3] * 0.68 + _hex('#5f8f9a') * (r[:, :, 3:4] / 255.0) * 0.32
            # vệt tối mép nước ngay dưới vật
            al_tren = (self.img[max(0, yw - 6):yw, :, 3].max(axis=0) > 40).astype(np.float32)
            if al_tren.any():
                mep = np.zeros((H, WW), np.float32); mep[yw:yw + 10] = al_tren
                mep = cv2.GaussianBlur(mep, (0, 0), sigmaX=6, sigmaY=4) * 150
                r[:, :, 3] = np.maximum(r[:, :, 3], mep)            # premultiplied: màu ~0 = tối
            self.refl = np.clip(r, 0, 255).astype(np.uint8)
            self.ry0, self.ry1 = yw, min(H, yw + n)

    def bien(self, may_x, zoom, tam, rung):
        """Ảnh lớp đã đặt vào khung theo máy quay (trượt may_x, zoom quanh tam, rung), có thị sai theo z."""
        if zoom == 1.0 and rung == (0.0, 0.0):
            return self.cat(may_x), self.y0, self.y1
        p = self.par; ze = 1 + (zoom - 1) * p; cx, cy = tam
        src = self.big if self.big is not None else self.img; k = self.k
        M = np.float32([[ze / k, 0, (-LE - may_x * p - cx) * ze + cx + rung[0] * p],
                        [0, ze / k, -cy * ze + cy + rung[1] * p]])
        out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        y0 = max(0, int((self.y0 - cy) * ze + cy + rung[1] * p) - 2); y1 = min(H, int((self.y1 - cy) * ze + cy + rung[1] * p) + 2)
        return out, y0, y1

    def cat(self, may_x, anh=None):
        x0 = int(round(LE + may_x * self.par)); x0 = max(0, min(2 * LE, x0))
        return (self.img if anh is None else anh)[:, x0:x0 + W]


# ------------------------------------------------------------------ nhân vật
MEP_LIEN = False      # True: nhân vật bị khung cắt ngang không còn vệt viền nắng thẳng ở mép (bật bằng boi_canh.chuan_moi())


def to_bong_nhan_vat(a, huong=(0.55, -0.85), manh=1.0, co=1.0, mep_lien=False):
    """Tô bóng lớp nhân vật BGRA premultiplied (chỉ trong khung bao): phía xa nắng tối dần
    (bóng ấm), mép phía nắng có viền sáng ngược nắng. co: hệ số theo cỡ nhân vật.
    mep_lien: coi thân kéo dài qua mép khung (sửa lỗi vệt viền thẳng, tồn từ Tập 6)."""
    al = a[:, :, 3].astype(np.float32) / 255.0
    if al.max() == 0:
        return a
    dx, dy = huong
    def dich(m, d):
        M = np.float32([[1, 0, dx * d], [0, 1, dy * d]])
        return cv2.warpAffine(m, M, (m.shape[1], m.shape[0]), borderMode=cv2.BORDER_REPLICATE if mep_lien else cv2.BORDER_CONSTANT, borderValue=0)
    xa = al * (1 - dich(al, 22 * co)); xa = cv2.GaussianBlur(xa, (0, 0), 9 * co) * al
    vien = al * (1 - dich(al, -7 * co)); vien = cv2.GaussianBlur(vien, (0, 0), 2.0 * co) * al
    f = a.astype(np.float32)
    toi = (1 - 0.5 * manh * xa)[..., None]
    f[:, :, :3] *= toi
    f[:, :, :3] += (np.float32([70, 45, 60]) * 0.35 * manh * xa[..., None]) * (al[..., None])   # bóng ấm hơi tím-nâu
    v = np.clip(1.6 * manh * vien, 0, 0.85)[..., None]                    # viền nắng vàng cam (thấy cả trên nền trắng)
    f[:, :, :3] = f[:, :, :3] * (1 - v) + np.float32([95, 185, 255]) * al[..., None] * v
    return np.clip(f, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ cảnh
class Canh:
    def __init__(self, troi_img, lop=(), truoc=(), chan_troi=820, mat_troi=(760, 640),
                 mau_nuoc_xa='#cfe0dc', mau_nuoc_gan='#7fa9ad', nuoc=True, am=1.0, hao_quang=0.4, toi_vien=0.22, bao_hoa=1.22,
                 giay=0.0, mep_lien=False):
        self.mep_lien = mep_lien
        self.sky = troi_img; self.lop = sorted(lop, key=lambda l: -l.z); self.truoc = list(truoc)
        self.giay = giay; self._vg = van_giay(H, W) if giay > 0 else None
        self.hm = dict(_HM) if _HM else None
        if self.hm:
            x = np.arange(256, dtype=np.float32); self._nen_lut = np.where(x > 196, 196 + (x - 196) * .62, x).astype(np.uint8)      # nén vùng sáng của nền: chỗ trắng nhất khung phải là nhân vật
            self._la = _ban_do_la(self.hm['co_la']) if self.hm['bong_la'] > 0 else None
        self.ct = int(chan_troi); self.sun = mat_troi; self.nuoc = nuoc
        self.hq = hao_quang; self.bh = bao_hoa
        # nước nền: trời lật + pha xanh dần về gần
        if nuoc:
            hn = H - self.ct
            lat = self.sky[max(0, self.ct - hn):self.ct, LE:LE + W][::-1].astype(np.float32)
            if len(lat) < hn:
                lat = np.concatenate([lat, np.repeat(lat[-1:], hn - len(lat), 0)], 0)
            f = np.linspace(0, 1, hn, dtype=np.float32)[:, None, None] ** 0.7
            xa_, gan_ = _hex(mau_nuoc_xa), _hex(mau_nuoc_gan)
            pha = xa_ * (1 - f) + gan_ * f
            self.nuoc_nen = np.clip(lat * (0.55 - 0.25 * f) + pha * (0.45 + 0.25 * f), 0, 255).astype(np.uint8)
            yy, xx = np.mgrid[0:hn, 0:W].astype(np.float32)
            self._mx, self._my, self._yy = xx, yy, (np.arange(hn, dtype=np.float32))
        # chỉnh màu ấm: LUT từng kênh + đường cong S nhẹ
        x = np.arange(256, dtype=np.float32) / 255.0
        s = x + 0.20 * (x - 0.5) * (1 - np.abs(2 * x - 1))
        lut_b = np.clip((s * 0.94 + 0.02) * 255, 0, 255); lut_g = np.clip((s * 0.99 + 0.012) * 255, 0, 255)
        lut_r = np.clip((s * 1.0 + 0.035 * am) * 255, 0, 255)
        self.lut = np.dstack([lut_b, lut_g, lut_r]).astype(np.uint8).reshape(1, 256, 3)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
        v = np.clip(1 - toi_vien * np.clip(d - 0.35, 0, 1) ** 1.6 * 1.8, 0, 1)
        self.vien = cv2.merge([(v * 255).astype(np.uint8)] * 3)

    def _nuoc(self, khung, t, may_x):
        ct, hn = self.ct, H - self.ct
        w = self.nuoc_nen.copy()
        for l in self.lop:
            if l.refl is not None:
                _ghep(w, l.cat(may_x, l.refl)[ct:], max(0, l.ry0 - ct), max(0, l.ry1 - ct))
        # gợn sóng: lệch ngang theo dòng, mạnh dần về gần
        k = self._yy / hn
        amp = (1.5 + 9 * k ** 1.3)
        lech = (amp * np.sin(self._yy * (0.18 - 0.11 * k) + t * 2.6) + 0.6 * amp * np.sin(self._yy * 0.051 - t * 1.7)).astype(np.float32)
        mx = self._mx + lech[:, None]
        mx += (1.2 * np.sin(self._mx * 0.03 + self._yy[:, None] * 0.2 + t * 3)).astype(np.float32) * k[:, None]
        w = cv2.remap(w, mx, self._my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # vệt nắng lấp lánh dưới mặt trời
        r = np.random.default_rng(int(t * 10))
        sx = self.sun[0] - may_x * 0.05
        lap = np.zeros_like(w)
        for _ in range(34):
            yy = int(abs(r.normal(0, hn * 0.09))) + 3; spread = 18 + yy * 0.45
            xx = int(sx + r.normal(0, spread)); L = int(4 + yy * 0.04 + r.uniform(0, 9))
            cv2.ellipse(lap, (xx, yy), (L, 1), 0, 0, 360, (200, 225, 245), -1, cv2.LINE_AA)
        w = cv2.add(w, cv2.GaussianBlur(lap, (0, 0), 0.8))
        # dải sáng mảnh ở chân trời
        w[:3] = cv2.addWeighted(w[:3], 0.4, np.full_like(w[:3], 245), 0.6, 0)
        khung[ct:] = w

    # ---------------------------------------------------------- hình mới: các lớp ánh sáng (tính ở 1/4 khung cho nhanh)
    def _la_khung(self, t, may_x, Z, tam, rung, dep):
        """Nắng lọt lá ở 1/4 khung theo máy quay; dep: dẹt theo phối cảnh mặt đất (0,34) hoặc trên thân (0,8)."""
        cx, cy = tam; k = 4.0; x0, y0 = (-cx - rung[0]) / Z + cx + may_x, (-cy - rung[1]) / Z + cy
        lx, ly = 9 * math.sin(t * .9) + 4 * math.sin(t * 2.3), 5 * math.sin(t * .7 + 1); q = .62
        M = np.float32([[k / Z * q, .16 * k / Z, x0 * q + lx + 700], [0, k / Z * q / dep, y0 * q / dep + ly + 200]])
        return cv2.warpAffine(self._la, M, (W // 4, H // 4), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)

    def _mo_nen(self, khung, Z):
        s = min(9.0, (Z - 1.0) * 7.5) * self.hm['xoa_phong']; q = cv2.resize(khung, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        return cv2.resize(cv2.GaussianBlur(q, (0, 0), max(.3, s / 2)), (W, H), interpolation=cv2.INTER_LINEAR)

    def _dat_sang(self, khung, t, alpha, bong, may_x, Z, tam, rung):
        """Nhân bóng đổ của nhân vật + bóng lá lên mặt đất, trước khi đặt nhân vật."""
        h = self.hm; h4, w4 = H // 4, W // 4; cx, cy = tam; tr = lambda x, y: (((x - may_x - cx) * Z + cx + rung[0]) / 4, ((y - cy) * Z + cy + rung[1]) / 4)
        toi = np.zeros((h4, w4), np.float32); sy = tr(0, h['san'])[1] if h['san'] is not None else h4 + 9
        if h['bong_la'] > 0 and sy < h4:
            la = 1 - self._la_khung(t, may_x, Z, tam, rung, .34); ram = np.clip((np.arange(h4, dtype=np.float32) - sy) / (10 * Z), 0, 1)[:, None]; toi = la * ram * h['bong_la']
        if h['bong_do'] > 0 and alpha is not None and bong:
            a4 = cv2.resize(alpha, (w4, h4), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; dx, dai = h['do']; sg = -1 if h['huong'][0] > 0 else 1; tong = np.zeros_like(toi)
            for (bx, by, rx, ry, dam) in bong:                   # soi bóng hình nhân vật quanh bàn chân, đổ về phía máy quay, lệch ngược nắng
                X, Y = tr(bx, by); r_ = rx * Z / 4 * 1.75; x0, x1 = int(max(0, X - r_)), int(min(w4, X + r_)); y0, y1 = int(max(0, Y - r_ * 4.2)), int(min(h4, Y + 3))
                if x1 - x0 < 3 or y1 - y0 < 3: continue
                m = np.zeros_like(a4); m[y0:y1, x0:x1] = cv2.dilate(a4[y0:y1, x0:x1], np.ones((1, 2 * int(1 + Z) + 1), np.uint8))      # nở ngang để bóng cẳng chân mảnh không mất: bóng thân nối liền với bàn chân
                M = np.float32([[1, -sg * dx, X - X + sg * dx * Y], [0, -1 / dai, Y + Y / dai]])                          # (khung ra) → (nguồn): lật xuống, xiên ngang
                b = cv2.warpAffine(m, M, (w4, h4), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); b[:max(0, int(Y) - 1)] = 0
                xa = np.clip((np.arange(h4, dtype=np.float32) - Y) / (r_ * 1.6), 0, 1)[:, None]; b = cv2.GaussianBlur(b, (0, 0), 1.0) * (1 - xa) + cv2.GaussianBlur(b, (0, 0), 3.4) * xa
                tong = np.maximum(tong, b * (1 - .55 * xa) * min(1.0, dam * 1.7))
            toi = np.maximum(toi * .9, toi * .45 + tong * h['bong_do'] * 1.35)
        if toi.max() <= 0: return khung
        g = 1 - np.clip(toi, 0, 1)[..., None] * (1 - np.float32(h['mau_bong']))
        g += (np.clip(.5 - toi, 0, .5) * .16 * h['bong_la'] * (toi > 0))[..., None] * np.float32([.6, .9, 1.1])            # chỗ nắng hửng ấm
        return cv2.multiply(khung, cv2.resize(np.clip(g * 200, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR), scale=1 / 200.0)

    def _nv_sang(self, crop, y0, x0, t, may_x, Z, tam, rung, co, mt):
        """Sáng cho lớp nhân vật đã vẽ: bóng lá nhẹ trên thân, ngả theo màu môi trường, viền nắng mảnh có chỗ đậm chỗ nhạt."""
        h = self.hm; al = np.ascontiguousarray(crop[:, :, 3]); hh, ww = al.shape; dx, dy = h['huong']; m3 = lambda q: cv2.merge([q, q, q])
        q4 = (max(1, ww // 4), max(1, hh // 4)); g = np.ones((q4[1], q4[0], 3), np.float32) * (np.float32(mt) * .16 + .84)
        if h['bong_la'] > 0:                                     # bóng lá nhẹ trên thân (tính ở 1/4 khung)
            la = self._la_khung(t + 1.3, may_x, Z, tam, rung, .8)[y0 // 4:y0 // 4 + q4[1], x0 // 4:x0 // 4 + q4[0]]; la = la if la.shape == g.shape[:2] else cv2.resize(la, q4)
            g *= 1 - (np.clip(1 - la, 0, 1) * h['bong_la'] * .26)[..., None] * (1 - np.float32(h['mau_bong']))
        mau = cv2.multiply(np.ascontiguousarray(crop[:, :, :3]), cv2.resize(np.clip(g * 200, 0, 255).astype(np.uint8), (ww, hh), interpolation=cv2.INTER_LINEAR), scale=1 / 200.0)
        if not hasattr(self, '_day'): self._day = np.clip(140 + 115 * np.clip(_nhieu_mem(H, W, 90, 5) * 1.6, -1, 1), 0, 255).astype(np.uint8)
        dich = cv2.warpAffine(al, np.float32([[1, 0, -dx * 4.2 * co], [0, 1, -dy * 4.2 * co]]), (ww, hh), borderMode=cv2.BORDER_REPLICATE)
        v = cv2.multiply(cv2.GaussianBlur(cv2.multiply(al, cv2.bitwise_not(dich), scale=1 / 255.0), (0, 0), 1.15 * co), cv2.resize(self._day[y0:y0 + hh, x0:x0 + ww], (ww, hh)), scale=1.35 / 255)      # viền nắng: mép quay về phía nắng, chỗ đậm chỗ nhạt
        va = cv2.multiply(v, al, scale=1 / 255.0); mau = cv2.add(cv2.multiply(mau, m3(cv2.bitwise_not(va)), scale=1 / 255.0), cv2.merge([cv2.multiply(va, k) for k in (178 / 255, 226 / 255, 1.0)]))
        return np.dstack([mau, al])

    def _khong_khi(self, khung, t, may_x, Z, tam, rung):
        """Tia nắng xiên + bụi nắng bay, cộng sáng ở 1/4 khung."""
        h = self.hm; h4, w4 = H // 4, W // 4; k = .30; cx, cy = tam; ze = 1 + (Z - 1) * k; sx = ((self.sun[0] - may_x * .05 - cx) * ze + cx + rung[0] * k) / 4; sy = ((self.sun[1] - cy) * ze + cy + rung[1] * k) / 4
        cong = np.zeros((h4, w4), np.float32)
        if h['tia'] > 0:
            if not hasattr(self, '_goc'): self._goc = np.mgrid[0:h4, 0:w4].astype(np.float32); self._n1 = _nhieu_mem(4, 512, 9, 8)[0]
            yy, xx = self._goc; a = np.arctan2(yy - sy, xx - sx); d = np.hypot(yy - sy, xx - sx); u = (a * 46 + 256 + 3.0 * math.sin(t * .35)); v = (a * 97 + 256 - t * 1.6)
            n = np.interp(u.ravel() % 511, np.arange(512), self._n1).reshape(h4, w4) + .5 * np.interp(v.ravel() % 511, np.arange(512), self._n1).reshape(h4, w4)
            cong += np.clip(n * 1.5 + .12, 0, 1) * np.exp(-d / 260) * np.clip((d - 14) / 90, 0, 1) * 44 * h['tia'] / .3
        if h['bui'] > 0:
            r = np.random.default_rng(12); diem = np.zeros_like(cong)
            for i in range(int(h['bui'])):
                z = r.uniform(.8, 1.7); px, py, fa = r.uniform(0, 1.3 * W), r.uniform(0, H), r.uniform(0, 6.28); X = ((px + 60 * math.sin(t * .5 + fa) + 16 * t - may_x / z) % (1.3 * W) - .15 * W) / 4; Y = ((py - 22 * t + 30 * math.sin(t * .8 + fa * 2)) % H) / 4
                s = (.5 + .5 * math.sin(t * 2.1 + fa * 3)) * r.uniform(.4, 1); R = r.uniform(.7, 2.4) * (1.5 if z < 1 else 1); cv2.circle(diem, (int(X * 8), int(Y * 8)), int(R * 8), float(150 * s / max(1, R * .75)), -1, cv2.LINE_AA, 3)
            cong += cv2.GaussianBlur(diem, (0, 0), .8)
        m = np.clip(cong[..., None] * (np.float32(h['mau_nang']) / 255), 0, 255).astype(np.uint8)
        return cv2.add(khung, cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR))

    def _don_sang(self, khung, X, Y):
        """Dồn sáng: quanh nhân vật ấm và sáng hơn, ra rìa tối và lạnh dần (mắt tìm chỗ sáng nhất, tương phản nhất)."""
        if not hasattr(self, '_ds'):
            yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32); d = ((xx - W / 4) / (W * .40)) ** 2 + ((yy - H / 4) / (H * .27)) ** 2; self._ds = np.clip(1.06 - .12 * np.clip(d, 0, 2.4) ** 1.15, .72, 1.06)
        g = cv2.warpAffine(self._ds, np.float32([[2, 0, (X - W / 2) / 2 - W / 4 + 0], [0, 2, (Y - H / 2) / 2 - H / 4]]) if False else np.float32([[1, 0, (X - W / 2) / 2], [0, 1, (Y - H / 2) / 2]]), (W // 2, H // 2), borderMode=cv2.BORDER_REPLICATE)
        g = 1 + (g - 1) * self.hm['don_sang']; lanh = np.clip(1 - g, 0, 1)[..., None] * np.float32([.34, .06, -.04])
        return cv2.multiply(khung, cv2.resize(np.clip((g[..., None] + lanh) * 200, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR), scale=1 / 200.0)

    def _nv(self, khung, ve, huong_nang, co_nv, zoom=1.0, tam=(540, 960), rung=(0.0, 0.0), may_x=0.0, z=1.0, t=0.0, bong=()):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        p = 1.0 / z; ze = 1 + (zoom - 1) * p
        c.translate(tam[0] + rung[0] * p, tam[1] + rung[1] * p); c.scale(ze, ze); c.translate(-tam[0] - may_x * p, -tam[1])
        co_nv = co_nv * ze
        ve(c); s.flush()
        a = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)
        ys, xs = np.where(a[:, :, 3] > 0)
        if len(ys):
            p = int(24 * co_nv)
            y0, y1 = max(0, ys.min() - p), min(H, ys.max() + p); x0, x1 = max(0, xs.min() - p), min(W, xs.max() + p)
            if self.hm and z == 1.0:
                if bong:
                    khung[:] = self._dat_sang(khung, t, a[:, :, 3], bong, may_x, zoom, tam, rung)
                mt = cv2.resize(khung[max(0, y0):y1, x0:x1], (8, 8), interpolation=cv2.INTER_AREA).reshape(-1, 3).mean(axis=0); mt = mt / (mt.mean() + 1e-3)
                crop = self._nv_sang(a[y0:y1, x0:x1], y0, x0, t, may_x, zoom, tam, rung, co_nv, mt)
            else:
                crop = to_bong_nhan_vat(a[y0:y1, x0:x1].copy(), huong_nang, co=co_nv, mep_lien=self.mep_lien or MEP_LIEN)
            tam = np.ascontiguousarray(khung[y0:y1, x0:x1]); _ghep(tam, crop); khung[y0:y1, x0:x1] = tam

    def ve(self, t, ve_nhan_vat=None, ve_chu=None, may_x=0.0, zoom=1.0, tam_zoom=(540, 960), bong=(),
           huong_nang=(0.55, -0.85), co_nv=1.0, rung=(0.0, 0.0), ve_truoc=None, ve_xa=()):
        """Dựng 1 khung BGR. ve_nhan_vat(c): nhân vật đứng SAU các lớp 'truoc' (ví dụ trong lòng ghe);
        ve_truoc(c): nhân vật/vật động đứng TRƯỚC mọi lớp. Cả hai đều được tô bóng.
        bong: [(x, y, rx, ry, đậm)] bóng tiếp xúc dưới chân/đáy vật (toạ độ khung).
        ve_xa: [(z, ham)] vật động ở độ sâu z (người trên ghe xa…): đi đúng thị sai của lớp z."""
        Z, tam = max(1.0, zoom), tam_zoom      # zoom < 1 làm lộ mép soi gương → chặn
        x0 = int(round(LE + may_x * 0.04)); x0 = max(0, min(2 * LE, x0))
        khung = np.ascontiguousarray(self.sky[:, x0:x0 + W])
        # lớp xa (z ≥ 3) phần trên chân trời dựng trước nước
        for l in self.lop:
            if l.z >= 3:
                _ghep(khung, l.cat(may_x), l.y0, min(l.y1, self.ct + 40))
        if self.nuoc:
            self._nuoc(khung, t, may_x)
        for l in self.lop:
            if l.z >= 3 and l.y1 > self.ct + 40:
                _ghep(khung, l.cat(may_x), self.ct + 40, l.y1)
        # nền xa + nước đẩy theo máy quay với thị sai nhỏ
        if Z != 1.0 or rung != (0.0, 0.0):
            ze = 1 + (Z - 1) * 0.3; cx, cy = tam
            M = np.float32([[ze, 0, (1 - ze) * cx + rung[0] * 0.3], [0, ze, (1 - ze) * cy + rung[1] * 0.3]])
            khung = cv2.warpAffine(khung, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        gan = Z > 1.12 and self.hm and self.hm['xoa_phong'] > 0
        for l in self.lop:
            if gan and l.z < 1.4:                                # đã xong nền xa: xoá phông theo độ cận trước khi đặt lớp gần
                khung = self._mo_nen(khung, Z); gan = False
            if l.z < 3:
                img, y0, y1 = l.bien(may_x, Z, tam, rung)
                _ghep(khung, img, y0, y1)
        if gan:
            khung = self._mo_nen(khung, Z)
        if self.hm:
            khung = cv2.LUT(khung, self._nen_lut)
        for zz, ham in sorted(ve_xa, key=lambda q: -q[0]):
            self._nv(khung, ham, huong_nang, co_nv * 0.6, Z, tam, rung, may_x, z=zz)
        # bóng tiếp xúc (mềm), theo máy quay
        if bong:
            m = np.zeros((H, W), np.uint8); cx, cy = tam
            for (bx, by, rx, ry, dam) in bong:
                if self.hm: rx, ry, dam = rx * .74, ry * .62, min(1, dam * 1.15)      # bóng tiếp xúc nhỏ và đậm hơn, vì đã có bóng đổ riêng
                bx = (bx - may_x - cx) * Z + cx + rung[0]; by = (by - cy) * Z + cy + rung[1]
                cv2.ellipse(m, (int(bx), int(by)), (int(rx * Z), int(ry * Z)), 0, 0, 360, int(255 * dam), -1, cv2.LINE_AA)
            m = cv2.GaussianBlur(m, (0, 0), (5 if self.hm else 9) * Z)
            k = cv2.merge([255 - (m.astype(np.uint16) * 200 // 255).astype(np.uint8)] * 3)
            khung = cv2.multiply(khung, k, scale=1 / 255.0)
        # nhân vật
        if ve_nhan_vat is not None:
            khung = np.ascontiguousarray(khung); self._nv(khung, ve_nhan_vat, huong_nang, co_nv, Z, tam, rung, may_x, t=t, bong=bong or ((0, -9999, 1, 1, 0),))
        for l in self.truoc:
            img, y0, y1 = l.bien(may_x, Z, tam, rung)
            _ghep(khung, img, y0, y1)
        if ve_truoc is not None:
            khung = np.ascontiguousarray(khung); self._nv(khung, ve_truoc, huong_nang, co_nv, Z, tam, rung, may_x, t=t)
        if self.hm:
            khung = self._khong_khi(khung, t, may_x, Z, tam, rung)
            if self.hm['don_sang'] > 0:
                P = [((b[0] - may_x - tam[0]) * Z + tam[0], (b[1] - b[2] * 1.3 - tam[1]) * Z + tam[1] + rung[1]) for b in bong] or [tam]
                khung = self._don_sang(khung, float(np.clip(np.mean([q[0] for q in P]), 250, 830)), float(np.clip(np.mean([q[1] for q in P]), 700, 1300)))
        # màu + tối viền + hào quang
        khung = cv2.LUT(khung, self.lut)
        if self.bh != 1.0:
            xam = cv2.cvtColor(cv2.cvtColor(khung, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            khung = cv2.addWeighted(khung, self.bh, xam, 1 - self.bh, 0)
        khung = cv2.multiply(khung, self.vien, scale=1 / 255.0)
        if self.hq > 0:
            nho = cv2.resize(khung, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            sang = cv2.subtract(nho, np.full_like(nho, 205))
            sang = cv2.GaussianBlur(sang, (0, 0), 9)
            khung = cv2.add(khung, cv2.resize(cv2.multiply(sang, np.full_like(sang, int(255 * self.hq)), scale=1 / 255.0 * 1.6), (W, H)))
        if self.giay > 0:      # vân giấy + nâng đáy tối (màu nước không có đen đặc)
            f = khung.astype(np.float32)
            f = f * (1 + (self._vg - 1) * self.giay)
            f = f * (1 - 0.035 * self.giay) + np.float32([214, 228, 238]) * 0.035 * self.giay
            khung = np.clip(f, 0, 255).astype(np.uint8)
        if ve_chu is not None:
            b = np.empty((H, W, 4), np.uint8); b[:, :, :3] = khung; b[:, :, 3] = 255
            s = cairo.ImageSurface.create_for_data(memoryview(b.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
            ve_chu(cairo.Context(s)); s.flush()
            khung = np.ascontiguousarray(b[:, :, :3])
        return khung

    def xuat_lop(self, thu_muc):
        """Xuất trời và từng lớp (PNG có nền trong) để xem chiều sâu; tên file ghi z."""
        import os
        os.makedirs(thu_muc, exist_ok=True)
        cv2.imwrite(os.path.join(thu_muc, 'troi.png'), self.sky)
        for i, l in enumerate(self.lop + self.truoc):
            a = l.img.astype(np.float32); al = a[:, :, 3:4] / 255.0
            out = np.concatenate([np.where(al > 0, a[:, :, :3] / np.maximum(al, 1e-3), 0), a[:, :, 3:4]], 2)
            cv2.imwrite(os.path.join(thu_muc, f'lop{i:02d}_z{l.z:.2f}.png'), np.clip(out, 0, 255).astype(np.uint8))


def khung_may(diem, vi_tri=(540, 1100), zoom=1.0, rung=(0.0, 0.0)):
    """Đặt máy quay theo nhân vật: điểm 'diem' (toạ độ cảnh) hiện ở 'vi_tri' trên khung, phóng 'zoom'.
    Trả về dict để truyền thẳng vào Canh.ve(**...). Nội suy diem/vi_tri/zoom theo thời gian = máy quay
    lia, đẩy vào, kéo ra mượt; các lớp tự có thị sai theo độ sâu."""
    fx, fy = diem; sx, sy = vi_tri
    return dict(may_x=fx - sx, zoom=zoom, tam_zoom=(sx, sy), rung=(rung[0], -(fy - sy) * zoom + rung[1]))


def phu_dem(img, diem_sang=None, ban_kinh=380, manh=1.0):
    """Biến khung chiều tà thành ĐÊM (trích dem() của Tập 8, Xưởng 23/12): ám xanh tối, quầng đèn ấm quanh diem_sang
    (toạ độ trên khung, đã qua máy quay; None = không quầng). manh 0..1 trộn với khung gốc. Gọi trước hau_ky/ve_chu_len."""
    f0 = img.astype(np.float32)
    f = f0 * np.float32([0.74, 0.55, 0.48]) + np.float32([18, 6, 0])
    if diem_sang is not None:
        x, y = diem_sang; h, w = img.shape[:2]
        yy, xx = np.mgrid[0:h:8, 0:w:8].astype(np.float32)
        q = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * float(ban_kinh) ** 2))
        q = cv2.resize(q, (w, h))[..., None]
        f = f * (1 + 0.6 * q) + q * np.float32([0, 22, 48])
    if manh < 1:
        f = f0 + (f - f0) * manh
    return np.clip(f, 0, 255).astype(np.uint8)
