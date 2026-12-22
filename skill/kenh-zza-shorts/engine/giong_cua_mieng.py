"""Giọng cửa miệng Hạt Gạo: 12 câu thu thật, đã cắt sẵn và đổi sang giọng em bé mức 1 (khoảng 320 Hz).

FILE GIỌNG KHÔNG NẰM TRONG KHO: kho công khai, anh Minh chọn giữ giọng lại (23/12). Không commit file giọng, bản đổi giọng
hay bản nhạc có giọng. Thư mục câu tìm ở biến môi trường HATGAO_GIONG, rồi /mnt/project-files/hatgao/giong/cua_mieng
(có hatgao/NN_ten.wav và goc/NN_ten.wav). Không thấy file thì mọi hàm vẫn chạy: mỗi câu được thay bằng tiếng tổng hợp
của am_thanh2 gần nghĩa nhất và in một dòng báo. co_giong() cho biết đang dùng loại nào.

    import giong_cua_mieng as GC
    GC.danh_sach()                       # ['ua', 'hat_gao_ne', ..., 'hum']
    s = GC.doc('troi_dat_oi')            # mảng mono float, 44,1 kHz, đỉnh 1,0
    s = GC.doc('ui_da', cao_do=6)        # cao độ khác: tạo từ bản gốc bằng ffmpeg rubberband, giữ tốc độ, có bộ đệm
    GC.tron_vao(L, R, 3.2, 'hat_gao_ne', gain=0.9, pan=-0.2)   # trộn thẳng vào 2 kênh numpy

Dùng với am_thanh2 (âm thanh lớp): gọi một lần trước khi trộn, rồi đặt sự kiện tên 'cm_<câu>':
    import am_thanh2 as A2, giong_cua_mieng as GC
    GC.dang_ky(A2)                       # thêm cm_ua … cm_hum vào A2.BANK và A2.AM_GIONG (nhạc tự né)
    SU_KIEN = [(2.4, 'cm_troi_dat_oi'), (7.9, 'cm_hihi', 0.8)]
Không gọi mạng; chỉ đọc file WAV trong thư mục câu và chạy ffmpeg cục bộ khi đổi cao độ.
"""
import os, wave, subprocess, tempfile, functools
import numpy as np

SR = 44100
CAO_DO_MAC_DINH = 'em_be_1'    # bản 'hatgao' làm sẵn bằng giong_em_be.py goc hatgao 320 1.34 540 (anh Minh chọn mức 1 lúc 18:49 22/12, thay +6)

CAU = {                         # tên gọi → (tên file, câu)
    'ua': ('01_ua', 'Ủa?!'),
    'hat_gao_ne': ('02_hat_gao_ne', 'Hạt Gạo nè!'),
    'troi_dat_oi': ('03_troi_dat_oi', 'Trời đất ơi!'),
    'de_tui': ('04_de_tui', 'Để tui! Để tui!'),
    'lan_nay_chac_an': ('05_lan_nay_chac_an', 'Lần này chắc ăn nè!'),
    'ui_da': ('06_ui_da', 'Ui da!'),
    'ha_sao_ky_vay': ('07_ha_sao_ky_vay', 'Hả?! Sao kỳ vậy?'),
    'e_cua_tui': ('08_e_cua_tui', 'Ê, của tui mà!'),
    'hihi': ('09_hihi', 'Hihi'),
    'ha_ha_ha': ('10_ha_ha_ha', 'Há há há!'),
    'a_a_a': ('11_a_a_a', 'Á á á á!'),
    'hum': ('12_hum', 'Hừm…'),
}


def thu_muc():
    for p in (os.environ.get('HATGAO_GIONG'), '/mnt/project-files/hatgao/giong/cua_mieng'):
        if p and os.path.isdir(os.path.join(p, 'hatgao')):
            return p
    raise FileNotFoundError('Không thấy thư mục cua_mieng (đặt HATGAO_GIONG=<đường dẫn>)')


def co_giong():
    """True nếu đọc được file giọng thật; False thì các câu là tiếng tổng hợp."""
    try:
        thu_muc(); return True
    except FileNotFoundError:
        return False


# Không có file giọng: câu → các tiếng tổng hợp am_thanh2 nối nhau (cùng cảm xúc, giọng Hạt Gạo nâng 10 %)
THAY_THE = {'ua': ('oa',), 'hat_gao_ne': ('hayza', 'oa'), 'troi_dat_oi': ('hoang', 'oa'), 'de_tui': ('hayza', 'hayza'), 'lan_nay_chac_an': ('hayza', 'hihi'),
            'ui_da': ('hayza',), 'ha_sao_ky_vay': ('hoang', 'e'), 'e_cua_tui': ('e', 'hayza'), 'hihi': ('hihi',), 'ha_ha_ha': ('haha',),
            'a_a_a': ('hoang', 'hoang'), 'hum': ('e',)}
_DA_BAO = False


def _tong_hop(ten):
    global _DA_BAO
    import am_thanh2 as A2
    if not _DA_BAO:
        _DA_BAO = True; print('Không có file giọng cửa miệng: dùng tiếng tổng hợp thay (đặt HATGAO_GIONG nếu có thư mục giọng).')
    x = np.concatenate([A2.BANK[k]() for k in THAY_THE[ten]])
    return np.interp(np.arange(0, len(x) - 1, 1.10), np.arange(len(x)), x)


def danh_sach():
    return list(CAU)


def _ten(ten):
    ten = ten[3:] if ten.startswith('cm_') else ten
    if ten in CAU:
        return ten
    for k, (f, _) in CAU.items():          # nhận cả '03_troi_dat_oi' hoặc '03'
        if ten in (f, f[:2]):
            return k
    raise KeyError(f'Không có câu "{ten}". Có: {", ".join(CAU)}')


def _doc_wav(p):
    with wave.open(p) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(1)
        sr = w.getframerate()
    if sr != SR:
        x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    return x


@functools.lru_cache(maxsize=64)
def _doc_cache(ten, ban, cao_do):
    f = CAU[ten][0]
    if not co_giong():
        x = _tong_hop(ten)
        return x / (np.abs(x).max() + 1e-9)
    d = thu_muc()
    if ban == 'goc':
        x = _doc_wav(os.path.join(d, 'goc', f + '.wav'))
    elif cao_do in (None, CAO_DO_MAC_DINH):
        x = _doc_wav(os.path.join(d, 'hatgao', f + '.wav'))
    else:
        goc = os.path.join(d, 'goc', f + '.wav')
        ra = os.path.join(tempfile.gettempdir(), f'giong_cm_{f}_{cao_do:+.1f}_{os.stat(goc).st_mtime_ns}.wav')     # thu giọng mới thì tạo lại
        if not os.path.exists(ra):
            subprocess.check_call(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                                   '-i', goc,
                                   '-af', f'rubberband=pitch={2 ** (cao_do / 12):.6f}:pitchq=quality',
                                   '-ar', str(SR), '-ac', '1', ra])
        x = _doc_wav(ra)
        n = min(len(x), int(0.03 * SR)); x[-n:] *= np.linspace(1, 0, n)
    return x / (np.abs(x).max() + 1e-9)


def doc(ten, ban='hatgao', cao_do=None):
    """Trả mảng mono float 44,1 kHz, đỉnh 1,0. ban: 'hatgao' (đổi giọng) hoặc 'goc'. cao_do: bán cung (chỉ với 'hatgao')."""
    return _doc_cache(_ten(ten), ban, None if ban == 'goc' else cao_do).copy()


def dai(ten, ban='hatgao'):
    """Độ dài câu (giây) – dùng để canh khoảng lặng nhạc hoặc khẩu hình."""
    return len(doc(ten, ban)) / SR


def tron_vao(L, R, t0, ten, gain=1.0, pan=0.0, ban='hatgao', cao_do=None):
    """Cộng câu vào 2 kênh L, R (numpy, 44,1 kHz) tại giây t0. pan -1 trái … +1 phải."""
    s = doc(ten, ban, cao_do) * gain
    i = int(t0 * SR)
    if i >= len(L):
        return
    j = min(len(L), i + len(s))
    L[i:j] += s[:j - i] * (1 - max(0, pan))
    R[i:j] += s[:j - i] * (1 + min(0, pan))


def dang_ky(A2, cao_do=None):
    """Thêm 'cm_<câu>' vào A2.BANK (âm thanh lớp) và A2.AM_GIONG để nhạc nền tự né khi Hạt Gạo nói."""
    for k in CAU:
        A2.BANK['cm_' + k] = functools.partial(doc, k, 'hatgao', cao_do)
    if hasattr(A2, 'AM_GIONG'):
        A2.AM_GIONG = tuple(A2.AM_GIONG) + tuple('cm_' + k for k in CAU if 'cm_' + k not in A2.AM_GIONG)


if __name__ == '__main__':          # tự kiểm tra: đọc đủ 12 câu, in độ dài
    for k, (f, c) in CAU.items():
        print(f'{k:16s} {dai(k):4.2f} s  {c}')
    print('Nguồn:', 'file giọng thật ở ' + thu_muc() if co_giong() else 'tiếng tổng hợp (không có file giọng)')
