"""Mẫu 4 giây cho phần thư viện mới của Tập 5–6 (Xưởng 21/12): 2 s bối cảnh san_vuon_chieu + đồ Noel (ep05_noel, cảnh 2)
và 2 s cú gag Chú Trâu đằm bùn, Hạt Gạo lấm bùn (ep06_trau). Chạy (từ thư mục engine):
  PYTHONPATH=../../../thu_nghiem/hoc python3 render_song_song.py mau_tap5_6_4s /tmp/m56_hinh.mp4 4
  PYTHONPATH=../../../thu_nghiem/hoc python3 am_thanh_lop.py mau_tap5_6_4s /tmp/m56_hinh.mp4 /tmp/m56.mp4 5"""
import ep05_noel as E5, ep06_trau as E6


def canh_noel(c, t, dur=2.0):
    return E5.scene2(c, 2.0 + t, 4.0)


def canh_trau(c, t, dur=2.0):
    return E6.scene_chinh(c, 7.6 + t, 15.5)


SCENES = [(canh_noel, 2.0), (canh_trau, 2.0)]
MOOD = 'vui'
AO_NHAC = 'noel'
NHAC_CHU_DE = [(0.0, 'chu_ky'), (2.0, 'chu_ky_hut')]
SU_KIEN = [(3.05, 'bom'), (3.6, 'hihi@nep', 0.8)]
LANG = []
NEN_KIEU = 'dong_que'
