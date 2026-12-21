# ĐX13 – file tập GIẢ để kiểm thử: chỉ được ĐỌC dạng văn bản (kiem_duyet_tu_dong.kiem_tap), không chạy.
# Lỗi cố ý: đoạn 1,5–6,0 s không có nhịp mới; LẦN 1 ở 9,0 s (trễ hơn 8 s);
# vớ lấn cột nút YouTube ở cảnh gag; Hạt Gạo chỉ cao ~17% khung.
MOC = [(0, (330, 1400), (540, 1150), 2.0), (2.0, (330, 1420), (540, 1150), 1.95)]
MOC_A = [(0, (540, 1300), (540, 1150), 1.4)]


def scene_a(c, t, dur):
    cam = BC.may(t, MOC_A)
    pop_text(c, 'HẢ?!', 330, 640, t, 0.0, 0.45, 110)
    caption_pop(c, 'Hạt Gạo muốn\nhái xoài', t, 1.5, 4.0, size=52)
    if 6.0 < t < 7.5:
        bong_thoai(c, 'Cao quá!', 560, 790, 0, 0)


def scene_b(c, t, dur):
    cam = BC.may(t, MOC)
    pop_text(c, 'LẦN 1', 300, 690, t, 1.0, 0.7, 84)
    pop_text(c, 'BỊCH!', 790, 900, t, 1.6, 0.7, 92)


SCENES = [(scene_a, 8.0), (scene_b, 4.0)]
SU_KIEN = [(0.05, 'hoang@gao'), (9.6, 'go', 0.4), (10.5, 'pop', 0.8), (11.0, 'vut')]
HOP_VAT = [('scene_b', 0.0, 4.0, 'vớ', (505, 1265, 705, 1625)),
           ('scene_b', 0.0, 4.0, 'Hạt Gạo', (175, 1340, 325, 1500), True)]
