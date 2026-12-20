"""Cảnh rất ngắn (0,2 s, 6 khung) cho kiểm tra nhanh render_song_song.py: gao2 lấm bùn dạng chân cưỡi + nep2 + chữ bật có ghi hộp chữ."""
from fx import pop_text
from nang_cap import gao2, nep2


def scene1(c, t, dur=0.2):
    gao2(c, 380, 1000, 205, 'hoang', chan='cuoi', bun=1.0, t=t)
    nep2(c, 720, 1000, 205, 'cuoi', t=t)
    pop_text(c, 'BÕM!', 540, 600, t, -0.5, hold=1.5, size=80, bg='#8fd3ff', col='#ffffff', stroke='#6b3410')


SCENES = [(scene1, 0.2)]
