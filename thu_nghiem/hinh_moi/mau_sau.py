import os, mau_xoai_rung as M, nang_cap as NC
NC.bat_hinh_moi(M.HN)
SCENES = [(lambda c, t, d: M.canh(t, True, 'SAU' * (os.environ.get('NHAN') != '0')), M.DAI)]; MOOD = 'vui'; BPM = 120
