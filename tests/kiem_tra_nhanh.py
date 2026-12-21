"""Kiểm tra nhanh bộ công cụ trước khi gộp vào nhánh main.

Chạy: python3 tests/kiem_tra_nhanh.py
- Nạp mọi file tập trong engine/ (epNN_*.py), mỗi tập phải có SCENES.
- Vẽ 1 khung ở giữa mỗi cảnh của mọi tập (không render video) để bắt lỗi mã.
- Tạo thử nhạc nền 5 giây và trộn hiệu ứng âm thanh.
- In KẾT QUẢ: ĐẠT hoặc KHÔNG ĐẠT. Thoát mã 1 nếu có lỗi.
"""
import glob, importlib, os, sys, subprocess, tempfile, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, 'skill', 'kenh-zza-shorts', 'engine')
sys.path.insert(0, ENGINE)

loi = []
t0 = time.time()
try:
    from core import frame
except Exception:
    print('Không nạp được core.py'); traceback.print_exc(); sys.exit(1)

for f in sorted(glob.glob(os.path.join(ENGINE, 'ep*.py'))):
    ten = os.path.splitext(os.path.basename(f))[0]
    try:
        mod = importlib.import_module(ten)
        scenes = getattr(mod, 'SCENES')
        assert scenes, 'SCENES rỗng'
        for i, (fn, d) in enumerate(scenes):
            img = frame(fn, d * 0.5, d)
            assert img.shape == (1920, 1080, 3), f'cảnh {i + 1} sai kích thước {img.shape}'
        print(f'  OK  {ten}: {len(scenes)} cảnh')
    except Exception as e:
        loi.append(f'{ten}: {e}')
        print(f'  LỖI {ten}: {e}')
        traceback.print_exc()

with tempfile.TemporaryDirectory() as td:
    wav = os.path.join(td, 'nhac.wav')
    r = subprocess.run([sys.executable, os.path.join(ENGINE, 'music.py'), '5', '1', wav, 'vui'], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(wav):
        loi.append('music.py: ' + r.stderr[-300:])
    else:
        try:
            import sfx
            sfx.mix_into(wav, [(0.5, 'pop'), (1.5, 'boing'), (3.0, 'fanfare')])
            print('  OK  music.py + sfx.py')
        except Exception as e:
            loi.append(f'sfx.py: {e}')

# Công cụ kiểm duyệt tự động (ĐX04): video mẫu tốt phải ĐẠT, video lỗi phải CHƯA ĐẠT
with tempfile.TemporaryDirectory() as td:
    try:
        tao = os.path.join(ROOT, 'thu_nghiem', 'DX04', 'tao_video_thu.py')
        subprocess.run([sys.executable, tao, td], check=True, capture_output=True, cwd=td)
        import kiem_duyet_tu_dong as kd
        tot = kd.kiem_duyet(os.path.join(td, 'tot.mp4'), os.path.join(td, 'kd_tot'))
        xau = kd.kiem_duyet(os.path.join(td, 'loi.mp4'), os.path.join(td, 'kd_loi'))
        assert tot['dat'], f"video tốt bị chấm CHƯA ĐẠT ({tot['diem_trung_binh']})"
        assert not xau['dat'], f"video lỗi bị chấm ĐẠT ({xau['diem_trung_binh']})"
        print(f"  OK  kiem_duyet_tu_dong.py: tốt {tot['diem_trung_binh']}, lỗi {xau['diem_trung_binh']}")
        # Ca thử Kiểm duyệt yêu cầu 17/12: khung thật có Hạt Nếp đứng sát đáy (mặt, khăn ca rô)
        # không được làm video CHƯA ĐẠT – mục chữ chỉ là cảnh báo.
        import cv2
        anh = cv2.imread(os.path.join(ROOT, 'tests', 'du_lieu', 'hatnep_sat_day.jpg'))
        chu, _ = kd.do_chu([(0.0, anh)])
        kq_gia = {"thong_tin": {"co_am_thanh": True},
                  "am_thanh": {"lufs": -14.0, "dinh_dbtp": -2.0, "lra": 5.0, "khoang_lang": []},
                  "dung_hinh": [], "chuyen_dong_giay_dau": 2.0, "chu": chu}
        _, tb_gia, dat_gia = kd.cham(kq_gia)
        assert dat_gia, f"nhân vật sát đáy làm video CHƯA ĐẠT ({tb_gia})"
        print(f"  OK  nhân vật sát đáy không chặn kết luận (hộp nghi lấn: {len(chu['vi_pham_vung_an_toan'])} khung, chỉ cảnh báo)")
        # ĐX11: hộp chữ khai báo – chữ bật lấn lề phải phải bị bắt, chữ trong vùng an toàn thì không
        import core, fx
        core.NHAT_KY_CHU = []
        s_, c_ = core.new_surface()
        for k in range(30):
            core.T_HIEN_TAI = k / 30
            fx.pop_text(c_, 'GIỮA', 540, 800, k / 30, 0.0, hold=0.9)
            fx.pop_text(c_, 'LẤN LỀ', 1010, 900, k / 30, 0.0, hold=0.9)
        nk, core.NHAT_KY_CHU = core.NHAT_KY_CHU, None
        chu2, _ = kd.do_chu_khai_bao(nk)
        lan = {v[0] for v in chu2['vi_pham']}
        assert lan == {'LẤN LỀ'}, f"hộp chữ khai báo bắt sai: {lan}"
        d2 = kd.cham_chu_khai_bao(chu2)
        assert d2['Vùng an toàn'][0] <= 2 and d2['Tương phản chữ bật'][0] == 5, d2
        print(f"  OK  ĐX11 hộp chữ khai báo: bắt đúng chữ lấn lề ({chu2['giay_vi_pham']} s), tương phản {chu2['tuong_phan_thap_nhat']:.1f}:1")
    except Exception as e:
        loi.append(f'kiem_duyet_tu_dong.py: {e}')
        print(f'  LỖI kiem_duyet_tu_dong.py: {e}')

# ĐX05: âm thanh lớp + nhạc chủ đề (chỉ tổng hợp âm, không render hình)
try:
    import numpy as np, am_thanh2 as A2, nhac_hatgao as NH, tempfile as _tf
    for k in A2.NEN:
        x = A2.NEN[k](2.0); assert np.isfinite(x).all() and 0.01 < np.sqrt((x ** 2).mean()) < 0.2, k
    for ten in A2.BANK:
        assert np.isfinite(A2.am(ten)).all(), ten
    assert len(A2.am('hihi@giot')) < len(A2.am('hihi@gao')) < len(A2.am('hihi@caphe'))
    nh = NH.tao(6.0, [(0.0, 'chu_ky'), (2.0, 'nen', 4.0), (4.0, 'ket')])
    assert np.isfinite(nh).all() and np.abs(nh).max() > 0.5
    with _tf.TemporaryDirectory() as td5:
        A2.tron(os.path.join(td5, 'a.wav'), 6.0, [(1.0, 'oa@nep'), (2.0, 'go')], nhac_mang=nh, lang=[(3.0, 3.5)], nen_kieu='dong_que')
        assert os.path.getsize(os.path.join(td5, 'a.wav')) > 900000
    print('  OK  am_thanh2.py + nhac_hatgao.py: 4 nền, 14 âm, giọng riêng nhân vật, nhạc chủ đề, trộn 6 s')
except Exception as e:
    loi.append(f'ĐX05 âm thanh: {e}')
    print(f'  LỖI ĐX05 âm thanh: {e}')

# ĐX12: áo nhạc theo dịp + chữ ký hụt (lõi 7 nốt không đổi)
try:
    import numpy as np, nhac_hatgao as NH
    d12 = [(0.0, 'chu_ky'), (2.0, 'nen', 3.5), (3.5, 'chu_ky_hut'), (5.0, 'ket')]
    goc = NH.tao(8.0, d12)
    for ao in ('noel', 'tet', 'mua'):
        x = NH.tao(8.0, d12, ao=ao)
        assert np.isfinite(x).all() and 0.5 < np.abs(x).max() <= 0.81, ao
        assert not np.allclose(x, goc), ao
    try:
        NH.tao(2.0, [(0.0, 'chu_ky')], ao='sai'); raise AssertionError('ao sai không báo lỗi')
    except ValueError:
        pass
    print('  OK  nhac_hatgao.py ĐX12: áo noel/tet/mua, chu_ky_hut, báo lỗi áo sai')
except Exception as e:
    loi.append(f'ĐX12 áo nhạc: {e}')
    print(f'  LỖI ĐX12 áo nhạc: {e}')

# Bộ ánh sáng 2.5D (ĐX08): dựng cảnh mẫu chợ nổi, vẽ 2 khung (thường + đẩy máy vào)
try:
    sys.path.insert(0, os.path.join(ROOT, 'thu_nghiem', 'DX08'))
    import canh_mau_chonoi as cmn
    from core import frame as _frame
    for _t in (1.8, 3.3):
        _f = _frame(cmn.scene1, _t, 5.0)
        assert _f.shape == (1920, 1080, 3) and _f.dtype.name == 'uint8', f'khung sai kích thước {_f.shape}'
        assert 40 < _f.mean() < 230, f'khung quá tối/sáng ({_f.mean():.0f})'
    print('  OK  anh_sang.py + nen_chi_tiet.py: cảnh mẫu chợ nổi (2 khung)')
except Exception as e:
    loi.append(f'anh_sang.py: {e}')
    print(f'  LỖI anh_sang.py: {e}')

# Thư viện tập ngắn (ĐX07): 5 bối cảnh dựng được + cảnh mẫu viết ngắn vẽ được
try:
    import boi_canh as _BC
    for _ten in ('cho_noi', 'bau_troi', 'ruong_lua', 'song', 'bien'):
        _f = _BC.lay(_ten).ve(1.0, **_BC.may(1.0, [(0, (540, 1200), (540, 1100), 1.0)]))
        assert _f.shape == (1920, 1080, 3), f'{_ten}: khung sai {_f.shape}'
        if _ten != 'cho_noi':
            del _BC._CACHE[_ten]          # giải phóng RAM
    sys.path.insert(0, os.path.join(ROOT, 'thu_nghiem', 'DX07'))
    import canh_ngan_chonoi as _cn
    _f = _frame(_cn.scene1, 3.3, 5.0)
    assert _f.shape == (1920, 1080, 3)
    print('  OK  boi_canh.py + dao_cu.py: 5 bối cảnh + cảnh mẫu viết ngắn')
except Exception as e:
    loi.append(f'boi_canh.py: {e}')
    print(f'  LỖI boi_canh.py: {e}')

# nang_cap.py (nhân vật cận cảnh v2, nước, hậu kỳ) + render_song_song.py (render nhiều tiến trình, ghi _chu.json/_nhip.json)
try:
    import numpy as np, cairocffi as _cairo, nang_cap as NC
    _s = _cairo.ImageSurface(_cairo.FORMAT_ARGB32, 1080, 1920); _c = _cairo.Context(_s)
    for _kw in (dict(), dict(chan='cuoi', bun=1.0, bieu_cam='hoang'), dict(chan='bay', bieu_cam='thich', t=0.4)):
        NC.gao2(_c, 540, 960, 205, **_kw)
    NC.nep2(_c, 300, 960, 205, 'cuoi'); NC.bot(_c, 540, 1400, 0.3, 0.0); NC.gon(_c, 540, 1400, 0.5, 0.0)
    _a = np.zeros((1920, 1080, 3), np.uint8) + 120
    _b = NC.ve_chu_len(NC.hau_ky(_a, (790, 640), 0.5), lambda c: None)
    assert _b.shape == (1920, 1080, 3)
    _sach = NC.gao2.__code__.co_varnames
    assert 'bun' in _sach, 'gao2 thiếu tham số bun'
    with tempfile.TemporaryDirectory() as td:
        _ra = os.path.join(td, 'rss.mp4')
        r = subprocess.run([sys.executable, os.path.join(ENGINE, 'render_song_song.py'), 'mau_render_ngan', _ra, '2'],
                           capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=os.path.join(ROOT, 'thu_nghiem', 'hoc')))
        assert r.returncode == 0, r.stderr[-400:]
        import json as _json
        _chu = _json.load(open(os.path.join(td, 'rss_chu.json')))
        assert _chu and _json.load(open(os.path.join(td, 'rss_nhip.json')))['canh'] == [0.0], 'thiếu nhật ký chữ/nhịp'
        _con = sorted(os.listdir(td))
        assert _con == ['rss.mp4', 'rss_chu.json', 'rss_nhip.json'], f'còn file tạm {_con}'
    print('  OK  nang_cap.py (gao2 bùn/cưỡi, nep2, nước, hậu kỳ) + render_song_song.py (2 tiến trình, _chu.json, dọn file tạm)')
except Exception as e:
    loi.append(f'nang_cap/render_song_song: {e}')
    print(f'  LỖI nang_cap/render_song_song: {e}')

# ĐX13: kiểm file tập trước render (nhịp truyện, vật trong khung, tiếng va chạm SU_KIEN)
try:
    import kiem_duyet_tu_dong as kd
    kt = kd.kiem_tap(os.path.join(ROOT, 'thu_nghiem', 'DX13', 'tap_mau_dx13.py'))
    assert kt['tong_giay'] == 12.0, kt['tong_giay']
    assert kt['khoang_trong'] == [(1.5, 6.0)], f"đoạn trống nhịp sai {kt['khoang_trong']}"
    assert abs(kt['lan1'] - 9.0) < 1e-6, f"LẦN 1 sai {kt['lan1']}"
    vo, gao = kt['vat']
    assert 'phải (cột nút)' in vo.get('loi', '') and vo.get('goi_y', '').startswith('dời F'), f'không bắt vớ lấn cột nút: {vo}'
    assert gao.get('loi_cao') and gao['cao_thap_nhat'] < 0.25, f'không bắt nhân vật nhỏ: {gao}'
    assert [n for _, n in kt['va_cham_su_kien']] == ['go', 'pop'], kt['va_cham_su_kien']
    d = kd.cham_tap(kt)
    assert all(v[0] is None and v[1].startswith('CẢNH BÁO') for v in d.values()), d
    for f in sorted(glob.glob(os.path.join(ENGINE, 'ep*.py'))):   # mọi tập trong kho đọc được, không lỗi
        k_ = kd.kiem_tap(f)
        assert all(t_ <= k_['tong_giay'] + 1e-6 for t_, _ in k_['nhip']), f'{os.path.basename(f)}: nhịp vượt quá độ dài tập'
    kx = kd.kiem_tap(os.path.join(ENGINE, 'ep_hai_xoai.py'))     # tập viết mốc theo T = hằng + t (gộp 22/12)
    assert abs(kx['lan1'] - 5.0) < 1e-6 and not kx['khoang_trong'], f"ep_hai_xoai: LẦN 1 {kx['lan1']}, trống {kx['khoang_trong']}"
    print(f"  OK  ĐX13 kiểm file tập: đoạn trống {kt['khoang_trong']}, LẦN 1 {kt['lan1']} s, vớ {vo['loi']}, Hạt Gạo {gao['cao_thap_nhat']:.0%}")
except Exception as e:
    loi.append(f'ĐX13 kiem_tap: {e}')
    print(f'  LỖI ĐX13 kiem_tap: {e}')
    traceback.print_exc()

print(f'Thời gian: {time.time() - t0:.1f} giây')
if loi:
    print('KẾT QUẢ: KHÔNG ĐẠT')
    for l in loi:
        print(' -', l)
    sys.exit(1)
print('KẾT QUẢ: ĐẠT')
