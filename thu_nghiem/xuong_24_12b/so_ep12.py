"""So trước và sau của bộ nâng cấp 24/12 (SKILL.md 3p): dựng lại vài cảnh Tập 12, cùng kịch bản, cùng máy quay.
MOI=0 là bộ vẽ cũ, MOI=1 bật bàn tay có ngón, nền xa rõ màu, cỏ hoa trước ống kính. Chạy trong engine/:
  export PYTHONPATH=.:../../../thu_nghiem/xuong_24_12b
  MOI=1 python3 render_song_song.py so_ep12 ../out/sau.mp4 4"""
import os
import ep12_banhmi as E
from ep12_banhmi import BC, NC, V
MOI, MOOD, BPM = os.environ.get('MOI', '1') == '1', 'vui', 120
if MOI:
    NC.bat_ban_tay()
    def san():
        if not E._SAN: E._SAN.append(V.san(hinh_moi=True, nen_ro=True))
        return E._SAN[0]
    def ra(ve, t, cam, chu=None, bong=(), hop=(), sau=None, co=.75):
        cam = BC.giu_khung(cam, list(hop)); img = E.san().ve(t, ve_nhan_vat=ve, bong=bong, huong_nang=E.HN, co_nv=co, **cam)
        if co == .75 and cam['zoom'] < 1.35: img = BC.tien_canh(img, cam, t, 'co_hoa')      # cảnh rộng cùng góc thì cùng có cỏ, cận cảnh thì không
        img = E.cham(E.hau_ky(img, BC.proj(cam, *E.SUN), t, tia=0, hat=1.6, am=.12))
        if sau: img = sau(img)
        return E.ve_chu_len(img, chu) if chu else img
    E.san, E.ra = san, ra
DOAN = ((0.0, 4.0), (20.0, 28.0))                     # hai đoạn liền mạch của phim: 12 giây
SCENES = [(f, d) for f, d in E.SCENES if any(a <= E.MOC[f.__name__] < b for a, b in DOAN)]
