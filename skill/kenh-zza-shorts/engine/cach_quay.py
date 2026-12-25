"""CÁCH QUAY VÀ CHIA CẢNH (Lớp cách quay 24/12): bộ kiểu máy quay, chuyển cảnh, chia ô để các tập không còn giống nhau.
Vì sao có: đo Tập 8–12 thấy tập nào cũng mở bằng TUA LẠI, máy trôi chậm phần lớn thời gian, chỉ một góc nhìn ngang tầm mắt, chuyển cảnh chỉ cắt thẳng.

    import cach_quay as CQ
Bốn nhóm (ảnh vào và ra đều là khung BGR 1080×1920; mức 0 trả lại đúng ảnh cũ; CHỮ luôn vẽ SAU cùng bằng nang_cap.ve_chu_len):
  1. ĐƯỜNG MÁY (trả về cam cho Canh.ve): may_dap · chong_mat · tay_cam · bam_theo · nhoe (nhoè theo chính đường máy)
  2. GÓC NHÌN (sửa ảnh đã vẽ): nghieng · goc_thap · goc_cao · mat_ca · lo_nhin · qua_vat · vach_toc · nen_tren, non_tren, nep_tren (nhìn từ trên xuống)
  3. CHUYỂN CẢNH: chuyen('vut' | 'xuyen' | 'khep' | 'non_lan' | 'khop' | 'xe' | 'day' | 'xoay', A, B, k)
  4. CHIA CẢNH, THỜI GIAN: chia_o · o_phu · tam_anh · doi_toc · nac
Chọn kiểu theo truyện và tránh trùng tập trước (đứng trong engine/):
    python3 cach_quay.py goi_y mo_phim hoang doi_dau        # gợi ý theo tình huống, bỏ kiểu hai tập gần nhất đã dùng
    python3 -I cach_quay.py kiem epNN_ten.py                # đọc file tập dạng văn bản, báo kiểu trùng tập trước
    python3 cach_quay.py do video.mp4                       # đo máy đứng / trôi chậm / nhanh, số lần cắt
    python3 -I cach_quay.py ghi 13 epNN_ten.py              # tập xong: ghi các kiểu đã dùng vào sổ"""
import json, math, os, sys

W, H, FPS = 1080, 1920, 30
SO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cach_quay_da_dung.json')

# tên: (nhóm, tình huống hợp, dùng thế nào cho đúng, đừng)
KIEU = {
    'lo_nhin':   ('góc nhìn', ('mo_phim', 'rinh', 'phat_hien'), 'nhìn qua ống nhòm, lỗ khoá: khán giả thành người đang rình; giữ 1–1,5 giây, cho máy giật nhẹ theo tay', 'không dùng quá một lần mỗi tập'),
    'mat_ca':    ('góc nhìn', ('mo_phim', 'hoang', 'ganh_dua', 'nhin_thang'), 'mặt dí sát ống kính, phồng to ở giữa; mức 0,35–0,6; hợp mặt xấu, mặt tham ăn, bị vật to nhìn', 'không dùng khi cần đọc chữ trong cảnh'),
    'tu_tren':   ('góc nhìn', ('rinh', 'ruot_duoi', 'dong_nguoi'), 'nhìn từ trên xuống: cái nón thành vòng tròn đi rón rén; người xem thấy trước chỗ nguy hiểm', 'phải có cảnh ngang cho thấy ai là ai TRƯỚC đó'),
    'goc_thap':  ('góc nhìn', ('oai', 'doi_thu_to', 'quyet_tam'), 'máy sát đất ngước lên: cho nhân vật đứng SÁT CHÂN TRỜI (chân y ≈ mép đất + 60) để phía sau toàn trời và tán cây; cao trên 45% khung; hợp lúc ra oai ngay trước khi thất bại', 'không dùng cho cảnh buồn'),
    'goc_cao':   ('góc nhìn', ('that_bai', 'nho_be'), 'nhìn chúi xuống: đầu to, chân bé; hợp lúc ngơ ngác, bị mắng, nằm bẹp', ''),
    'nghieng':   ('góc nhìn', ('hoang', 'nghi_ngo', 'am_muu'), 'khung nghiêng 6–12 độ khi có gì sai sai; trả về thẳng ĐÚNG lúc hiểu ra', 'không nghiêng cả tập, mỗi tập 1–2 chỗ'),
    'qua_vat':   ('góc nhìn', ('rinh', 'noi_chuyen', 'ganh_dua'), 'quay qua lá, qua vai, qua cái thau ở sát máy: lấp phần đất trống dưới khung và có chiều sâu', 'vật che không quá 35% khung, không che mặt người nói'),
    'may_dap':   ('đường máy', ('phat_hien', 'hoang', 'khoe_vat'), 'dập vào theo phách: toàn → vừa → cận, mỗi nấc 4 khung rồi khựng; thay cho phóng chậm', 'tối đa 3 nấc, đừng thêm rung ở nấc đầu'),
    'chong_mat': ('đường máy', ('hoang', 'hieu_ra'), 'nhân vật giữ nguyên cỡ, nền lao tới: khoảnh khắc “thôi chết rồi”; 0,6–1 giây', 'chỉ một lần mỗi tập, đúng chỗ đảo truyện'),
    'tay_cam':   ('đường máy', ('ruot_duoi', 'hoang', 'rinh'), 'máy cầm tay rung mềm khi chạy, thở; mức 1 rình, 2,5 rượt đuổi', 'không dùng cho cảnh yên'),
    'bam_theo':  ('đường máy', ('ruot_duoi', 'bay_nhay'), 'máy bám trễ sau nhân vật đang chạy hoặc bay, dừng gấp thì máy vọt lố rồi quay lại', ''),
    'vut':       ('chuyển cảnh', ('ruot_duoi', 'noi_hai_noi', 'phan_ung'), 'quất máy sang nơi khác, nhoè 6–8 khung giấu chỗ cắt; hướng quất cùng hướng nhân vật nhìn', 'không quá 2 lần mỗi tập'),
    'xuyen':     ('chuyển cảnh', ('hoang', 'vao_trong'), 'lao thẳng vào miệng, vào lỗ, vào mắt rồi ra cảnh sau', ''),
    'khep':      ('chuyển cảnh', ('ket_phim', 'cu_duoi'), 'màn khép hình tròn, hình nón quanh mặt; khựng lại nửa giây cho cú đuôi rồi khép hẳn', 'chỉ ở cuối phim hoặc cuối màn'),
    'non_lan':   ('chuyển cảnh', ('nhay_thoi_gian', 'noi_hai_noi'), 'nón lá khổng lồ lăn ngang màn hình, sau nó là cảnh mới: dấu riêng của kênh', 'một lần mỗi tập'),
    'khop':      ('chuyển cảnh', ('nhay_thoi_gian', 'so_sanh'), 'hai vật tròn chồng khít nhau: trái xoài thành mặt Hạt Gạo, mặt trăng thành cái nón', 'hai vật phải cùng dáng'),
    'xe':        ('chuyển cảnh', ('mong_vo', 'lat_keo'), 'xé tờ giấy: cảnh mơ mộng rách đôi, sự thật nằm dưới', ''),
    'day':       ('chuyển cảnh', ('ganh_dua', 'so_sanh', 'dien_bien'), 'cảnh sau đẩy cảnh trước ra theo phách, hợp chuỗi thử nhiều lần', ''),
    'xoay':      ('chuyển cảnh', ('choang', 'nhay_thoi_gian'), 'khung quay tít một vòng rồi dừng ở cảnh mới; hợp lúc bị đập trúng đầu', 'không dùng liền sau nghieng'),
    'chia_o':    ('chia cảnh', ('doi_dau', 'ganh_dua', 'phan_ung', 'mo_phim'), 'ô truyện tranh rơi vào từng phách: mắt người này, mắt người kia, vật đang tranh', 'mỗi ô chỉ MỘT thứ, giữ đủ 0,8 giây sau ô cuối'),
    'o_phu':     ('chia cảnh', ('phan_ung', 'nghi_ngo'), 'ô tròn nhỏ hiện mặt người đang chứng kiến, cảnh chính vẫn chạy', 'đừng đè lên chữ hay cột nút YouTube'),
    'tam_anh':   ('thời gian', ('gioi_thieu', 'xau_ho', 'cu_duoi', 'mo_phim'), 'tách! đứng hình thành tấm ảnh dán, ghi tên hoặc lời chê; hợp lúc mặt xấu nhất', 'giữ 0,7–1 giây'),
    'doi_toc':   ('thời gian', ('bay_nhay', 'hut'), 'nhanh → chậm 0,3–0,5 giây ở đỉnh → nhanh gấp đôi vào cú va; thay cho chậm đều', 'mỗi tập chỉ MỘT lần chậm'),
    'nac':       ('thời gian', ('rinh', 'nhay_mua'), 'chuyển động giật từng nấc theo phách, như đi rón rén', ''),
    'vach_toc':  ('góc nhìn', ('quyet_tam', 'hoang', 'bay_nhay'), 'vạch dồn vào mặt lúc quyết tâm hoặc sốc, 0,3–0,6 giây', ''),
    'mo_tua_lai': ('mở phim', ('mo_phim',), 'chớp trước cú hoảng rồi TUA LẠI', 'Tập 8 đến 12 đều dùng: nghỉ ít nhất 5 tập'),
}
TINH_HUONG = sorted({q for k in KIEU.values() for q in k[1]})


def _lib():
    global np, cv2, cairo
    import numpy as np, cv2, cairocffi as cairo


if not (__name__ == '__main__' and sys.argv[1:2] and sys.argv[1] in ('goi_y', 'kiem', 'ghi')):
    _lib()


def kep(x, a=0.0, b=1.0): return min(b, max(a, x))
def em(x): x = kep(x); return x * x * (3 - 2 * x)
def dap(x, qua=1.6):
    """0 → 1, tới đích ở khoảng 60% thời gian rồi vọt lố nhẹ và về: cảm giác dập, không trôi."""
    x = kep(x) - 1; return x * x * ((qua + 1) * x + qua) + 1
def _nua(img): return cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
def _goi(A): return A() if callable(A) else A


# =================================================================== 1. ĐƯỜNG MÁY (cam = dict cho Canh.ve)
def may_dap(t, moc, nhanh=.13, qua=1.4):
    """Máy dập theo nấc: đứng yên ở mỗi mốc, tới giây của mốc sau thì dập sang trong `nhanh` giây rồi khựng.
    moc: cùng dạng BC.may, vd [BC.co_canh(0, 'toan', …), BC.co_canh(.5, 'vua', …), BC.co_canh(1, 'can', …)]. Giây ghi là lúc BẮT ĐẦU dập."""
    import anh_sang as AS
    i = max([0] + [j for j, m in enumerate(moc) if m[0] <= t]); b = moc[i]
    if i == 0: return AS.khung_may(b[1], b[2], max(1.0, b[3]))
    a = moc[i - 1]; k = dap((t - b[0]) / nhanh, qua); f = lambda p, q: p + (q - p) * k
    return AS.khung_may((f(a[1][0], b[1][0]), f(a[1][1], b[1][1])), (f(a[2][0], b[2][0]), f(a[2][1], b[2][1])), max(1.0, a[3] * (b[3] / a[3]) ** k))


def chong_mat(k, x, y, vi_tri=(540, 1080), z0=1.15, z1=2.3):
    """Chóng mặt (dolly zoom): (x, y) là điểm giữa thân nhân vật trong cảnh. Trả về (cam, co): vẽ nhân vật với cỡ s·co, đứng quanh đúng điểm (x, y),
    thì trên khung nhân vật giữ nguyên cỡ còn nền lao tới. k 0..1.
    Nhân vật đặt theo CHÂN nên chân phải dời theo co, không thì tụt xuống: giữa thân ở y - .75*s thì vẽ D.ve(c, ten, x, y - .75*s + .75*s*co, s*co, …).
        cam, co = CQ.chong_mat(CQ.em(t / .8), gx, gy - .72 * s);  gao2(c, gx, gy - .72 * s, s * co, …)"""
    import anh_sang as AS
    z = z0 * (z1 / z0) ** kep(k); return AS.khung_may((x, y), vi_tri, z), z0 / z


def tay_cam(t, manh=1.0):
    """Lắc tay mềm (nhiều sóng lệch nhau, không phải rung va đập): cộng vào rung của BC.may."""
    f = lambda a: math.sin(t * 2.1 + a) * 5 + math.sin(t * 5.3 + a * 2.3) * 3 + math.sin(t * 9.7 + a * 3.1) * 1.4
    return f(0) * manh, f(1.9) * manh * .8


def bam_theo(t, ham, zoom=1.6, vi_tri=(540, 1100), tre=.16, don=.10):
    """Máy bám nhân vật có độ trễ: ham(t) → (x, y) điểm cần bám trong cảnh. tre: trễ (giây), don: nhìn đón về phía trước (giây).
    Nhân vật dừng gấp thì máy lố rồi quay lại. Bọc BC.kep_may() hoặc BC.giu_khung() bên ngoài để không lộ mép nền."""
    import anh_sang as AS
    n, tx, ty, tw = 8, 0, 0, 0
    for i in range(n):
        w = 1 - i / n; a, b = ham(t - tre * 2 * i / n); tx += a * w; ty += b * w; tw += w
    x, y = tx / tw, ty / tw; a1, b1 = ham(t); a0, b0 = ham(t - .05); x += (a1 - a0) / .05 * don; y += (b1 - b0) / .05 * don * .4
    return AS.khung_may((x, y), vi_tri, zoom)


def _net_thang(img, dx, dy):
    L = math.hypot(dx, dy)
    if L < 3: return img
    nho = L > 26; a = _nua(img) if nho else img; q = .5 if nho else 1.0; n = max(3, int(L * q)) | 1; k = np.zeros((n, n), np.float32); m = n // 2; ux, uy = dx / L * m, dy / L * m
    cv2.line(k, (int(round(m - ux)), int(round(m - uy))), (int(round(m + ux)), int(round(m + uy))), 1.0, 1, cv2.LINE_AA); k /= k.sum()
    a = cv2.filter2D(a, -1, k, borderType=cv2.BORDER_REFLECT); return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR) if nho else a


def _net_toa(img, ty_le, tam=(540, 960)):
    """Nhoè toả tròn quanh tam: ty_le = phần phóng thêm trong một khung (0,08 = 8%)."""
    if abs(ty_le) < .012: return img
    a = _nua(img); n = 9; o = np.zeros(a.shape, np.float32); cx, cy = tam[0] / 2, tam[1] / 2
    for i in range(n):
        s = 1 + abs(ty_le) * i / (n - 1); o += cv2.warpAffine(a, np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]]), (W // 2, H // 2), borderMode=cv2.BORDER_REFLECT)
    o = cv2.resize((o / n).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR); yy, xx = np.ogrid[0:H:8, 0:W:8]; d = np.hypot(xx - tam[0], yy - tam[1]) / 700
    m = cv2.resize(np.clip(d * 1.5 - .15, 0, 1).astype(np.float32), (W, H))[..., None]; return (img * (1 - m) + o * m).astype(np.uint8)      # giữa rõ, rìa nhoè


def nhoe(img, ham_may, t, man=.6):
    """Nhoè chuyển động theo CHÍNH đường máy: ham_may(t) → cam. Máy đứng yên thì ảnh giữ nguyên, máy quất thì nhoè đúng hướng. man: độ mở màn trập."""
    from boi_canh import proj
    a, b = ham_may(t - 1 / FPS), ham_may(t); x, y = (540 - b['tam_zoom'][0] - b['rung'][0]) / b['zoom'] + b['tam_zoom'][0] + b['may_x'], (960 - b['tam_zoom'][1] - b['rung'][1]) / b['zoom'] + b['tam_zoom'][1]
    p, z = proj(a, x, y), b['zoom'] / a['zoom'] - 1
    img = _net_thang(img, (540 - p[0]) * man, (960 - p[1]) * man) if math.hypot(540 - p[0], 960 - p[1]) * man > 14 else img
    return _net_toa(img, z * man, b['tam_zoom'])


# =================================================================== 2. GÓC NHÌN (sửa ảnh đã vẽ)
def _bien(img, M, vien=None): return cv2.warpAffine(img, np.float32(M), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT if vien is None else cv2.BORDER_CONSTANT, borderValue=vien or 0)


def nghieng(img, do, tam=None):
    """Nghiêng khung `do` độ (dương: nghiêng phải), tự phóng vừa đủ để không lộ mép: 6° phóng 1,18 lần, 10° phóng 1,29 lần. Chừa chỗ khi đặt máy.
    tam=(x, y): đưa điểm đó về giữa khung rồi xoay (xoay hẳn 40–60° cho mặt người đang nằm thành ngay ngắn trong một ô); phần thiếu soi gương."""
    if abs(do) < .05: return img
    a = math.radians(do); s = math.cos(a) + H / W * abs(math.sin(a)); co, si = math.cos(a) * s, math.sin(a) * s; cx, cy = tam or (540, 960)
    M = [[co, -si, 540 - co * cx + si * cy], [si, co, 960 - si * cx - co * cy]]; return _bien(img, M)


def _hinh_thang(img, k, tren):
    """Phối cảnh: k 0..0,5; tren=True: phần TRÊN to ra (nhìn chúi), False: phần DƯỚI to ra (nhìn ngước)."""
    if k < .01: return img
    d = W * k / 2; nguon = [(d, 0), (W - d, 0), (W, H), (0, H)] if tren else [(0, 0), (W, 0), (W - d, H), (d, H)]
    M = cv2.getPerspectiveTransform(np.float32(nguon), np.float32([(0, 0), (W, 0), (W, H), (0, H)])); return cv2.warpPerspective(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def goc_thap(img, k=.34):
    """Máy sát đất ngước lên: chân to, đầu thon. Quan trọng nhất là chân trời phải THẤP: vẽ nhân vật đứng sát mép đất xa (san_vuon, vuon_xoai: chân y ≈ 1300 thay vì 1600),
    phóng khoảng 2 lần, chân hiện ở y 1600–1750 trên khung. Đứng giữa sân như cũ thì sau lưng toàn đất, không ra góc thấp."""
    return _hinh_thang(img, k, False)
def goc_cao(img, k=.34):
    """Máy trên cao chúi xuống: đầu to, chân bé, nhân vật trông tội nghiệp."""
    return _hinh_thang(img, k, True)


def mat_ca(img, manh=.45, tam=(540, 1000), r=1150):
    """Ống kính mắt cá: vùng quanh tam phồng to 1/(1 - manh) lần, mép khung giữ nguyên. manh 0,35–0,6."""
    if manh < .01: return img
    yy, xx = np.mgrid[0:H // 4 + 1, 0:W // 4 + 1].astype(np.float32) * 4; dx, dy = xx - tam[0], yy - tam[1]; q = np.minimum(1, np.hypot(dx, dy) / r); f = 1 - manh * (1 - q * q) ** 1.5
    phong = lambda a: cv2.resize(a, ((W // 4 + 1) * 4, (H // 4 + 1) * 4), interpolation=cv2.INTER_LINEAR)
    # lưới 1/4: dựng lại toạ độ đúng tâm điểm ảnh bằng remap tuyến tính
    luoi = np.dstack([tam[0] + dx * f, tam[1] + dy * f]); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32) / 4, np.arange(H, dtype=np.float32) / 4); m = cv2.remap(luoi, gx, gy, cv2.INTER_LINEAR)
    return cv2.remap(img, m[..., 0], m[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _ve_len(img, ve):
    from nang_cap import ve_chu_len
    return ve_chu_len(img, ve)


def duong_hinh(c, hinh, x, y, r):
    """Thêm đường viền hình vào c (chưa tô): 'tron' | 'non' | 'sao' | 'tim' | 'o_khoa' | 'ong_nhom'. r: bán kính gần đúng."""
    if hinh == 'tron': c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi)
    elif hinh == 'non':                                  # nón lá: đỉnh nhọn, vành cong
        c.move_to(x, y - r); c.curve_to(x + r * .35, y - r * .55, x + r * .9, y + r * .05, x + r * 1.25, y + r * .42); c.curve_to(x + r * .7, y + r * .85, x - r * .7, y + r * .85, x - r * 1.25, y + r * .42); c.curve_to(x - r * .9, y + r * .05, x - r * .35, y - r * .55, x, y - r); c.close_path()
    elif hinh == 'sao':
        for i in range(10): a = -math.pi / 2 + i * math.pi / 5; q = r * 1.25 if i % 2 == 0 else r * .62; (c.move_to if i == 0 else c.line_to)(x + q * math.cos(a), y + q * math.sin(a))
        c.close_path()
    elif hinh == 'tim': c.move_to(x, y + r); c.curve_to(x - r * 1.9, y - r * .1, x - r * .9, y - r * 1.35, x, y - r * .5); c.curve_to(x + r * .9, y - r * 1.35, x + r * 1.9, y - r * .1, x, y + r); c.close_path()
    elif hinh == 'o_khoa': c.new_sub_path(); c.arc(x, y - r * .35, r * .62, math.radians(118), math.radians(62) + 2 * math.pi); c.line_to(x + r * .55, y + r * 1.1); c.line_to(x - r * .55, y + r * 1.1); c.close_path()
    elif hinh == 'ong_nhom':                             # hai vòng tròn dính nhau
        d = r * .62; a = math.acos(min(1, d / r)); c.new_sub_path(); c.arc(x - d, y, r, a, 2 * math.pi - a); c.arc(x + d, y, r, math.pi + a, math.pi - a + 2 * math.pi); c.close_path()
    else: raise ValueError(hinh)


def lo_nhin(img, hinh='ong_nhom', x=540, y=900, r=440, mau=(.07, .05, .06), phong=.22):
    """Nhìn qua lỗ: ngoài lỗ tối, mép mềm, trong lỗ hơi phồng như thấu kính. Ống nhòm r 430–460 (tràn hai mép khung cho đỡ đen), lỗ khoá r 480–560, tròn r 440."""
    img = mat_ca(img, phong, (x, y), r * 1.7)
    def ve(c):
        for i in range(5, -1, -1):
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-10, -10, W + 20, H + 20); duong_hinh(c, hinh, x, y, r - 7 * i); c.set_source_rgba(*mau, 1.0 if i == 0 else .20); c.fill()
        c.set_fill_rule(cairo.FILL_RULE_WINDING); duong_hinh(c, hinh, x, y, r); c.set_source_rgba(.45, .36, .30, 1); c.set_line_width(9); c.stroke()
    return _ve_len(img, ve)


def qua_vat(img, ve, mo=9.0, dam=1.0):
    """Quay qua vật sát máy: ve(c) vẽ vật theo toạ độ KHUNG (lá, vai, vành thau); vật bị nhoè và tối hơn vì ở quá gần. Cho vật trôi ngược hướng máy để có chiều sâu."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2); c = cairo.Context(s); c.scale(.5, .5); ve(c); s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H // 2, W // 2, 4)
    if not a[..., 3].any(): return img
    if mo > 0: a = cv2.GaussianBlur(a, (0, 0), mo / 2)
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32); al = a[..., 3:] / 255 * dam
    return np.clip(img * (1 - al) + a[..., :3] * .82 * dam, 0, 255).astype(np.uint8)


def la_gan(c, t=0.0, phia=(-1, 1), y=1920, cao=820, mau=('#2f5a2a', '#4d8335', '#1f4420'), so=8, lech=0.0):
    """Cụm lá, cỏ to sát máy ở hai góc dưới: dùng trong qua_vat để lấp đất trống. phia: -1 trái, 1 phải; lech: trôi ngang."""
    from core import rgb
    for sd in phia:
        gx = (0 if sd < 0 else W) + lech
        for i in range(so):
            a = (-.95 + 1.5 * i / so) * -sd + .05 * math.sin(t * 1.3 + i); L = cao * (.62 + .38 * math.sin(i * 2.3 + 1) ** 2); x0 = gx + sd * -40 * (i % 3); tx, ty = x0 + L * math.sin(a), y + 60 - L * math.cos(a); r = 66 + 18 * (i % 2)
            c.move_to(x0 - r, y + 80); c.curve_to(x0 - r * .8, y - L * .45, tx - r * .3, ty + L * .25, tx, ty); c.curve_to(tx + r * .5, ty + L * .3, x0 + r * 1.2, y - L * .4, x0 + r, y + 80); c.close_path(); c.set_source_rgba(*rgb(mau[i % len(mau)])); c.fill()


def vach_toc(img, k, tam=(540, 1000), r=430, mau=(1, 1, 1), n=46, t=0.0, a=.85):
    """Vạch dồn vào tâm kiểu truyện tranh. k 0..1: độ dày; r: vùng giữa để trống cho mặt."""
    if k <= .01: return img
    q = int(t * 12)
    def ve(c):
        c.set_source_rgba(*mau, a * kep(k))
        for i in range(n):
            g = 2 * math.pi * (i + .5 * math.sin(i * 7.1 + q)) / n; rr = r * (1.0 + .32 * (.5 + .5 * math.sin(i * 3.7 + q * 2.1))) + (1 - kep(k)) * 500; w = (.012 + .016 * (.5 + .5 * math.sin(i * 5.3 + q))); R = 1500
            c.move_to(tam[0] + rr * math.cos(g), tam[1] + rr * 1.25 * math.sin(g)); c.line_to(tam[0] + R * math.cos(g - w), tam[1] + R * math.sin(g - w)); c.line_to(tam[0] + R * math.cos(g + w), tam[1] + R * math.sin(g + w)); c.close_path(); c.fill()
    return _ve_len(img, ve)


# ------------------------------------------------------------------ nhìn từ trên xuống
def non_tren(c, x, y, r, rot=0.0, bong=(0.0, 0.0)):
    """Nón lá nhìn từ trên: vòng tròn rơm có nan toả, vòng tre, chóp hơi lệch theo hướng nghiêng `bong` (-1..1)."""
    from core import rgb
    px, py = x + bong[0] * r * .25, y + bong[1] * r * .25; g = cairo.RadialGradient(px - r * .15, py - r * .2, r * .02, x, y, r); g.add_color_stop_rgba(0, *rgb('#fff0b0')); g.add_color_stop_rgba(.35, *rgb('#f3cc62')); g.add_color_stop_rgba(1, *rgb('#cf9a34'))
    c.new_path(); c.arc(x, y, r, 0, 2 * math.pi); c.set_source(g); c.fill(); c.set_line_cap(1)
    for i in range(36): a = rot + i * math.pi / 18; c.move_to(px + r * .06 * math.cos(a), py + r * .06 * math.sin(a)); c.line_to(x + r * .985 * math.cos(a), y + r * .985 * math.sin(a)); c.set_source_rgba(.55, .36, .10, .34 if i % 2 else .55); c.set_line_width(max(1.2, r * .010)); c.stroke()
    for i in range(1, 7): q = i / 7; c.arc(px + (x - px) * q, py + (y - py) * q, r * q, 0, 2 * math.pi); c.set_source_rgba(.58, .38, .12, .50); c.set_line_width(max(1.4, r * .013)); c.stroke()
    c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(.32, .22, .16, 1); c.set_line_width(max(4, r * .045)); c.stroke(); c.arc(px, py, r * .05, 0, 2 * math.pi); c.set_source_rgba(.55, .36, .12, 1); c.fill()


def chan_tren(c, x, y, r, huong, buoc):
    """Hai bàn chân (và tay nếu cần) thò ra dưới nón khi nhìn từ trên. huong: góc đi (radian); buoc: -1..1 chân nào đang bước."""
    ux, uy = math.cos(huong), math.sin(huong)
    for sd in (-1, 1): d = r * (.98 + .30 * buoc * sd); w = sd * r * .36; c.save(); c.translate(x + ux * d * (1 if buoc * sd > 0 else .55) - uy * w, y + uy * d * (1 if buoc * sd > 0 else .55) + ux * w); c.rotate(huong); c.scale(r * .26, r * .15); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_source_rgba(.32, .22, .16, 1); c.fill()


def nep_tren(c, x, y, r, rot=0.0, t=0.0):
    """Hạt Nếp ngủ ngửa nhìn từ trên: mặt tròn hướng lên trời, khăn rằn trên trán, mắt nhắm, bụng phập phồng."""
    import dieu_nhay as D
    c.save(); c.translate(x, y); c.rotate(rot); q = 1 + .03 * math.sin(t * 3); D.ve(c, 'nep', 0, r * 1.62, r * 2.25, D.P(sq=q, tay=((-62, 6), (62, 6)), chan=((-26, 6), (26, 6))), 'vui', (0, 0), 1.0, ('khan',), t); c.restore()


_NEN = {}
def nen_tren(mau=('#d3b180', '#b98f58'), co=('#6f9a3c', '#8fb450', '#557f32'), x0=0.0, y0=0.0, seed=4, bong_la=.30):
    """Mặt đất nhìn từ trên (nền cho cảnh từ trên xuống), rộng 1080×1920, trượt được bằng x0, y0 (lặp vòng, 1620×2400). Trả về ảnh BGR."""
    import anh_sang as AS; from core import rgb
    khoa = (mau, co, seed, bong_la)
    if khoa not in _NEN:
        w, h = 1620, 2400; r = np.random.default_rng(seed); vong = lambda n, s: cv2.GaussianBlur(np.tile(r.normal(0, 1, (h // n, w // n)).astype(np.float32), (3, 3)), (0, 0), s)
        def on(n, s): a = vong(n, s); a = a[h // n:2 * (h // n), w // n:2 * (w // n)]; return cv2.resize(a / (a.std() + 1e-6), (w, h), interpolation=cv2.INTER_CUBIC)
        k = np.clip(.5 + .22 * on(20, 6) + .10 * on(6, 3), 0, 1)[..., None]; a_, b_ = (np.float32(rgb(m)[2::-1]) * 255 for m in mau); nen = a_ * (1 - k) + b_ * k; nen *= (1 + .035 * on(2, .8))[..., None]
        la = np.clip(on(12, 3.2) * .9 - .25, 0, 1)[..., None] * bong_la; nen = nen * (1 - la * np.float32([.42, .58, .66]))
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
        for i in range(120):                                                                     # khóm cỏ toả tròn (nhìn từ trên), sỏi có bóng
            x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(12, 34)
            for ox in (-w, 0, w):
                for oy in (-h, 0, h):
                    if not (-60 < x + ox < w + 60 and -60 < y + oy < h + 60): continue
                    if i % 3:
                        for j in range(9): g = j * .7 + i; c.move_to(x + ox, y + oy); c.line_to(x + ox + q * math.cos(g), y + oy + q * math.sin(g)); c.set_source_rgba(*rgb(co[(i + j) % len(co)])[:3], .9); c.set_line_width(4.5); c.set_line_cap(1); c.stroke()
                    else: c.save(); c.translate(x + ox + 4, y + oy + 5); c.scale(q * .55, q * .42); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(.25, .16, .10, .35); c.fill(); c.save(); c.translate(x + ox, y + oy); c.scale(q * .55, q * .42); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(.78, .70, .60, 1); c.fill()
        s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(h, w, 4).astype(np.float32); al = a[..., 3:] / 255; _NEN[khoa] = np.clip(nen * (1 - al) + a[..., :3], 0, 255).astype(np.uint8)
    a = _NEN[khoa]; h, w = a.shape[:2]; ix, iy = int(x0) % w, int(y0) % h; return np.ascontiguousarray(np.take(np.take(a, np.arange(iy, iy + H) % h, 0), np.arange(ix, ix + W) % w, 1))


# =================================================================== 3. CHUYỂN CẢNH
def chuyen(kieu, A, B, k, **o):
    """Khung chuyển từ A sang B, k 0..1 (0 = đúng A, 1 = đúng B). A, B: ảnh hoặc hàm không tham số (chỉ gọi khi cần vẽ).
    Trong SCENES: để cảnh sau gánh phần chuyển, vd  if t < .3: return CQ.chuyen('vut', lambda: canh_truoc(cuối), lambda: canh_nay(t), t / .3)
    vut(huong='trai'|'phai'|'len'|'xuong'): 0,23–0,3 giây · xuyen(tam): 0,3 · khep(hinh, tam_a, tam_b): 0,6–1 · non_lan(huong=1): 0,5–0,6
    khop(a=(x, y, r), b=(x, y, r)): 0,4 · xe: 0,5 · day(huong): 0,2–0,27 · xoay(vong=1): 0,4"""
    k = kep(k)
    if k <= 0: return _goi(A)
    if k >= 1: return _goi(B)
    if kieu in ('vut', 'day'):
        ux, uy = {'trai': (-1, 0), 'phai': (1, 0), 'len': (0, -1), 'xuong': (0, 1)}[o.get('huong', 'trai')]
        if kieu == 'vut':                                    # A và B đặt cạnh nhau như một cảnh dài, máy quất qua: chỗ nối nằm trong vệt nhoè
            q = 4 * k ** 3 if k < .5 else 1 - 4 * (1 - k) ** 3; v = 4 * min(k, 1 - k) ** 2; L = W if ux else H; tr = np.zeros((H, W, 3), np.uint8); r = int(round(q * L)); a = _goi(A) if q < .995 else None; b = _goi(B) if q > .005 else None
            for im, p in ((a, r), (b, r - L)):               # p: đã trượt bao nhiêu theo hướng đi
                if im is None: continue
                M = np.float32([[1, 0, ux * p], [0, 1, uy * p]]); tr = cv2.add(tr, cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_NEAREST))
            return _net_thang(tr, ux * 460 * v ** .8, uy * 460 * v ** .8)
        q = dap(k, 1.1); a, b = _goi(A), _goi(B); return cv2.add(_bien(a, [[1, 0, ux * W * q], [0, 1, uy * H * q]], (0, 0, 0)), _bien(b, [[1, 0, ux * W * (q - 1)], [0, 1, uy * H * (q - 1)]], (0, 0, 0))) if q <= 1 else _bien(b, [[1, 0, ux * W * (q - 1)], [0, 1, uy * H * (q - 1)]])
    if kieu == 'xuyen':                                      # lao vào tam của A, ra từ tam của B
        ta, tb = o.get('tam', (540, 960)), o.get('tam_b', (540, 960)); ra = k >= .5; q = (k / .5) ** 2 if not ra else ((1 - k) / .5) ** 2; s = 1 + (o.get('sau', 5.0) * q if not ra else .5 * q); cx, cy = ta if not ra else tb
        return _net_toa(_bien(_goi(B if ra else A), [[s, 0, cx - s * cx], [0, s, cy - s * cy]]), .30 * q, (cx, cy))
    if kieu == 'khep':
        ta, tb, hinh, mau = o.get('tam_a', (540, 1000)), o.get('tam_b', (540, 1000)), o.get('hinh', 'tron'), o.get('mau', (.13, .07, .10)); dong = k < .5; q = 1 - k / .5 if dong else (k - .5) / .5
        return khep(_goi(A if dong else B), em(q) * 1450, *(ta if dong else tb), hinh, mau)
    if kieu == 'non_lan':                                    # nón khổng lồ lăn ngang: hai cảnh ghép ở đúng tâm nón nên không lộ đường ghép
        s = o.get('huong', 1); R = o.get('r', 1020); x = -R + (W + 2 * R) * k; x = x if s > 0 else W - x; a, b = _goi(A), _goi(B); m = int(kep(round(x), 0, W)); img = np.hstack([b[:, :m], a[:, m:]]) if s > 0 else np.hstack([a[:, :m], b[:, m:]])
        def ve(c):
            g = cairo.RadialGradient(x - 30 * s, 990, R * .9, x - 30 * s, 990, R * 1.12); g.add_color_stop_rgba(0, .1, .05, .03, .55); g.add_color_stop_rgba(1, .1, .05, .03, 0); c.set_source(g); c.paint(); non_tren(c, x, 960, R, s * k * (W + 2 * R) / R, (-.25 * s, -.15))
        return _ve_len(np.ascontiguousarray(img), ve)
    if kieu == 'khop':                                       # hai vật tròn trùng nhau ở giữa đường chuyển
        (xa, ya, ra), (xb, yb, rb) = o['a'], o['b']; q = em(k); r = ra * (rb / ra) ** q; x, y = xa + (xb - xa) * q, ya + (yb - ya) * q
        f = lambda im, x0, y0, r0: _bien(im, [[r / r0, 0, x - r / r0 * x0], [0, r / r0, y - r / r0 * y0]]); m = em((k - .36) / .28)
        return f(_goi(A), xa, ya, ra) if m <= 0 else f(_goi(B), xb, yb, rb) if m >= 1 else cv2.addWeighted(f(_goi(A), xa, ya, ra), 1 - m, f(_goi(B), xb, yb, rb), m, 0)
    if kieu == 'xe':
        a, b = _goi(A), _goi(B); q = em(k); r = np.random.RandomState(o.get('seed', 3)); n = 34; ys = np.linspace(-40, H + 40, n); xs = 540 + 90 * np.sin(ys / 330) + r.uniform(-34, 34, n); img = b
        for sd in (-1, 1):
            d = sd * q * 760; g = sd * q * .16; co, si = math.cos(g), math.sin(g); M = np.float32([[co, -si, 540 + d - co * 540 + si * H], [si, co, H - si * 540 - co * H]]); P = np.stack([xs, ys], 1); ngoai = np.float32([(sd * 2000 + 540, H + 40), (sd * 2000 + 540, -40)])
            mep = P + np.float32([(-sd * (16 + 14 * abs(math.sin(i * 2.7))), 0) for i in range(n)]); to = lambda Q: (cv2.transform(np.float32(Q)[None], M)[0] * 16).astype(np.int32); m1, m2 = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
            cv2.fillPoly(m1, [to(np.vstack([mep, ngoai]))], 255, cv2.LINE_AA, 4); cv2.fillPoly(m2, [to(np.vstack([P, ngoai]))], 255, cv2.LINE_AA, 4)
            bong = cv2.GaussianBlur(m1, (0, 0), 18)[..., None] / 255 * .45; img = img * (1 - bong); w1, w2 = m1[..., None] / 255, m2[..., None] / 255; img = img * (1 - w1) + np.float32([226, 240, 248]) * w1; img = img * (1 - w2) + cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT) * w2
        return img.astype(np.uint8)
    if kieu == 'xoay':
        ra = k >= .5; q = (k / .5) ** 2 if not ra else -((1 - k) / .5) ** 2; g = q * math.pi * o.get('vong', 1); s = 1 + 1.1 * min(1, abs(q) * 3); co, si = math.cos(g) * s, math.sin(g) * s; img = _bien(_goi(B if ra else A), [[co, -si, 540 - co * 540 + si * 960], [si, co, 960 - si * 540 - co * 960]])
        if abs(q) < .08: return img
        a = _nua(img); o_ = np.zeros(a.shape, np.float32)                                         # nhoè xoáy
        for i in range(17): o_ += cv2.warpAffine(a, cv2.getRotationMatrix2D((270, 480), (i - 8) * 1.3 * abs(q), 1), (W // 2, H // 2), borderMode=cv2.BORDER_REFLECT)
        return cv2.resize(cv2.GaussianBlur(o_ / 17, (0, 0), .1 + 2.2 * abs(q)).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    raise ValueError(kieu)


RONG_THEM = {'non': 1.4, 'sao': 1.45, 'tim': 1.6, 'o_khoa': 1.6, 'ong_nhom': 1.05}      # ở r = 1400 hình phủ kín khung khi tâm ở quanh giữa khung
def khep(img, r, x=540, y=1000, hinh='tron', mau=(.13, .07, .10)):
    """Màn khép quanh (x, y) còn hở bán kính r. Cú đuôi: khép tới r ≈ 300 quanh mặt, khựng 0,4–0,6 giây, rồi về 0."""
    if r > 1400: return img
    r *= 1 + (RONG_THEM.get(hinh, 1) - 1) * em((r - 600) / 800)          # hình không tròn: lúc còn rộng phải ôm trọn khung, không thì góc tối bật ra đột ngột
    def ve(c):
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-10, -10, W + 20, H + 20)
        if r > 1: duong_hinh(c, hinh, x, y, r)
        c.set_source_rgba(*mau, 1); c.fill()
        if r > 1: c.set_fill_rule(cairo.FILL_RULE_WINDING); duong_hinh(c, hinh, x, y, r); c.set_source_rgba(.98, .80, .36, 1); c.set_line_width(12); c.stroke()
    return _ve_len(img, ve)


# =================================================================== 4. CHIA CẢNH, THỜI GIAN
BO_CUC = {      # đa giác từng ô trên khung 1080×1920, theo thứ tự rơi vào
    'ngang2': [[(0, 0), (1080, 0), (1080, 900), (0, 1020)], [(0, 1020), (1080, 900), (1080, 1920), (0, 1920)]],
    'ngang3': [[(0, 0), (1080, 0), (1080, 560), (0, 660)], [(0, 660), (1080, 560), (1080, 1260), (0, 1180)], [(0, 1180), (1080, 1260), (1080, 1920), (0, 1920)]],
    'doc2': [[(0, 0), (600, 0), (480, 1920), (0, 1920)], [(600, 0), (1080, 0), (1080, 1920), (480, 1920)]],
    'mot_tren_hai_duoi': [[(0, 0), (1080, 0), (1080, 860), (0, 960)], [(0, 960), (560, 908), (500, 1920), (0, 1920)], [(560, 908), (1080, 860), (1080, 1920), (500, 1920)]],
}
TU = {'trai': (-1, 0), 'phai': (1, 0), 'tren': (0, -1), 'duoi': (0, 1)}


def chia_o(o, t, bo_cuc='ngang3', nen=None, khe=16, dai=.17, toi=.34):
    """Ô truyện tranh rơi vào theo phách. o: [(giây vào, từ 'trai'|'phai'|'tren'|'duoi', ảnh hoặc hàm, (fx, fy, zoom)), ...]:
    (fx, fy) là điểm trên ảnh được đặt vào giữa ô, zoom ≥ 1 phóng thêm. nen: ảnh phía sau khi ô chưa đủ (mặc định màu tối), được làm mờ và tối còn `toi` để không lẫn với các ô.
    Mỗi ô phải vẽ một cảnh đủ khung nên tốn gấp số ô: dùng 1,5–2,5 giây; ô đứng yên thì truyền ảnh vẽ sẵn."""
    img = np.full((H, W, 3), (34, 22, 30), np.uint8) if nen is None else _goi(nen); vien = []
    if nen is not None: img = (cv2.resize(cv2.GaussianBlur(_nua(img), (0, 0), 7), (W, H)) * toi).astype(np.uint8) if t < o[-1][0] + dai else np.zeros((H, W, 3), np.uint8)
    for (t0, tu, A, (fx, fy, z)), da in zip(o, BO_CUC[bo_cuc]):
        if t < t0: continue
        q = 1 - dap((t - t0) / dai, 1.2); ux, uy = TU[tu]; P = np.float32(da) + np.float32([ux * W * q, uy * 1100 * q]); x0, y0 = P.min(0); x1, y1 = P.max(0); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        a = _goi(A); z = max(z, (x1 - x0) / W); fx_ = kep(fx, (x1 - x0) / 2 / z, W - (x1 - x0) / 2 / z); fy_ = kep(fy, (y1 - y0) / 2 / z, H - (y1 - y0) / 2 / z)
        b = _bien(a, [[z, 0, mx - z * fx_], [0, z, my - z * fy_]]); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [(P * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m[..., None].astype(np.float32) / 255; img = (img * (1 - m) + b * m).astype(np.uint8); vien.append(P)
    def ve(c):
        for w, mau in ((khe + 10, (.20, .13, .12)), (khe, (1, .98, .93))):
            for P in vien: c.new_path(); [c.line_to(*map(float, p)) for p in P]; c.close_path(); c.set_source_rgba(*mau, 1); c.set_line_width(w); c.set_line_join(0); c.stroke()
    return _ve_len(img, ve)


def o_phu(img, A, k, x=250, y=560, r=190, diem=(540, 900), zoom=1.0, mau=(1, .98, .93)):
    """Ô tròn phản ứng: mặt người chứng kiến hiện trong lúc cảnh chính vẫn chạy. k 0..1 bật ra. Tránh cột nút YouTube (x > 930 khi y 1000–1700)."""
    q = r * max(0, dap(k, 2.0))
    if q < 4: return img
    b = _bien(_goi(A), [[zoom, 0, x - zoom * diem[0]], [0, zoom, y - zoom * diem[1]]]); m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x * 16), int(y * 16)), int(q * 16), 255, -1, cv2.LINE_AA, 4); m = m[..., None].astype(np.float32) / 255
    def ve(c):
        for w, u in ((22, (.20, .13, .12)), (13, mau)): c.new_path(); c.arc(x, y, q, 0, 2 * math.pi); c.set_source_rgba(*u, 1); c.set_line_width(w); c.stroke()
    return _ve_len((img * (1 - m) + b * m).astype(np.uint8), ve)


def tam_anh(img, t, diem=(540, 1000), do=-5.0, co=.74, nen=(46, 92, 214), zoom=1.0):
    """TÁCH! Khung đứng hình thành tấm ảnh dán viền trắng. img: ảnh đã đứng (vẽ ở giây chụp); t: giây tính từ lúc bấm. nen: màu BGR phía sau. Chữ ghi tên vẽ sau, quanh y ≈ 1560."""
    if t < 0: return img
    q = dap(t / .2, 1.6); s = 1 + (co - 1) * q; g = math.radians(do * q); a = np.empty((H, W, 3), np.uint8); a[:] = nen
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); tia = (np.sin(np.arctan2(yy - H / 16, xx - W / 16) * 14 + t * .8) > 0).astype(np.float32); a = np.clip(a * (1 + .16 * cv2.resize(tia, (W, H))[..., None]), 0, 255).astype(np.uint8)
    w, h = 940, 1240; co_, si = math.cos(g) * s, math.sin(g) * s; ox, oy = 540, 900; to = lambda X, Y: (ox + co_ * (X - 540) * 1.12 - si * (Y - 960) * 1.12, oy + si * (X - 540) * 1.12 + co_ * (Y - 960) * 1.12)
    def da(l, tr, ph, d): return [to(540 - w / 2 - l, 960 - h / 2 - tr), to(540 + w / 2 + ph, 960 - h / 2 - tr), to(540 + w / 2 + ph, 960 + h / 2 + d), to(540 - w / 2 - l, 960 + h / 2 + d)]
    def nen_(c):
        for P, m in ((np.float32(da(44, 44, 44, 190)) + 16, (.10, .05, .08, .45)), (da(44, 44, 44, 190), (1, .99, .95, 1))): c.new_path(); [c.line_to(float(p[0]), float(p[1])) for p in P]; c.close_path(); c.set_source_rgba(*m); c.fill()
    a = _ve_len(a, nen_); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [(np.float32(da(0, 0, 0, 0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); z = 1.12 * zoom
    M = np.float32([[co_ * z, -si * z, 0], [si * z, co_ * z, 0]]); c0 = to(540, 960); M[0, 2] = c0[0] - M[0, 0] * diem[0] - M[0, 1] * diem[1]; M[1, 2] = c0[1] - M[1, 0] * diem[0] - M[1, 1] * diem[1]
    m = m[..., None].astype(np.float32) / 255; a = a * (1 - m) + _bien(img, M) * m; f = kep(1 - t / .12); return np.clip(a + (255 - a) * f, 0, 255).astype(np.uint8)


def doi_toc(t, moc, mem=.05):
    """Đổi tốc độ: moc = [(giây phim, giây diễn), ...]. Trả về giây diễn để đưa vào hàm tư thế; máy quay vẫn dùng giây phim.
    Nhanh → chậm ở đỉnh → nhanh gấp đôi: [(0, 0), (.3, .5), (.8, .62), (1.0, 1.1)]. Đi lùi được (đảo cặp số). mem: làm mềm chỗ gãy."""
    f = lambda q: float(np.interp(q, [a for a, _ in moc], [b for _, b in moc])); return sum(f(t + mem * (i - 2) / 2) for i in range(5)) / 5 if mem > 0 and moc[0][0] + mem < t < moc[-1][0] - mem else f(t)


def khung_hinh(t, cu, giu=.10, bu=.28):
    """KHỰNG KHUNG (Lớp 25/12): đúng khung chạm thì hình đứng lại `giu` giây rồi chạy bù cho kịp trong `bu` giây, nên tiếng và nhạc không lệch.
        q = CQ.khung_hinh(T, (1.60, (2.0, .13)))       # q là giây DIỄN: đưa vào tư thế, vật bay, bụi. Máy rung, chữ và nhạc vẫn theo T.
    cu: các giây va chạm, mỗi cái là số hoặc (giây, giữ). Cú nhỏ 0,06, cú lớn 0,10–0,14. Hai cú gần nhau thì cú trước tự rút ngắn đoạn chạy bù cho kịp cú sau."""
    M = sorted(a if isinstance(a, tuple) else (a, giu) for a in cu)
    for i, (t0, g) in enumerate(M):
        x = t - t0 - 1 / FPS                                                     # khung chạm hiện trọn rồi mới khựng
        if i + 1 < len(M): g = min(g, max(0., (M[i + 1][0] - t0) * .4)); bu_ = min(bu, max(2 / FPS, M[i + 1][0] - t0 - g - 2 / FPS), max(0., M[i + 1][0] - t0 - g - 1 / FPS))      # sát nhau dưới 0,16 giây vẫn kịp khung chạm sau
        else: bu_ = bu
        if 0 <= x < g + bu_: return t0 + 1 / FPS + (0.0 if x < g else (g + bu_) * ((x - g) / bu_))
    return t


def nhoe_that(ham, t, khi=None, n=5, man=.55):
    """NHOÈ THẬT (Lớp 25/12): vẽ n lần trong một khung rồi trộn theo ánh sáng, nên tay vung, lưỡi phóng, nhân vật xoay đều có vệt mềm, khác `nhoe` chỉ nhoè theo máy quay.
        img = CQ.nhoe_that(lambda q: canh(q), t, khi=[(1.5, 1.8), (2.0, 2.2)])
    ham(giây) → ảnh BGR chưa có chữ (chữ vẽ sau). khi: các khoảng giây có chuyển động nhanh; ngoài khoảng đó chỉ vẽ một lần. Tốn n lần giờ vẽ nên khoanh khoảng cho gọn. Đừng để khung chạm nằm trong khoảng: khung chạm phải nét."""
    if khi is not None and not any(a <= t < b for a, b in khi): return ham(t)
    o = None
    for i in range(n): a = ham(t + (i / (n - 1) - 1) * man / FPS).astype(np.float32) ** 2; o = a if o is None else o + a
    return np.sqrt(o / n).astype(np.uint8)


def nac(t, moi_giay=8):
    """Giật nấc: giữ nguyên dáng, mỗi giây đổi `moi_giay` lần (8 ở 120 BPM là nửa phách một dáng nếu đặt 4)."""
    return math.floor(t * moi_giay + 1e-6) / moi_giay


# =================================================================== chọn kiểu, sổ đã dùng, đo phim
def doc_so():
    return json.load(open(SO, encoding='utf-8')) if os.path.exists(SO) else {}


def ghi_so(tap, f):
    """Ghi các kiểu tập `tap` (số) đã dùng vào sổ, qua file tạm nên đứt giữa chừng sổ vẫn nguyên."""
    if not str(tap).isdigit(): raise ValueError(f'số tập phải là số, ví dụ 13, không phải {tap!r}')
    so = doc_so(); so[str(int(tap))] = ds = doc_tap(f); tam = SO + '.tam'
    with open(tam, 'w', encoding='utf-8') as g: json.dump(so, g, ensure_ascii=False, indent=1)
    os.replace(tam, SO); return ds


def goi_y(tinh_huong, gan=2, so=None):
    """[(tình huống, [(tên kiểu, cách dùng, đừng)])]: bỏ các kiểu mà `gan` tập gần nhất đã dùng; hết kiểu mới thì nêu kiểu cũ kèm dấu (vừa dùng)."""
    so = doc_so() if so is None else so; cu = {k for t in sorted(so, key=float)[-gan:] for k in so[t]}; cu5 = {k for t in sorted(so, key=float)[-5:] for k in so[t]}; ra = []
    for th in tinh_huong:
        ds = [(n, v) for n, v in KIEU.items() if th in v[1] and not (n == 'mo_tua_lai' and n in cu5)]; ds.sort(key=lambda x: (x[0] in cu, x[0] in cu5)); moi = [d for d in ds if d[0] not in cu] or ds
        ra.append((th, [(n + (' (vừa dùng)' if n in cu else ''), v[2], v[3]) for n, v in moi]))
    return ra


def doc_tap(f):
    """Đọc file tập dạng văn bản (ast, không chạy mã): các kiểu trong KIEU mà tập gọi qua cach_quay, kèm 'mo_tua_lai' nếu có chữ TUA LẠI."""
    import ast
    cay = ast.parse(open(f, encoding='utf-8').read()); ten = {'cach_quay'} | {a.asname or a.name for n in ast.walk(cay) if isinstance(n, ast.Import) for a in n.names if a.name == 'cach_quay'}
    rieng = {a.asname or a.name: a.name for n in ast.walk(cay) if isinstance(n, ast.ImportFrom) and n.module == 'cach_quay' for a in n.names}; ds = []
    for n in ast.walk(cay):
        if isinstance(n, ast.Call):
            f_ = n.func; h = f_.attr if isinstance(f_, ast.Attribute) and isinstance(f_.value, ast.Name) and f_.value.id in ten else rieng.get(f_.id) if isinstance(f_, ast.Name) else None
            if h == 'chuyen' and n.args and isinstance(n.args[0], ast.Constant): h = n.args[0].value
            h = {'nen_tren': 'tu_tren', 'non_tren': 'tu_tren'}.get(h, h)
            if h in KIEU: ds.append(h)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and 'TUA LẠI' in n.value and len(n.value) < 20: ds.append('mo_tua_lai')
    return sorted(set(ds))


def kiem(f, so=None, gan=2):
    """Cảnh báo (không tính điểm): trùng kiểu với tập trước, thiếu góc nhìn, dồn quá nhiều kiểu. File tên epNN_… chỉ so với các tập trước NN."""
    import re
    so = doc_so() if so is None else so; nn = re.match(r'ep(\d+)', os.path.basename(f)); so = {t: v for t, v in so.items() if not nn or float(t) < float(nn[1])}; ds = doc_tap(f); tap = sorted(so, key=float); bao = []
    truoc = {t: sorted((set(ds) & set(so[t])) - {'mo_tua_lai'}) for t in tap[-gan:]}; ds_ = [d for d in ds if d != 'mo_tua_lai']
    if 'mo_tua_lai' in ds and any('mo_tua_lai' in so[t] for t in tap[-5:]): bao.append('mở phim bằng TUA LẠI, năm tập gần nhất đã dùng: đổi cách mở (goi_y mo_phim)')
    for t, tr in truoc.items():
        if len(tr) >= 3 or (ds_ and len(tr) == len(ds_)): bao.append(f'trùng {len(tr)} kiểu với Tập {t}: ' + ', '.join(tr))
    nhom = {KIEU[d][0] for d in ds_}
    if not any(KIEU[d][0] == 'góc nhìn' for d in ds): bao.append('chưa có góc nhìn nào khác tầm mắt: thêm ít nhất một (goc_thap, tu_tren, mat_ca, nghieng…)')
    n = len(ds_)
    if n < 3: bao.append(f'mới dùng {n} kiểu: nên 3–5 kiểu mỗi tập')
    if n > 7: bao.append(f'dùng tới {n} kiểu: dễ rối, giữ lại kiểu nào phục vụ truyện')
    return ds, sorted(nhom), bao


def do_phim(f):
    """Đo đường máy trên phim thành phẩm (ảnh nhỏ 180×320, 15 lần mỗi giây): phần trăm thời gian máy đứng, trôi chậm, nhanh; các chỗ cắt; góc nghiêng lớn nhất.
    Trôi chậm = máy dịch dưới 84 điểm ảnh mỗi 1/15 giây hoặc phóng dưới 1,2%. Số đo gần đúng: vật to chuyển động có thể bị tính là máy."""
    v = cv2.VideoCapture(f); truoc = None; k = 0; ds = []; cat = []; buoc = max(1, round((v.get(cv2.CAP_PROP_FPS) or 30) / 15)); giay = buoc / (v.get(cv2.CAP_PROP_FPS) or 30)
    while True:
        ok = v.grab()
        if not ok: break
        if k % buoc == 0:
            g = cv2.cvtColor(cv2.resize(v.retrieve()[1], (180, 320), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
            if truoc is not None:
                if float(cv2.absdiff(g, truoc).mean()) > 24:
                    if not cat or k / buoc * giay - cat[-1] > .3: cat.append(round(k / buoc * giay, 2))
                    ds.append((99, 1, 0))
                else:
                    p0 = cv2.goodFeaturesToTrack(truoc, 200, .01, 6); M = None
                    if p0 is not None and len(p0) > 10:
                        p1, st, _ = cv2.calcOpticalFlowPyrLK(truoc, g, p0, None); q = st.ravel() == 1; M = cv2.estimateAffinePartial2D(p0[q], p1[q], ransacReprojThreshold=.6)[0] if q.sum() > 10 else None
                    if M is None: ds.append((0, 0, 0))
                    else: c = M @ np.array([90, 160, 1]); ds.append((6 * math.hypot(c[0] - 90, c[1] - 160), abs(math.hypot(M[0, 0], M[1, 0]) - 1), math.degrees(math.atan2(M[1, 0], M[0, 0]))))
            truoc = g
        k += 1
    a = np.array(ds); dung = (a[:, 0] < 2) & (a[:, 1] < .0015); cham = ~dung & (a[:, 0] < 14) & (a[:, 1] < .012); n = len(a)
    return dict(dung=round(100 * dung.sum() / n), troi_cham=round(100 * cham.sum() / n), nhanh=round(100 * (~dung & ~cham).sum() / n), so_cat=len(cat), cat=cat, giay=round(k / (v.get(cv2.CAP_PROP_FPS) or 30), 2))


if __name__ == '__main__':
    lenh, *a = sys.argv[1:] or ['']
    if lenh == 'goi_y':
        sai = [x for x in a if x not in TINH_HUONG]
        if sai or not a: sys.exit('Tình huống có: ' + ', '.join(TINH_HUONG) + (f'. Không có: {", ".join(sai)}' if sai else ''))
        for th, ds in goi_y(a):
            print(f'\n{th}:')
            for n, cach, dung in ds: print(f'  - {n}: {cach}' + (f'. Lưu ý: {dung}' if dung else ''))
    elif lenh == 'kiem':
        ds, nhom, bao = kiem(a[0]); print('Kiểu dùng:', ', '.join(ds) or 'không có'); print('Nhóm:', ', '.join(nhom) or 'không có'); [print('  CẢNH BÁO:', b) for b in bao]; print('Không có cảnh báo' if not bao else f'{len(bao)} cảnh báo (không tính điểm)')
    elif lenh == 'ghi':
        if len(a) != 2 or not a[0].isdigit(): sys.exit('Cách gọi: cach_quay.py ghi 13 ep13_ten.py')
        print(f'Tập {int(a[0])}:', ', '.join(ghi_so(*a)))
    elif lenh == 'do':
        for f in a: d = do_phim(f); print(f"{os.path.basename(f)}: máy đứng {d['dung']}%, trôi chậm {d['troi_cham']}%, nhanh {d['nhanh']}%, {d['so_cat']} lần cắt trong {d['giay']} giây: {d['cat']}")
    else:
        sys.exit(__doc__)
