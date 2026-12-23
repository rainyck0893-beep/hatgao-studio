"""Mẫu tiếng cho đoạn mau_muoi_bien (5,3 giây): cùng nhạc trống thép Tập 11, tiếng động nhiều lớp và phối cuối cân theo loa điện thoại (SKILL.md 3k).
Chạy trong engine/ (PYTHONPATH như mau_muoi_bien.py): python3 ../../../thu_nghiem/xuong_24_12/mau_am_day.py /tmp/mau_day.wav
Ghép thẳng: ffmpeg -i ../out/mau_kt.mp4 -i /tmp/mau_day.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ra.mp4. Không có giọng thật."""
import sys
import nhac_nhay as NN, am_thanh2 as A2, nhac_tap11 as M
P = 16 / 30; DAI = 10 * P - 1 / 30


def lam():
    NN.lam_moi(24); goc, _ = M.bai3(('A',)); n = int(DAI * NN.SR); m = NN.Ban(DAI)
    for q in m.k:
        m.k[q][:] = goc.k[q][:, :m.k[q].shape[1]]
    m.gui[:] = goc.gui[:, :m.gui.shape[1]]
    for am, b, a, pan in ((A2.l_boing(), 1, .35, -.2), (A2.l_am(), 2, 1.0, 0), (A2.l_tom(), 4, .7, .1), (A2.l_vut(), 6, .35, .3), (A2.l_leng(), 8, .4, 0)):
        m.them('sfx', am, b * P, a, pan, .15)
    return m


if __name__ == '__main__':
    NN.ghi(NN.phoi_cuoi(lam(), phong='san', nin=(2 * P,), bao=True), sys.argv[1]); print('ok', sys.argv[1])
