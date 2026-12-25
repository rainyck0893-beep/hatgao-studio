"""Kiểm tra nhanh bộ công cụ trước khi gộp vào nhánh main.

Chạy: python3 tests/kiem_tra_nhanh.py
- Nạp mọi file tập trong engine/ (epNN_*.py), mỗi tập phải có SCENES.
- Vẽ 1 khung ở giữa mỗi cảnh của mọi tập (không render video) để bắt lỗi mã.
- Tạo thử nhạc nền 5 giây và trộn hiệu ứng âm thanh.
- In KẾT QUẢ: ĐẠT hoặc KHÔNG ĐẠT. Thoát mã 1 nếu có lỗi.
Mỗi khối try/with/for ở lề trái là một MỤC, chạy trong tiến trình riêng (mục này không để lại trạng thái cho mục khác, và máy nhiều lõi chạy cùng lúc).
Mục mới: thêm một khối try ở lề trái theo mẫu các mục cũ, tự import thứ mình dùng. Chỉ chạy vài mục: python3 tests/kiem_tra_nhanh.py --loc "cú cười" (chữ có trong khối mã).
"""
import ast, glob, importlib, os, sys, subprocess, tempfile, time, traceback


def _dieu_phoi():
    """Tiến trình chính: chia mục cho từng tiến trình con rồi gom kết quả theo đúng thứ tự trong file."""
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time(); src = open(__file__, encoding='utf-8').read(); loc = sys.argv[sys.argv.index('--loc') + 1] if '--loc' in sys.argv else None; viec = []
    tap = sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill', 'kenh-zza-shorts', 'engine', 'ep*.py')))
    for i, n in enumerate(_muc(ast.parse(src))):
        ma = ast.get_source_segment(src, n)
        if loc and loc not in ma: continue
        viec += [(i, t) for t in tap] if "'ep*.py'))):\n    ten =" in ma else [(i, '')]
    if not viec: sys.exit(f'Không mục nào có chữ "{loc}"')

    def mot(v):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), '--muc', str(v[0]), v[1]], capture_output=True, text=True, env=dict(os.environ, OPENBLAS_NUM_THREADS='1', PYTHONIOENCODING='utf-8'))
        dong = r.stdout.splitlines(); xong = dong and dong[-1].startswith('@@'); l = ast.literal_eval(dong.pop()[2:]) if xong else [f'mục {v[0]} {v[1]}: tiến trình dừng giữa chừng (mã {r.returncode}): {r.stderr[-300:]}']
        return dong, r.stderr if l else '', l
    loi = []
    with ThreadPoolExecutor(os.cpu_count() or 2) as p:
        for dong, err, l in p.map(mot, viec):
            print('\n'.join(dong + ([err] if err else [])), flush=True); loi += l
    print(f'Thời gian: {time.time() - t0:.1f} giây, {len(viec)} mục')
    if loi: print('KẾT QUẢ: KHÔNG ĐẠT'); print('\n'.join(f' - {l}' for l in loi)); sys.exit(1)
    print('KẾT QUẢ: ĐẠT' if not loc else 'CÁC MỤC ĐÃ LỌC: ĐẠT (muốn gộp phải chạy đủ, không --loc)'); sys.exit(0)


def _muc(cay): return [n for n in cay.body if isinstance(n, (ast.Try, ast.With, ast.For))]


if '--muc' not in sys.argv: _dieu_phoi()
elif __name__ == '__main__':                                                     # tiến trình con: phần chung (import, hàm phụ) + đúng một mục
    _cay = ast.parse(open(__file__, encoding='utf-8').read()); _chon = _muc(_cay)[int(sys.argv[2])]; _bo = set(map(id, _muc(_cay))) - {id(_chon)}
    _cay.body = [n for n in _cay.body if id(n) not in _bo]; exec(compile(_cay, __file__, 'exec'), {'__name__': 'muc', '__file__': os.path.abspath(__file__)}); sys.exit(0)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, 'skill', 'kenh-zza-shorts', 'engine')
sys.path.insert(0, ENGINE)

loi = []
from core import frame

import anh_sang as _AS, nang_cap as _NC
_goc = (dict(_NC.HINH), _AS.MEP_LIEN, _NC.VIEN_MIENG)


def _tra_ve():
    """Tập mới (từ Tập 12) bật bộ hình mới ngay lúc nạp file: trả về mặc định để không ảnh hưởng tập khác và các kiểm tra sau."""
    _NC.HINH.clear(); _NC.HINH.update(_goc[0]); _AS.MEP_LIEN, _NC.VIEN_MIENG = _goc[1:]


for f in sorted(glob.glob(os.path.join(ENGINE, 'ep*.py'))):
    ten = os.path.splitext(os.path.basename(f))[0]
    if sys.argv[3:] != [ten]: continue                                       # mỗi tập một tiến trình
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
    _tra_ve()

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

# Lớp âm thanh 23/12: tiếng động nhiều lớp, nhạc cụ dày, bộ phối cuối cân theo loa điện thoại
try:
    import numpy as np, am_thanh2 as A2, nhac_nhay as NN, do_loa_dien_thoai as DL
    for k_, f_ in A2.BANK_LOP.items():
        x = f_(); assert np.isfinite(x).all() and np.abs(x).max() > 0.3, k_
        s_ = np.pad(np.stack([x, x]), ((0, 0), (0, max(0, 66150 - len(x)))))
        mat = DL.muc_to(DL.loa(s_), .2, .02).max() - DL.muc_to(s_, .2, .02).max(); assert mat > -5, f'{k_} mất {mat:.1f} LU trên loa điện thoại'
    NN.lam_moi(1); m_ = NN.Ban(6.0)
    for q_ in range(12):
        m_.them('nhac', NN.day2(60 + 2 * (q_ % 6), .5, .7), q_ * .5, .5, 0, .2); m_.them('bass', NN.tram2(36, .4), q_ * .5, .5); m_.them('trong', NN.kick2(), q_ * .5, .5)
    m_.them('sfx', A2.l_am(), 3.0); o_ = NN.phoi_cuoi(m_, nin=(3.0,)); kq_ = DL.do(o_, (3.0,)); noi_ = kq_['moc'][0][2] - kq_['moc'][0][1]
    assert o_.shape == (2, 6 * NN.SR) and abs(kq_['lufs'] + 14) < .3 and kq_['dinh'] < -1.8 and noi_ > 5, (kq_['lufs'], kq_['dinh'], noi_)
    print(f"  OK  bộ âm dày 23/12: {len(A2.BANK_LOP)} tiếng nhiều lớp, phối cuối {kq_['lufs']:.1f} LUFS, đỉnh {kq_['dinh']:.1f} dBTP, cú ẦM nổi hơn nhạc {noi_:+.1f} LU")
except Exception as e:
    loi.append(f'bộ âm dày: {e}')
    print(f'  LỖI bộ âm dày: {e}')
    traceback.print_exc()

# Lớp kịch bản 23/12: chấm kịch bản trước khi dựng, đồ vẽ bột – nhà – ổ bánh
try:
    import numpy as np, cairocffi as cairo, do_ve_tap12 as V
    KB = os.path.join(ENGINE, 'kich_ban'); goi_ = lambda *a: subprocess.run([sys.executable, '-I', os.path.join(KB, 'cham_kich_ban.py'), *a], capture_output=True, text=True)
    r_ = goi_('cham', '--gon', *(os.path.join(KB, 'tap_cu', f'tap{x}.kb') for x in ('00', '08', '09'))); diem_ = [int(l.split('/100')[0].split()[-1]) for l in r_.stdout.splitlines() if l.startswith('##')]
    assert diem_ == [18, 61, 77] and r_.returncode == 1, (diem_, r_.stderr[-200:])
    with tempfile.TemporaryDirectory() as td:
        hong = os.path.join(td, 'hong.kb'); open(hong, 'w', encoding='utf-8').write('tap: 1\ndai: 5\n---\n0 | MOC | Gạo | nhà | A | | | den=abc\n'); r_ = goi_('cham', hong)
        assert r_.stderr.startswith('Lỗi:'), r_.stderr[-200:]
        mau_ = os.path.join(td, 'mau.kb'); open(mau_, 'w', encoding='utf-8').write(goi_('mau').stdout); assert '/100' in goi_('cham', mau_).stdout
        # lời thoại: bắt câu cũ, khuôn cũ, giọng thu phát lại; cho qua câu mới; cố ý lặp chỉ được một chỗ
        lt_ = lambda *cau_: (open(mau_, 'w', encoding='utf-8').write('tap: 99\ndai: 30\n---\n' + '\n'.join(f'{i} | HAU | Gạo | x | {a} | {b} | VÌ VẬY | {c}' for i, (a, b, c) in enumerate(cau_))), goi_('loi_thoai', mau_))[1]
        r_ = lt_(('Ủa, cái gì vậy?', '', ''), ('Theo dõi để coi tiếp nha!', 'cm_a_a_a', '')); assert r_.returncode == 1 and r_.stdout.count('⛔') == 3 and '0% câu mới' in r_.stdout, r_.stdout[-600:]
        r_ = lt_(('Nhưng thành bồn… cao quá trời!', '', ''), ('Ăn hết nhà, tối nay NGỦ ĐÂU?', '', ''), ('Đói quá hay là mình nằm?', '', '')); assert '"Ăn hết nhà… tối nay NGỦ ĐÂU?!" (Tập 12)' in r_.stdout and 'y hệt "Nhưng thành bồn' in r_.stdout, r_.stdout[-600:]   # câu chép y nguyên có dính khuôn vẫn phải bắt
        r_ = lt_(('Ai để đất ở đây vậy?!', '', ''), ('Xin lỗi cái nhà nha.', '', '')); assert r_.returncode == 0 and '100% câu mới' in r_.stdout and '⛔' not in r_.stdout, r_.stdout[-600:]
        r_ = lt_(('Ủa, cái gì vậy?', '', 'co_y=lật nghĩa'), ('Ngộ ghê ta', '', '')); assert r_.returncode == 0 and 'cố ý' in r_.stdout, r_.stdout[-600:]
        r_ = lt_(('Bạn ăn CỬA hay VÁCH trước?', '', ''), ('Ai để đất ở đây vậy?!', '', '')); assert 'chỉ đổi một chữ so với "Bạn ăn CỬA hay MÁI trước?" (Tập 12)' in r_.stdout and '50% câu mới' in r_.stdout, r_.stdout[-600:]   # câu khuôn đổi một chữ
        r_ = lt_(('', '', ''), ('', '', '')); assert r_.returncode == 2, 'file không có chữ phải trả mã 2'
    r_ = goi_('loi_thoai'); assert r_.returncode == 0 and '| TUA LẠI… |' in r_.stdout and 'cm_a_a_a' in r_.stdout, r_.stderr[-200:]
    r_ = goi_('goi_y', 'Trâu', 'hoang'); assert r_.returncode == 0 and 'câu chưa dùng' in r_.stdout and goi_('goi_y', 'Ma').stderr.startswith('Lỗi:'), r_.stderr[-200:]
    for f_ in (lambda c: V.bot(c, 540, 1500, 500, 500, 'non', 'lu', .5), lambda c: V.nha(c, 540, 1500, 700, 800, 1, 1, 1, 1), lambda c: V.nha(c, 540, 1500, 700, 800, do=.6, mai=.4), lambda c: V.banh(c, 540, 1500, 700, 800, .6),
               lambda c: V.hu_men(c, 540, 900, 300), lambda c: V.lu(c, 540, 1500, 400), lambda c: V.thau(c, 540, 1500, 400), lambda c: V.vach_nam(c, 540, 1500, 700, 800), lambda c: V.vun(c, 540, 1500, 400), lambda c: V.khoi(c, 540, 1500, .3), lambda c: V.nha_xa(c, 540, 1500, 600, 780), lambda c: V.ket_cua(c, 540, 1500, 1000, 1180, lot=.4)):
        sf_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920); f_(cairo.Context(sf_)); assert np.frombuffer(sf_.get_data(), np.uint8).any(), 'hàm vẽ ra khung trống'
    print(f'  OK  chấm kịch bản {diem_}, file hỏng báo lỗi gọn, lời thoại lặp bị bắt, 12 hàm vẽ Tập 12')
except Exception as e:
    loi.append(f'kịch bản: {e}')
    print(f'  LỖI kịch bản: {e}')
    traceback.print_exc()

# Lớp hình ảnh 23/12 và nhạc Tập 12 xếp sẵn: bật hình mới, vẽ một khung, rồi trả về như cũ
try:
    import numpy as np, cairocffi as cairo, nang_cap as NC, boi_canh as BC, dieu_nhay as D, do_ve_tap12 as V, nhac_nen_tap12 as E12, do_loa_dien_thoai as DL
    def mat_(bc, **k):
        sf_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, 500, 600); D.ve(cairo.Context(sf_), 'gao', 250, 520, 260, D.P(), bc, (.6, 0), 0, ('non',), .3); return np.frombuffer(sf_.get_data(), np.uint8).copy()
    cu_ = mat_('vui'); NC.bat_hinh_moi((.5, -.85)); moi_ = mat_('vui'); them_ = [mat_(b) for b in ('nghi', 'ranh', 'gian', 'buon', 'lo')]
    md_ = NC.dien_mat(1.3, [(0, 'vui', (.7, 0)), (1.25, 'hoang', (0, 0))]); p_ = D.theo_da(lambda t: (400 + 300 * t, 1560, D.nhun(t)), 1.0)
    cam_ = BC.giu_khung(BC.may(.5, [BC.co_canh(0, 'vua', 400, 1560, 500), *BC.cat(.4, BC.co_canh(.4, 'vua', 400, 1560, 500), BC.co_canh(.4, 'can', 400, 1560, 500))]), [(300, 1060, 500, 1565)])
    a_ = V.san(hinh_moi=True).ve(.5, ve_nhan_vat=lambda c: D.ve(c, 'gao', 400, 1560, 260, p_, md_['bieu_cam'], md_['look'], md_['chop'], ('non',), .5), bong=[(400, 1562, 90, 14, .6)], **cam_)
    NC.bat_hinh_moi(bat=False); assert (mat_('vui') == cu_).all() and (moi_ != cu_).any() and all((x != moi_).any() for x in them_), 'tắt hình mới phải ra đúng nét cũ'
    assert a_.shape == (1920, 1080, 3) and a_.std() > 15
    m_ = E12.ban(); x_ = E12.phoi(m_); lang_ = np.abs(x_[:, int(14.2 * 44100):int(14.45 * 44100)]).max(); assert abs(x_.shape[1] / 44100 - 32) < .1 and lang_ < .01 and abs(DL.do(x_, ())['lufs'] + 14) < .3, (x_.shape, lang_)
    print('  OK  hình mới 23/12: mặt quay, 5 biểu cảm thêm, theo_da, co_canh, giu_khung, nền cọ; tắt đi ra đúng nét cũ; nhạc Tập 12 32 giây có quãng im')
except Exception as e:
    loi.append(f'hình mới: {e}')
    print(f'  LỖI hình mới: {e}')
    traceback.print_exc()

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
    import boi_canh as _BC; from core import frame as _frame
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

# Xưởng 23/12: đạo cụ Tập 8, Tập 7 trong dao_cu + anh_sang.phu_dem vẽ GIỐNG HỆT bản trong file tập
def _ve(f):
    import numpy as _np, cairocffi as _cairo
    s_ = _cairo.ImageSurface(_cairo.FORMAT_ARGB32, 1080, 1920); c_ = _cairo.Context(s_); f(c_); s_.flush()
    return _np.frombuffer(s_.get_data(), _np.uint8).astype(int)


try:
    import numpy as _np
    import dao_cu as D, ep08_noel as E8, ep07_dua as E7, anh_sang as A
    ca = [('mu_noel', lambda c: E8.mu_noel(c, 400, 900, 180, 0.1, 1.05, 0.4, 1.3, 0.2), lambda c: D.mu_noel(c, 400, 900, 180, 0.1, 1.05, 0.4, 1.3, 0.2)),
          ('hop_qua', lambda c: E8.hop_qua(c, 500, 1200, 220, 0.2, 0.6), lambda c: D.hop_qua(c, 500, 1200, 220, 0.2, 0.6)),
          ('vo_noel', lambda c: E8.vo(c, 2.1, 0.3, 0.4, 0.05, 1, 1), lambda c: D.vo_noel(c, E8.NX, E8.NY, 2.1, 0.3, 0.4, 0.05, 1, 1)),
          ('chan_kech', lambda c: E8.chan_kech(c, 0.7, 500, 1000, 150), lambda c: D.chan_kech(c, 0.7, 500, 1000, 150)),
          ('trai_dua', lambda c: [E7.trai_dua(c, 400, 900, 90, 0.2, n) for n in (0, 0.5, 1)], lambda c: [D.trai_dua(c, 400, 900, 90, 0.2, n) for n in (0, 0.5, 1)]),
          ('chay', lambda c: E7.chay(c, 300, 800, 0.7), lambda c: D.chay(c, 300, 800, 0.7)),
          ('khay', lambda c: [E7.khay(c, 'sau', 0, 0.8), E7.khay(c, 'truoc', 0.7)], lambda c: [D.khay(c, E7.KX, E7.KW, 'sau', 0, 0.8), D.khay(c, E7.KX, E7.KW, 'truoc', 0.7)]),
          ('keo_vien', lambda c: E7.keo_vien(c, 300, 800, 1.3, 0.4), lambda c: D.keo_vien(c, 300, 800, 1.3, 0.4)),
          ('cay_can', lambda c: E7.cay_can(c, 300, 800, 0.4), lambda c: D.cay_can(c, 300, 800, 0.4)),
          ('voi_nuoc', lambda c: E7.voi_nuoc(c, 500, 1400, 600, 1.7), lambda c: D.voi_nuoc(c, 500, 1400, 600, 1.7))]
    for ten_, f1, f2 in ca:
        a_, b_ = _ve(f1), _ve(f2)
        assert (a_ > 0).sum() > 1000 and _np.abs(a_ - b_).max() == 0, f'{ten_} vẽ khác bản trong file tập'
    _ve(lambda c: D.hop_qua(c, 500, 1200, 200, mau='#d8343a', mau_no='#ffffff')); _ve(lambda c: D.khay(c, 540, 400, 'sau', cat=1, mau_keo='#e8c070'))
    img_ = (_np.random.RandomState(1).rand(1920, 1080, 3) * 255).astype(_np.uint8)
    cam_ = dict(zoom=1.45, tam_zoom=(540, 1150), may_x=0, rung=(0, 0))
    assert _np.array_equal(E8.dem(img_, cam_, 0), A.phu_dem(img_, E8.proj(cam_, E8.NX + 60, E8.NY + 180), 380 * 1.16)), 'phu_dem khác dem() Tập 8'
    print(f'  OK  dao_cu đạo cụ Tập 8 + Tập 7 ({len(ca)} hàm) và anh_sang.phu_dem: giống hệt file tập, tuỳ chọn màu chạy được')
except Exception as e:
    loi.append(f'đạo cụ Tập 7–8: {e}')
    print(f'  LỖI đạo cụ Tập 7–8: {e}')
    traceback.print_exc()

# Xưởng 23/12 (Tập 9): bối cảnh 'bep', nồi cơm điện, cơm, chén, hơi (dao_cu), thoai + cham (nang_cap) GIỐNG HỆT ep09_noicom.py
try:
    import numpy as _np, dao_cu as D, ep09_noicom as E9, nang_cap as NC, boi_canh as BC_, kiem_duyet_tu_dong as kd
    img_ = (_np.random.RandomState(1).rand(1920, 1080, 3) * 255).astype(_np.uint8)
    ca9 = [('noi_sau', lambda c: E9.noi_sau(c, 1, 0.4), lambda c: D.noi_sau(c)),
           ('noi_truoc', lambda c: E9.noi_truoc(c, 1.3, 1, 5, 0.8), lambda c: D.noi_truoc(c, 1.3, den=1, rung=5, vet=0.8)),
           ('nap', lambda c: [E9.nap(c, m, 1.1, 4, 0.5) for m in (0.0, 0.7)], lambda c: [D.nap(c, m, 1.1, rung=4, mu=0.5) for m in (0.0, 0.7)]),
           ('hoi', lambda c: E9.hoi(c, 500, 900, 1.7), lambda c: D.hoi(c, 500, 900, 1.7)),
           ('bong_bong', lambda c: E9.bong_bong(c, 1.7), lambda c: D.bong_bong(c, E9.CX, E9.RIM, 1.7)),
           ('com', lambda c: E9.com(c, 500, 900, 200, 150), lambda c: D.com(c, 500, 900, 200, 150)),
           ('gao_com', lambda c: E9.gao_com(c, 540, 900, 1.0, 'hoang', (0, 0), 0, 1.2, (1, 0.5), 5, 0.8), lambda c: D.gao_com(c, 540, 900, 1.0, 'hoang', (0, 0), 0, 1.2, (1, 0.5), 5, 0.8)),
           ('chen', lambda c: E9.chen(c, 300, 800, 1.2), lambda c: D.chen(c, 300, 800, 1.2)),
           ('thoai', lambda c: E9.thoai(c, 'Thơm quá!', 500, 600, 420, 900), lambda c: NC.thoai(c, 'Thơm quá!', 500, 600, 420, 900))]
    for ten_, f1, f2 in ca9:
        a_, b_ = _ve(f1), _ve(f2)
        assert (a_ > 0).sum() > 1000 and _np.abs(a_ - b_).max() == 0, f'{ten_} vẽ khác bản trong ep09'
    _ve(lambda c: [D.noi_sau(c, 300, 1500, 0.6), c.save(), D.cat_vom(c, 300, 1500, 0.6), D.com(c, 300, 1230, 100, 80), c.restore(), D.noi_truoc(c, 0.5, 300, 1500, 0.6), D.nap(c, 0, 0.5, 300, 1500, 0.6)])
    assert _np.array_equal(E9.cham(img_), NC.cham(img_)) and not _np.array_equal(NC.cham(img_, (0.3, 0.4)), NC.cham(img_)), 'cham khác bản trong ep09'
    cam_ = BC_.may(0, [(0, (560, 1300), (540, 1130), 1.3)])
    assert _np.array_equal(E9.canh().ve(1.0, **cam_), BC_.lay('bep').ve(1.0, **cam_)), "bối cảnh 'bep' khác ep09"
    assert kd.kiem_tap(E9.__file__)['khoang_trong'] == [] and (14.77, 'chữ SẬP!') in [(round(a, 2), b) for a, b in kd.kiem_tap(E9.__file__)['nhip']], '--tap không đọc được mốc hằng số của ep09'
    print(f"  OK  Tập 9: bối cảnh 'bep', {len(ca9)} hàm vẽ và cham giống hệt ep09_noicom.py; --tap đọc được mốc hằng số và bong bóng thoai")
except Exception as e:
    loi.append(f'Tập 9: {e}')
    print(f'  LỖI Tập 9: {e}')
    traceback.print_exc()

# Xưởng 23/12: bộ nhảy múa + giọng cửa miệng phải chạy được khi KHÔNG có file giọng (kho công khai không chứa giọng)
try:
    import numpy as _np, am_thanh2 as A2, dieu_nhay as DN, nhac_nhay as NN, bai_tiec as BT, giong_cua_mieng as GC
    def _khong(): raise FileNotFoundError
    giu = (GC.thu_muc, NN.GIONG); GC.thu_muc = _khong; NN.GIONG = '/khong/co/'; GC._doc_cache.cache_clear()
    try:
        assert not GC.co_giong() and not NN.co_giong()
        for k_ in GC.CAU:
            x_ = GC.doc(k_); assert _np.isfinite(x_).all() and 0.2 < len(x_) / GC.SR < 2.5, k_
        GC.dang_ky(A2)
        with tempfile.TemporaryDirectory() as td:
            A2.tron(os.path.join(td, 'a.wav'), 3.0, [(0.5, 'cm_troi_dat_oi'), (1.8, 'cm_hihi', 0.8)], nen_kieu='bep'); assert os.path.getsize(os.path.join(td, 'a.wav')) > 400000
        for m_ in (67, 72, 79):          # hát tổng hợp đúng nốt (sai dưới nửa cung), đúng độ dài
            x_ = NN.la([(m_, 0.5)]); y_ = _np.abs(_np.fft.rfft(x_[4000:18000] * _np.hanning(14000), 1 << 18)); f_ = _np.fft.rfftfreq(1 << 18, 1 / NN.SR)
            v_ = (f_ > NN.mf(m_) * 0.8) & (f_ < NN.mf(m_) * 1.25); d_ = f_[v_][y_[v_].argmax()]
            assert abs(12 * _np.log2(d_ / NN.mf(m_))) < 0.5 and abs(len(x_) - 0.5 * NN.SR) < 300, f'la({m_}) ra {d_:.0f} Hz'
        m_, kk_ = BT.lam(34.0); o_ = m_.tron(kk_, BT.MUC); assert _np.isfinite(o_).all() and o_.shape == (2, 34 * NN.SR) and _np.abs(o_).max() > 0.3
    finally:
        GC.thu_muc, NN.GIONG = giu; GC._doc_cache.cache_clear()
    for l_ in DN.LOAI:
        for p_ in (DN.nhun(1.3), DN.lac(0.4), DN.dam(1.8, 2), DN.bay(2.7, 2), DN.xoay(1.2), DN.deo(1.6), DN.vo_tay(0.3), DN.rut_re(2), DN.tao_dang(1, 0, 2)):
            assert (_ve(lambda c: DN.ve(c, l_, 540, 1300, 200, p_, 'cuoi', pk=('non', 'chuong'), t=0.3)) > 0).sum() > 5000, l_
    print(f'  OK  bộ nhảy múa (5 bạn × 9 động tác, bài Trâu Dậm 34 s) + 12 câu cửa miệng: chạy được khi không có file giọng')
except Exception as e:
    loi.append(f'bộ nhảy/giọng: {e}')
    print(f'  LỖI bộ nhảy/giọng: {e}')
    traceback.print_exc()

# Xưởng 24/12 (Tập 10–11): chữ song ngữ, máy quay trong thư viện GIỐNG HỆT bản trong file tập; hai bản sửa lỗi hình mặc định TẮT; nhạc chạy được khi không có file giọng
try:
    import numpy as _np, anh_sang as A, boi_canh as BC_, nang_cap as NC, dieu_nhay as DN, ruong_muoi as RM, bien_bo as BB, nhac_nhay as NN
    import ep_tiec_nhac as ETN, ep10_muoi as E10, ep11_hocboi as E11, ep08_noel as E8, bai_muoi as BM, bai_hocboi as BH, kiem_duyet_tu_dong as kd
    ca = [('phu_de', lambda c: ETN.cap(c, 'Muối hút hết nước…\nteo rồi!', 'Shrinking!', 1.1, 1.0, 3.0, 400, 56), lambda c: NC.phu_de(c, 'Muối hút hết nước…\nteo rồi!', 'Shrinking!', 1.1, 1.0, 3.0, 400, 56)),
          ('thoai_sn', lambda c: ETN.thoai(c, 'Đi BIỂN\nhông?', 'Beach?', 500, 600, 420, 1100, 2.0, 1.0, 3.0, 60), lambda c: NC.thoai_sn(c, 'Đi BIỂN\nhông?', 'Beach?', 500, 600, 420, 1100, 2.0, 1.0, 3.0, 60)),
          ('the_buoc', lambda c: E10.the_buoc(c, 22.6, 22), lambda c: NC.the_buoc(c, 0.6 / E10.PH, E10.BUOC))]
    for ten_, f1, f2 in ca:
        a_, b_ = _ve(f1), _ve(f2)
        assert (a_ > 0).sum() > 1000 and _np.abs(a_ - b_).max() == 0, f'{ten_} vẽ khác bản trong file tập'
    for cam_ in (E10.cam_(9.4), E10.cam_(15.2), BC_.may(0, [(0, (40, 1700), (540, 1100), 1.05)]), BC_.may(0, [(0, (1200, 900), (540, 1100), 1.3)])):
        assert E10.kep_may(cam_) == BC_.kep_may(cam_) and E8.proj(cam_, 300, 900) == BC_.proj(cam_, 300, 900), 'kep_may/proj khác file tập'
    assert not A.MEP_LIEN and not NC.VIEN_MIENG, 'bản sửa lỗi phải mặc định TẮT để tập cũ không đổi'
    nhe_ = lambda c: DN.ve(c, 'nep', 540, 1300, 300, DN.P(), 'nham'); lop_ = _np.zeros((200, 200, 4), _np.uint8); lop_[60:, 40:160] = 255
    m0, l0 = _ve(nhe_), A.to_bong_nhan_vat(lop_, (.5, -.8)); sang_ = A.to_bong_nhan_vat(lop_, (.5, .8)); BC_.chuan_moi()
    try:
        assert 200 < (_np.abs(_ve(nhe_) - m0) > 0).sum() < 60000, 'VIEN_MIENG không thêm viền miệng'
        moi_ = A.to_bong_nhan_vat(lop_, (.5, .8), mep_lien=True)
        assert sang_[-3, 80, 0] < moi_[-3, 80, 0] - 20 and _np.array_equal(A.to_bong_nhan_vat(lop_, (.5, -.8)), l0), 'mep_lien không bỏ được vệt nắng ở mép khung'
    finally:
        A.MEP_LIEN = NC.VIEN_MIENG = False
    giu = NN.GIONG; NN.GIONG = '/khong/co/'
    try:
        for ten_, m_, d_ in (('bai_muoi', BM.lam()[0], 32.0), ('bai_hocboi', BH.lam(), BH.DUR)):
            assert abs(m_.n / NN.SR - d_) < .1 and all(_np.isfinite(k_).all() for k_ in m_.k.values()) and _np.abs(m_.k['nhac']).max() > .2, ten_
    finally:
        NN.GIONG = giu
    assert abs(kd.kiem_tap(E11.__file__)['tong_giay'] - E11.DUR) < 1e-6, '--tap không đọc được độ dài cảnh viết bằng hằng số'
    print('  OK  Tập 10–11: phu_de, thoai_sn, the_buoc, kep_may, proj giống hệt file tập; chuan_moi() bật đúng 2 bản sửa; nhạc hai tập chạy được khi không có file giọng')
except Exception as e:
    loi.append(f'Tập 10–11: {e}')
    print(f'  LỖI Tập 10–11: {e}')
    traceback.print_exc()

# Trend riêng của Hạt Gạo (24/12)
try:
    import numpy as _np, trend_rieng as TR, nhac_nhay as NN, dieu_nhay as DN, nang_cap as NC, ruong_muoi as RM_
    NC.bat_hinh_moi(bat=False)
    try: TR.mat_tru_tui(0); raise AssertionError('chưa bật hình mới mà không báo')
    except RuntimeError: pass
    NC.bat_hinh_moi((.5, -.85))
    for kieu_ in ('khoe', 'xiu'):
        ds_ = [TR.tru_tui(b_, kieu_) for b_ in (0.9, 1.9, 2.9, 4.5)]; assert len({(round(p_['rot'], 2), round(p_['sq'], 2)) for p_ in ds_}) == 4, f'{kieu_}: bốn dáng phải khác nhau'
        assert all(abs(q_) < 200 for i_ in range(130) for v_ in [TR.tru_tui(i_ / 20 - 1, kieu_)] for t_ in v_['tay'] for q_ in t_), 'tay bay khỏi người'
        for loai_ in ('gao', 'nep', 'caphe', 'muoi'):
            anh_ = _ve(lambda c: ((DN.ve if loai_ != 'muoi' else lambda c, _, *a: RM_.muoi(c, *a))(c, loai_, 540, 1300, 300, ds_[3], *TR.mat_tru_tui(4.5, kieu_)), TR.tay_chi(c, loai_, 540, 1300, 300, ds_[3], 4.5, kieu_)))
            assert (anh_ > 0).sum() > 5000, f'{loai_} không vẽ được điệu bộ'
    try: _ve(lambda c: TR.tay_chi(c, 'trau', 540, 1300, 300, ds_[3], 4.5)); raise AssertionError('trâu phải báo lỗi')
    except ValueError: pass
    chu_ = _ve(lambda c: TR.chu_tru_tui(c, 3.0, 0, .5, 'ĐƯỢC NGHỈ HỌC THÊM', 'x', giu=9)).reshape(1920, 1080, 4); assert not chu_[:, :60].any() and not chu_[:, -60:].any(), 'chữ dài tràn khung'
    assert not _ve(lambda c: TR.chu_tru_tui(c, 1.6, 0, .5, 'SỢ', 'x', dut=True)).any() and _ve(lambda c: TR.chu_tru_tui(c, 1.4, 0, .5, 'SỢ', 'x', dut=True)).any(), 'dut phải tắt chữ trước TUI'
    goi_ = []; TR.canh_ba_mat(2.45, (1.0, 1.75, 2.5, 4.0), vat=lambda c, x, y, s, u, n: goi_.append(n)); TR.canh_ba_mat(3.0, (1.0, 1.75, 2.5, 4.0), vat=lambda c, x, y, s, u, n: goi_.append(n)); assert goi_ == [1, 2], goi_
    moc_ = (1.0, 1.75, 2.5, 4.0); mau_ = [TR.canh_ba_mat(t_, moc_)[5, 5].astype(int) for t_ in (1.4, 2.1, 3.2)]
    assert min(_np.abs(mau_[i_] - mau_[j_]).sum() for i_, j_ in ((0, 1), (0, 2), (1, 2))) > 60, 'ba mặt phải ba màu nền khác nhau'
    assert (_ve(lambda c: TR.o_trong(c, 1.0, 0, 3)) > 0).sum() > 100000 and not _ve(lambda c: TR.o_trong(c, 4.0, 0, 3)).any(), 'thẻ điền chỗ trống'
    giu = NN.GIONG; NN.GIONG = '/khong/co/'
    try:
        m_ = NN.Ban(8.0); m_.them('nhac', NN.moc2(60, 7.5), 0, .5); TR.lo_im(m_, 1.0, .5); im_ = _np.abs(m_.k['nhac'][..., int(1.2 * NN.SR):int(3.0 * NN.SR)]).max()
        TR.nhac_tru_tui(m_, 1.0, .5, 'khoe'); TR.nhac_tru_tui(m_, 4.0, .5, 'xiu'); TR.nhac_ba_mat(m_, (6.5, 6.9, 7.3, 8.0))
        assert im_ == 0 and all(_np.isfinite(k_).all() for k_ in m_.k.values()) and _np.abs(m_.k['giong']).max() > .05, 'nhạc trend khi không có file giọng'
    finally:
        NN.GIONG = giu
    print('  OK  trend_rieng: hai kiểu TRỪ TUI, bốn nhân vật, ba mặt, thẻ điền chỗ trống, nhạc chạy được khi không có file giọng')
except Exception as e:
    loi.append(f'trend_rieng: {e}')
    print(f'  LỖI trend_rieng: {e}')
    traceback.print_exc()
finally:
    NC.bat_hinh_moi(bat=False)

# Công cụ buổi học 22/12
try:
    sys.path.insert(0, os.path.join(ROOT, 'thu_nghiem', 'hoc'))
    from cho_dong import cho_dong; from doi_chieu_giu_chan import phan_tich
    k_ = [cho_dong(t_ / 30, 1) for t_ in range(300)]
    assert all(0.97 < v['sq'] < 1.03 and -6 <= v['dy'] <= 0 for v in k_) and 5 < sum(v['chop'] for v in k_) < 25
    p_ = phan_tich([(q / 20, 1.0 if q < 5 else 0.5) for q in range(21)], 20, [(1, 'a'), (3, 'b'), (8, 'c')])
    assert p_['doc'][0]['khoang_trong'] == [(3, 8, 'b', 'c')], p_
    print('  OK  thu_nghiem/hoc: cho_dong.py, doi_chieu_giu_chan.py')
except Exception as e:
    loi.append(f'thu_nghiem/hoc: {e}')
    print(f'  LỖI thu_nghiem/hoc: {e}')

# Cách quay và chia cảnh (24/12)
try:
    import numpy as np, cach_quay as CQ, boi_canh as BC_
    r_ = np.random.RandomState(1); import cv2 as cv_
    A_, B_ = (cv_.resize(r_.randint(0, 255, (24, 14, 3), np.uint8), (1080, 1920), interpolation=cv_.INTER_CUBIC) for _ in range(2)); du = lambda x, n: (_ for _ in ()).throw(AssertionError(f'{n}: ảnh ra sai cỡ')) if x.shape != (1920, 1080, 3) or x.dtype != np.uint8 else x
    for n_, f_ in (('nghieng', lambda: CQ.nghieng(A_, 0)), ('goc_thap', lambda: CQ.goc_thap(A_, 0)), ('goc_cao', lambda: CQ.goc_cao(A_, 0)), ('mat_ca', lambda: CQ.mat_ca(A_, 0)), ('vach_toc', lambda: CQ.vach_toc(A_, 0)),
                   ('khep', lambda: CQ.khep(A_, 1500)), ('o_phu', lambda: CQ.o_phu(A_, B_, 0)), ('nhoe máy đứng', lambda: CQ.nhoe(A_, lambda t: BC_.may(0, [(0, (500, 1000), (540, 960), 1.5)]), 1.0))):
        assert np.array_equal(f_(), A_), f'{n_}: mức 0 phải trả lại đúng ảnh cũ'
    assert np.abs(CQ.mat_ca(A_, .012).astype(int) - A_).mean() < 6, 'mat_ca lệch lưới'
    for kieu_, o_ in (('vut', {}), ('xuyen', {}), ('khep', dict(hinh='non')), ('non_lan', {}), ('khop', dict(a=(400, 900, 150), b=(600, 1000, 220))), ('xe', {}), ('day', {}), ('xoay', {})):
        assert np.array_equal(CQ.chuyen(kieu_, A_, B_, 0, **o_), A_) and np.array_equal(CQ.chuyen(kieu_, A_, B_, 1, **o_), B_), f'{kieu_}: hai đầu phải trùng cảnh trước, cảnh sau'
        x_ = du(CQ.chuyen(kieu_, lambda: A_, lambda: B_, .45, **o_), kieu_); assert not np.array_equal(x_, A_) and not np.array_equal(x_, B_), kieu_
    for n_, x_ in (('nghieng', CQ.nghieng(A_, 9)), ('mat_ca', CQ.mat_ca(A_)), ('tam_anh', CQ.tam_anh(A_, .5)), ('nen_tren', CQ.nen_tren(x0=-50, y0=99)), ('qua_vat', CQ.qua_vat(A_, CQ.la_gan))) + tuple((h_, CQ.lo_nhin(A_, h_)) for h_ in ('tron', 'non', 'sao', 'tim', 'o_khoa', 'ong_nhom')): du(x_, n_)
    for b_, n_ in (('ngang2', 2), ('ngang3', 3), ('doc2', 2), ('mot_tren_hai_duoi', 3)): du(CQ.chia_o([(.1 * i, 'trai', A_, (500, 900, 1.2)) for i in range(n_)], 1, b_), b_)
    cam_, co_ = CQ.chong_mat(1, 500, 1400); assert abs(cam_['zoom'] * co_ - CQ.chong_mat(0, 500, 1400)[0]['zoom']) < 1e-9, 'chong_mat: nhân vật phải giữ nguyên cỡ'
    m_ = [(0, (500, 1200), (540, 960), 1.2), (1, (600, 1300), (540, 960), 2.4)]; assert abs(CQ.may_dap(.99, m_)['zoom'] - 1.2) < 1e-9 and abs(CQ.may_dap(1.5, m_)['zoom'] - 2.4) < 1e-9, 'may_dap phải đứng yên giữa hai nấc'
    assert abs(CQ.doi_toc(.5, [(0, 0), (1, 2)]) - 1) < 1e-9 and CQ.nac(.49, 4) == .25
    so_ = {'8': ['mo_tua_lai'], '13': ['lo_nhin', 'khep', 'vut']}; assert [n_ for n_, *_ in CQ.goi_y(['ket_phim'], so=so_)[0][1]] == ['khep (vừa dùng)'] and all(n_ not in ('lo_nhin', 'mo_tua_lai') for n_, *_ in CQ.goi_y(['mo_phim'], so=so_)[0][1])
    mau_ = os.path.join(ROOT, 'thu_nghiem', 'cach_quay', 'mau_trom_xoai.py'); assert {'lo_nhin', 'tu_tren', 'goc_thap', 'chia_o', 'non_lan', 'khep'} <= set(CQ.doc_tap(mau_)) and CQ.doc_tap(os.path.join(ENGINE, 'ep11_hocboi.py')) == ['mo_tua_lai']
    for hinh_ in ('non', 'sao', 'tim', 'o_khoa', 'ong_nhom', 'tron'):      # màn khép vừa bắt đầu thì khung còn nguyên, không bật góc tối
        assert (np.abs(CQ.khep(A_, 1399, 540, 1000, hinh_).astype(int) - A_).max(axis=2) > 8).mean() < .005, hinh_
    try: CQ.ghi_so('Tap14', mau_); raise AssertionError('sổ nhận số tập sai')
    except ValueError: pass
    print('  OK  cach_quay: mức 0 giữ nguyên ảnh, 8 kiểu chuyển cảnh, 6 hình lỗ nhìn, 4 bố cục ô, đường máy, gợi ý và sổ đã dùng')
except Exception as e:
    loi.append(f'cach_quay: {e}')
    print(f'  LỖI cach_quay: {e}')
    traceback.print_exc()

# Xưởng 24/12 (SKILL.md 3p): bàn tay có ngón, nền rõ, tiền cảnh, giữ dáng sống, không gian, giai điệu nổi, kèn và đàn xếp thật hơn. Mặc định TẮT thì y như cũ.
try:
    import numpy as np, nang_cap as NC, dieu_nhay as DN, boi_canh as BC_, nhac_nhay as NN, am_thanh2 as A2, do_ve_tap12 as V12
    hinh_cu = dict(NC.HINH); NC.bat_hinh_moi((.5, -.85)); p_ = DN.P(tay=((-50, 20), (52, -26)))
    ve_ = lambda p=p_: _ve(lambda c: (DN.ve(c, 'gao', 330, 1500, 300, p, 'vui', (0, 0), 0, ('non',), .4), DN.ve(c, 'nep', 760, 1500, 260, DN.P(), 'to_mo', (0, 0), 0, ('khan',), .4)))
    cu_ = ve_(); NC.bat_ban_tay(); moi_ = ve_(); an_ = ve_(dict(p_, bt=('an', 'an'))); NC.bat_ban_tay(False, False); lai_ = ve_()
    assert np.array_equal(cu_, lai_), 'tắt bat_ban_tay phải trả lại đúng hình cũ'
    assert not np.array_equal(cu_, moi_) and not np.array_equal(moi_, an_), 'bat_ban_tay không đổi gì, hoặc bt="an" không giấu tay'
    for kieu_ in NC.TAY: assert (_ve(lambda c: NC.ban_tay(c, 500, 900, 60, .4, kieu_)) > 0).sum() > 5000, kieu_
    NC.HINH.clear(); NC.HINH.update(hinh_cu)
    d0_, d1_ = DN.song(p_, 1.0), DN.song(p_, 1.4); assert d0_['tay'] != d1_['tay'] and abs(d0_['sq'] - 1) < .05 and p_['tay'][0] == (-50, 20), 'song phải nhích nhẹ và không sửa dáng gốc'
    assert DN.song(p_, 1.0, giat=.08) != d0_ and DN.song(p_, 1.0, giat=5) == d0_
    anh_ = np.full((1920, 1080, 3), 128, np.uint8); cam_ = dict(zoom=1.1, tam_zoom=(540, 1150), may_x=20, rung=(0, 0)); goc_ = anh_.copy()
    for kieu_ in ('co_hoa', 'co_chieu', 'lua', 'khan_gia'):
        x_ = BC_.tien_canh(anh_, cam_, .7, kieu_, cao=200); assert x_.shape == anh_.shape and np.array_equal(anh_, goc_) and np.array_equal(x_[:1300], anh_[:1300]) and (x_[1800:] != 128).mean() > .5, kieu_
    assert not np.array_equal(BC_.tien_canh(anh_, cam_, .7, 'khan_gia', cao=250), BC_.tien_canh(anh_, cam_, .7, 'khan_gia', cao=250, nhay=1.0)), 'khán giả phải nhảy khi nhay=1'
    sang_ = [(BC_.lay('vuon_xoai', hinh_moi=True, **o_).ve(1.0, **BC_.giu_khung(BC_.may(1.0, [(0, (540, 1300), (540, 1200), 1.0)]), []))[450:1250] > 205).all(axis=2).mean() for o_ in ({}, dict(nen_ro=True))]
    assert sang_[1] < sang_[0] * .6, f'nền rõ phải bớt cháy trắng: {sang_}'
    for k_ in ('vuon', 'ruong', 'bien', 'bep', 'san_khau', 'dem'): x_ = A2.canh(k_, 2.0); assert x_.shape == (2, 88200) and np.isfinite(x_).all() and .03 < np.sqrt((x_ ** 2).mean()) < .05 and np.array_equal(x_, A2.canh(k_, 2.0)), k_
    try: A2.canh('sao_hoa', 1.0); raise AssertionError('không gian lạ phải báo lỗi')
    except ValueError: pass
    NN.lam_moi(7)
    for k_ in ('ken_that', 'tram_bong'): x_ = NN.dong([(60, .3), (None, .1), (67, .5)], k_, tru=4); assert x_.shape[0] == 2 and np.isfinite(x_).all() and .5 < np.abs(x_).max() <= 1.01, k_
    x_ = NN.xep((60, 64), .4, that=True); assert x_.shape == (2, int(.4 * NN.SR)) and np.isfinite(x_).all()
    def bai_(kenh):
        NN.lam_moi(8); m_ = NN.Ban(4.0)
        for i_ in range(8):
            if i_ < 6: m_.them(kenh, NN.moc2(76 + i_, .45, .8), .5 * i_, .3); [m_.them('nhac', NN.day2(n_, .45, .8), .5 * i_, .35) for n_ in (60, 64, 67, 72)]
        return m_
    c_, d_ = NN.phoi_cuoi(bai_('nhac')), NN.phoi_cuoi(bai_('nhac')); assert np.array_equal(c_, d_), 'phoi_cuoi phải lặp lại được'
    m_ = bai_('giai'); g_ = NN.phoi_cuoi(m_); h_ = NN.phoi_cuoi(bai_('giai'), giai_noi=-40); assert not np.array_equal(g_, h_), 'giai_noi không có tác dụng'
    import trend_rieng as TR_; m_ = bai_('giai'); TR_.lo_im(m_, 1.0, .25); assert np.abs(m_.k['giai'][:, int(1.05 * NN.SR):int(2.2 * NN.SR)]).max() < 1e-9, 'lo_im phải tắt cả kênh giai điệu'
    assert DN.tron(DN.P(), dict(DN.P(), bt=('nam', None)), 1.0)['bt'] == ('nam', None) and 'bt' not in DN.tron(dict(DN.P(), bt=('nam', None)), DN.P(), 1.0)
    r_ = lambda x: 20 * np.log10(np.sqrt((x[:, int(3.6 * NN.SR):] ** 2).mean()) + 1e-9); k_ = NN.phoi_cuoi(bai_('nhac'), canh='vuon'); assert r_(k_) > r_(c_) + 6, f'lúc nhạc tắt phải nghe được không gian: {r_(k_):.1f} so với {r_(c_):.1f}'
    print(f'  OK  Xưởng 24/12: bàn tay (tắt thì y cũ), {len(NC.TAY)} dáng tay, 4 tiền cảnh, nền rõ (cháy trắng {sang_[0]:.0%} còn {sang_[1]:.0%}), 6 không gian, giai điệu nổi, kèn, đàn xếp')
except Exception as e:
    loi.append(f'Xưởng 24/12: {e}')
    print(f'  LỖI Xưởng 24/12: {e}')
    traceback.print_exc()

# Đồ vẽ và nhạc Tập 13 (25/12, SKILL.md 3q): gà cổ dài, ba kiểu mặt xấu, biển đổi chữ, bảng điểm; mọi cảnh của tập đã vẽ ở vòng đầu
try:
    import numpy as np, nang_cap as NC, dieu_nhay as DN, do_ve_tap13 as V13, bai_dep_xau as BDX
    hinh_cu = dict(NC.HINH); NC.bat_hinh_moi((.5, -.85))
    try:
        ga_ = lambda **k: _ve(lambda c: V13.ga(c, 540, 1500, 205, .4, no=1, kinh=None, **k))
        ds_ = [ga_(), ga_(dau=(-150, -72)), ga_(duong=V13.DUONG_NO), ga_(yem=1), ga_(canh=.8), ga_(huong=0)] + [ga_(bc=b_, mo=.5) for b_ in ('them', 'hoang', 'do', 'gian', 'chong', 'ngo')]
        assert all((a_ > 0).sum() > 100000 for a_ in ds_) and len({a_.tobytes() for a_ in ds_}) == len(ds_), 'các dáng gà phải khác nhau'
        for l_ in ('gao', 'nep', 'caphe', 'muoi'):
            m_ = [_ve(lambda c: V13.xau(c, l_, 540, 1300, 300, .3, i_)) for i_ in range(3)]; assert all((a_ > 0).sum() > 50000 for a_ in m_) and not np.array_equal(m_[0], m_[1]) and not np.array_equal(m_[1], m_[2]), f'ba kiểu mặt xấu của {l_}'
        bien_ = [_ve(lambda c: V13.bien_ten(c, 1.0, chu_=x_)) for x_ in (None, ('ĐẸP!', 'PRETTY', '10', V13.XANH, 1), ('XẤU!', 'UGLY', '0', V13.DO, 1))]; assert len({a_.tobytes() for a_ in bien_}) == 3 and all(a_.any() for a_ in bien_)
        for f_ in (lambda c: V13.san_khau(c, 1.0, bien=False), lambda c: V13.bang_so(c, 540, 900, 300, '10'), lambda c: V13.bang_so(c, 540, 900, 300, '0', .4), lambda c: V13.chen(c, 540, 900, 100), lambda c: V13.dua(c, 800, 900, 500, 1000, 14), lambda c: V13.mot_dua(c, 800, 900, 500, 1000, tay=True),
                   lambda c: V13.chan_ga(c, 540, 1000, .3), lambda c: V13.no_ga(c, .3, 540, 1500, 205), lambda c: V13.la_to(c, 'GỚM!', 'EWW!', 540, 600, 180, 1.0, .5, 2), lambda c: V13.bui_(c, 540, 900, .2, 0), lambda c: V13.ghe(c, 540, 1500, 150, 0, 1, .3, 1), lambda c: V13.bang(c, 540, 900, 300, 'do'),
                   lambda c: V13.mat_to(c, .3, 'vit', kinh=False), lambda c: V13.vuong_mien(c, 540, 900, 80), lambda c: V13.soi(c, 300, 900, 700, 1000), lambda c: V13.ban_gk(c, 540, 1500, sap=1.0)): assert _ve(f_).any(), 'hàm vẽ Tập 13 ra khung trống'
    finally: NC.HINH.clear(); NC.HINH.update(hinh_cu)
    m_ = BDX.lam(); assert abs(m_.n / BDX.SR - 32) < .1 and all(np.isfinite(k_).all() for k_ in m_.k.values()) and np.abs(m_.k['giai']).max() > .2 and not np.abs(m_.k['giong']).any(), 'nhạc Tập 13 phải đủ 32 giây, không dùng kênh giọng'
    print(f'  OK  Tập 13: {len(ds_)} dáng gà, 3 kiểu mặt xấu × 4 bạn, biển đổi chữ, 16 hàm vẽ, nhạc 32 giây không cần file giọng')
except Exception as e:
    loi.append(f'Tập 13: {e}')
    print(f'  LỖI Tập 13: {e}')
    traceback.print_exc()

# Bộ cú cười (25/12, SKILL.md 3r): nhép miệng theo tiếng, cú dứt khoát, giật mình, sao va chạm, khựng khung chạm, nhoè thật
try:
    import numpy as np, nang_cap as NC, dieu_nhay as DN, cach_quay as CQ, ruong_muoi as RM_
    hinh_cu, bc3_cu = dict(NC.HINH), set(NC.BC3)
    try:
        assert NC.nhep('gian', 1.5, 1, 2, 'Nón TUI đâu?') == 'gian', 'chưa bật hình mới thì nhep phải trả lại đúng biểu cảm cũ'
        NC.bat_hinh_moi((.5, -.85)); assert NC.nhep('gian', .9, 1, 2, 'Nón TUI đâu?') == NC.nhep('gian', 2, 1, 2, 'Nón TUI đâu?') == 'gian', 'ngoài lúc nói phải trả lại biểu cảm cũ'
        assert [k_ for k_, *_ in NC._tieng('Quê giờ... gì')] == ['e', 'u', 'm', 'e'] and NC._tieng('A\u0301')[0][0] == 'a' and NC._tieng('TUI')[0][1:] > NC._tieng('tui')[0][1:], 'qu, gi, ba chấm, dấu tách rời, chữ hoa há to và lâu hơn'
        assert [k_ for k_, *_ in NC._tieng('Nón TUI đâu mất rồi… hả?!')] == ['o', 'u', 'a', 'a', 'o', 'm', 'a'] and NC._tieng('?!')[0][0] == 'm', NC._tieng('Nón TUI đâu mất rồi… hả?!')
        for bc_ in list(NC.BC3):                                                    # mọi biểu cảm, kể cả đang chuyển dần, và câu không có chữ
            for x_ in (1.02, 1.3, 1.77, 1.99): m_ = NC._bc3(NC.nhep((bc_, 'vui', .2), x_, 1, 2, 'Ủa… TRỜI ơi!')); assert m_['mt'] == NC._bc3(bc_)['mt'] and all(np.isfinite(m_['mieng'])), bc_
        ve_ = lambda bc: _ve(lambda c: (DN.ve(c, 'gao', 300, 1500, 300, DN.P(), bc, (0, 0), 0, ('non',), .4), RM_.muoi(c, 800, 1500, 260, DN.P(), bc, (0, 0), 0, .4)))
        g_, n_ = ve_('gian'), ve_(NC.nhep('gian', 1.45, 1, 2, 'Nón TUI đâu?')); assert not np.array_equal(g_, n_) and NC.ten_bc(NC.nhep('gian', 1.45, 1, 2, 'TUI')) == 'gian', 'miệng phải cử động'
    finally:
        NC.HINH.clear(); NC.HINH.update(hinh_cu); [NC.BC3.pop(k_) for k_ in set(NC.BC3) - bc3_cu]
    p_ = DN.P(tay=((-50, 20), (52, -26))); goc_ = repr(p_)
    for ham_ in (lambda t, m: DN.cu(p_, t, 2, manh=m), lambda t, m: DN.cu(p_, t, 2, manh=m, huong=(1, 0)), lambda t, m: DN.cu(p_, t, 2, manh=m, huong=(0, -1)), lambda t, m: DN.giat_minh(p_, t, 2, m)):
        assert ham_(1.5, 1) == p_ == ham_(3.4, 1) and repr(p_) == goc_, 'ngoài cú phải giữ nguyên tư thế, không sửa dáng gốc'
        for m_ in (.6, 1.6): d_ = [ham_(1.7 + i_ / 60, m_) for i_ in range(100)]; assert all(.3 < q_['sq'] < 1.8 for q_ in d_) and len({round(q_['sq'], 3) for q_ in d_}) > 20
    a_, b_, c_ = (DN.cu(p_, t_, 2, huong=(1, 0)) for t_ in (1.85, 1.95, 2.0)); assert a_['dx'] < 0 > a_['rot'] and b_['dx'] > 0 < b_['rot'] and c_['dx'] > 0, 'vung phải: lấy đà sang trái rồi mới vươn sang phải'
    assert DN.cu(p_, 1.85, 2, huong=(0, -1))['dy'] > 0 > DN.cu(p_, 1.85, 2)['dy'], 'bật lên thì thụt xuống trước, dậm thì nhón lên trước'
    a_ = DN.giat_minh(p_, 2.35, 2); assert a_['h'] > 30 and a_['ndy'] < -20 and a_['tay'][0][1] < 0 and DN.giat_minh(p_, 2.07, 2)['sq'] < .8, 'giật mình: thụt trước, rồi rời đất, nón bay, tay giơ'
    assert DN.cu(p_, 2 - 1e-9, 2)['sq'] < .8 and DN.mat_giat(2 - 1e-9, 2) == 'nham' and _ve(lambda c: DN.no_va(c, 540, 960, 300, -1e-9)).any(), 'sai số số lẻ không được làm trễ khung chạm'
    assert DN.cu(p_, 1.95, 2)['sq'] > 1.1 and DN.cu(p_, 2.0, 2)['sq'] < .8, 'vươn dài ngay trước, bẹp đúng khung chạm'
    assert [DN.mat_giat(t_, 2, 'vui', 'lo') for t_ in (1.9, 2.05, 2.2)] == ['vui', 'nham', 'lo']
    assert _ve(lambda c: DN.no_va(c, 540, 960, 300, 0)).any() and not _ve(lambda c: DN.no_va(c, 540, 960, 300, .2)).any() and not _ve(lambda c: DN.no_va(c, 540, 960, 300, -.01)).any()
    for cu_ in ((1.0,), (1.0, (1.5, .13)), (1.0, 1.2, (1.4, .14)), (1.0, 1.1), ((2.0, .1), 1.0)):    # khựng rồi chạy bù: thời gian diễn không lùi, không vượt giờ thật, bù xong thì khớp lại
        d_ = [CQ.khung_hinh(i_ / 30, cu_) for i_ in range(90)]; assert all(b_ >= a_ - 1e-9 for a_, b_ in zip(d_, d_[1:])) and all(q_ <= i_ / 30 + 1e-9 for i_, q_ in enumerate(d_)) and d_[-1] == 89 / 30 and d_[20] == 20 / 30, cu_
        for t_ in [x_ if isinstance(x_, float) else x_[0] for x_ in cu_]: assert abs(CQ.khung_hinh(t_, cu_) - t_) < 1e-9, f'khung chạm {t_} phải hiện đúng lúc: {cu_}'
    assert [round(CQ.khung_hinh(1 + i_ / 30, (1.0,)), 6) for i_ in range(4)] == [1, 1, 1, 1] and CQ.khung_hinh(1.2, ([1.0, .1],)) == CQ.khung_hinh(1.2, ((1.0, .1),)), 'khựng phải giữ đúng dáng chạm'
    dem_ = []; anh_ = lambda t: (dem_.append(t), np.full((8, 8, 3), int(100 + 100 * t), np.uint8))[1]
    assert CQ.nhoe_that(anh_, .5, khi=[(.6, .7)])[0, 0, 0] == 150 and dem_ == [.5]; dem_.clear(); x_ = CQ.nhoe_that(anh_, .65, khi=[(.6, .7)], n=8); assert len(dem_) == 8 and dem_[-1] == .65 and x_.dtype == np.uint8 and 160 <= x_[0, 0, 0] <= 165
    print('  OK  bộ cú cười: nhép miệng 13 biểu cảm, cú dứt khoát 3 hướng, giật mình, sao va chạm, khựng khung chạm không lệch giờ, nhoè thật')
except Exception as e:
    loi.append(f'bộ cú cười: {e}')
    print(f'  LỖI bộ cú cười: {e}')
    traceback.print_exc()

# Kho công khai: không được có file tiếng (giọng anh Minh giữ lại, 23/12)
try:
    ds_ = subprocess.run(['git', '-C', ROOT, 'ls-files', '-c', '-o', '--exclude-standard'], capture_output=True, text=True, check=True).stdout.splitlines()
    ds_ = [x for x in ds_ if x.lower().endswith(('.wav', '.aac', '.m4a', '.mp3', '.ogg', '.flac', '.opus', '.mp4'))]
    assert not ds_, f'có file tiếng/video trong kho: {ds_[:5]}'
    print('  OK  kho không chứa file tiếng hay video')
except (OSError, subprocess.CalledProcessError):
    print('  BỎ QUA kiểm file tiếng (không đọc được danh sách git)')
except AssertionError as e:
    loi.append(str(e)); print(f'  LỖI {e}')

print('@@' + repr(loi))
