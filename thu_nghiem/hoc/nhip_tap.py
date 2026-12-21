"""Kiểm duyệt – đọc file tập (dạng VĂN BẢN, không import) và vẽ dòng thời gian nhịp.
Dùng: python3 -I nhip_tap.py <file_tap.py> [nguong_giay=3.5]
In: mọi sự kiện (chữ bật, caption, bong bóng, tiếng động, đổi cảnh) theo giây tuyệt đối,
khoảng trống không có nhịp mới > ngưỡng, và các mốc khung Tập 8."""
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
NG = float(sys.argv[2]) if len(sys.argv) > 2 else 3.5
m = re.search(r"SCENES\s*=\s*\[(.*?)\]\n", src, re.S)
canh = re.findall(r"\((\w+),\s*([\d.]+)\)", m.group(1))
off, bd = {}, 0.0
for ten, d in canh:
    off[ten] = bd; bd += float(d)
tong = bd
ev = [(off[t], 'CẢNH ' + t) for t, _ in canh]
# chia mã nguồn theo hàm cảnh
vt = [(mm.start(), mm.group(1)) for mm in re.finditer(r"^def (\w+)\(", src, re.M)]
def canh_cua(pos):
    ten = None
    for p, n in vt:
        if p <= pos: ten = n
    return ten if ten in off else None
for mm in re.finditer(r"pop_text\(c, '([^']*)', \d+, \d+, t, ([\d.]+)", src):
    k = canh_cua(mm.start());  k and ev.append((off[k] + float(mm.group(2)), 'chữ ' + mm.group(1)))
for mm in re.finditer(r"caption_pop\(c, '([^']*)', t, ([\d.]+), ([\d.]+)", src):
    k = canh_cua(mm.start());  k and ev.append((off[k] + float(mm.group(2)), 'caption ' + mm.group(1).replace('\\n', ' ')))
for mm in re.finditer(r"if (?:\w+ and )?([\d.]+) < t < ([\d.]+):\s*\n[^\n]*\n\s*bong_thoai\(c, '([^']*)'", src):
    k = canh_cua(mm.start());  k and ev.append((off[k] + float(mm.group(1)), 'thoại ' + mm.group(3).replace('\\n', ' ')))
sk = re.search(r"SU_KIEN\s*=\s*\[(.*?)\]\n", src, re.S)
am = [(float(a), b) for a, b in re.findall(r"\(([\d.]+), '([^']+)'", sk.group(1))] if sk else []
to = [(a, b) for a, b in am if b.split('@')[0] in ('pop', 'bom', 'hoang', 'oa', 'ting', 'haha')]
ev += [(a, 'âm ' + b) for a, b in to]
ev.sort()
print(f'Tổng {tong:.1f} s, {len(ev)} nhịp (âm chỉ tính tiếng lớn/giọng phản ứng)')
for t, n in ev: print(f'{t:6.2f}  {n}')
mocs = sorted(set([0.0] + [t for t, _ in ev] + [tong]))
gap = [(b - a, a, b) for a, b in zip(mocs, mocs[1:]) if b - a > NG]
print(f'\nKhoảng KHÔNG có nhịp mới > {NG} s:', gap or 'không có')
# mốc khung Tập 8
def dau(p):
    for t, n in ev:
        if re.search(p, n, re.I): return t
print('\nMốc khung: móc câu xong', dau('TUA'), '| ai muốn gì', dau('caption .*(quyết|muốn)|caption'),
      '| LẦN 1', dau('LẦN 1'), '| gag', dau('chữ (KẸT|BÕM|ẦM)'), '| câu hỏi kết', dau('Theo dõi'))
