"""Mẫu 5 giây cho nang_cap.py + render_song_song.py + ĐX12 (Xưởng 21/12): cắt đoạn gag (khách đòi mua → hoảng → rơi tõm)
của tập mẫu ep_thu_chonoi2.py, nhạc chủ đề áo Noel với chữ ký hụt (chuông rơi) ở cú hoảng.
Chạy (từ thư mục engine):
  PYTHONPATH=../../../thu_nghiem/hoc python3 render_song_song.py mau_nang_cap_5s /tmp/mau_nc_hinh.mp4 4
  PYTHONPATH=../../../thu_nghiem/hoc python3 am_thanh_lop.py mau_nang_cap_5s /tmp/mau_nc_hinh.mp4 /tmp/mau_nc.mp4 5
  python3 kiem_duyet_tu_dong.py /tmp/mau_nc.mp4 --chu /tmp/mau_nc_hinh_chu.json"""
import ep_thu_chonoi2 as E

BD = 5.3      # giây bắt đầu trong tập mẫu (trước câu 'LẤY 1 KÝ!')


def scene1(c, t, dur=5.0):
    return E.scene1(c, BD + t, 12.8)


SCENES = [(scene1, 5.0)]
MOOD = 'vui'
# bỏ giọng 'hoang' ở cú hoảng: chữ ký hụt cần 0,95–1,8 s không giọng để tiếng chuông rơi không bị đè (SKILL.md 3f-2)
SU_KIEN = [(a - BD,) + tuple(b) for a, *b in E.SU_KIEN if 0 <= a - BD < 5.0 and b[0] != 'hoang']
LANG = []
AO_NHAC = 'noel'
_H = E._HOANG - BD
NHAC_CHU_DE = [(0.0, 'nen', _H - 0.95), (_H - 0.95, 'chu_ky_hut')]
NHAC, NEN, NEN_KIEU = 0.55, 0.7, 'cho_noi'
