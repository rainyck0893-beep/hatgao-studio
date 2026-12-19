"""Mẫu ĐX05: âm thanh lớp + nhạc chủ đề Hạt Gạo trên cảnh màu nước ĐX10 (8 giây).
Chạy: cd skill/kenh-zza-shorts/engine && PYTHONPATH=../../../thu_nghiem/DX05:../../../thu_nghiem/DX10 \
      python3 make.py am_mau /tmp/am_mau_hinh.mp4 --seed 5 && \
      PYTHONPATH=../../../thu_nghiem/DX05:../../../thu_nghiem/DX10 python3 am_thanh_lop.py am_mau /tmp/am_mau_hinh.mp4 /tmp/am_mau.mp4 5"""
from canh_mau_mau_nuoc import scene

SCENES = [(scene, 4.0), (scene, 4.0)]
NHAC_CHU_DE = [(0.0, 'nhan'), (0.6, 'chu_ky'), (2.5, 'nen', 5.0), (5.05, 'chu_ky_cat'), (6.0, 'ket')]
LANG = [(5.75, 6.0)]
SU_KIEN = [(0.5, 'cheo'), (1.5, 'oa@gao'), (2.5, 'hihi@nep'), (3.25, 'go'), (4.0, 'hoang@giot'), (4.75, 'haha@caphe'),
           (5.75, 'bom'), (7.0, 'ting')]
NEN_KIEU = 'cho_noi'
