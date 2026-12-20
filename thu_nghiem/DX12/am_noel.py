"""Mẫu ĐX12: áo nhạc Noel + chữ ký hụt (chuông rơi lạch cạch) trên cảnh màu nước ĐX10 (6 giây).
Chạy: cd skill/kenh-zza-shorts/engine && PYTHONPATH=../../../thu_nghiem/DX12:../../../thu_nghiem/DX10 \
      python3 make.py am_noel /tmp/am_noel_hinh.mp4 --seed 5 && \
      PYTHONPATH=../../../thu_nghiem/DX12:../../../thu_nghiem/DX10 python3 am_thanh_lop.py am_noel /tmp/am_noel_hinh.mp4 /tmp/am_noel.mp4 5
Đổi AO_NHAC = 'tet' hoặc 'mua' để nghe áo khác."""
from canh_mau_mau_nuoc import scene

SCENES = [(scene, 3.0), (scene, 3.0)]
AO_NHAC = 'noel'
NHAC_CHU_DE = [(0.0, 'nhan'), (0.4, 'chu_ky'), (2.3, 'chu_ky_hut'), (3.7, 'ket')]
LANG = []
SU_KIEN = [(2.0, 'hihi@nep'), (3.25, 'hoang@gao')]
NEN_KIEU = 'dong_que'
