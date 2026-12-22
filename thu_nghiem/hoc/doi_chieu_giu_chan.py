"""Đối chiếu đường giữ chân YouTube với mốc sự kiện của tập (buổi học 22/12, Sổ tay bài 42).
  python3 -I doi_chieu_giu_chan.py giu_chan.json do_dai_giay moc.json
giu_chan.json: [[tỉ lệ 0..1, audienceWatchRatio], ...]; moc.json: [[giây, "tên"], ...]
In: 2 đoạn rơi dốc nhất (mỗi đoạn 0,1 độ dài) và các khoảng trống sự kiện > 1,5 s nằm trong đoạn rơi."""
import json, sys


def phan_tich(duong, L, moc, cua_so=0.10):
    duong = sorted(duong)
    roi = []
    for i, (r, w) in enumerate(duong):
        j = next((k for k in range(i, len(duong)) if duong[k][0] >= r + cua_so - 1e-9), None)
        if j is None:
            break
        roi.append((w - duong[j][1], r * L, duong[j][0] * L))
    roi.sort(reverse=True)
    top = []
    for d, a, b in roi:
        if all(b <= x or a >= y for _, x, y in top):
            top.append((d, a, b))
        if len(top) == 2:
            break
    moc = sorted(moc)
    kq = []
    for d, a, b in top:
        trong = [(m1[0], m2[0], m1[1], m2[1]) for m1, m2 in zip(moc, moc[1:])
                 if m2[0] - m1[0] > 1.5 and m2[0] > a and m1[0] < b]
        kq.append(dict(mat=round(d, 3), tu=round(a, 1), den=round(b, 1), khoang_trong=trong))
    return dict(cuoi=duong[-1][1], dau=duong[0][1], doc=kq)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    duong = json.load(open(sys.argv[1])); L = float(sys.argv[2]); moc = json.load(open(sys.argv[3]))
    print(json.dumps(phan_tich(duong, L, moc), ensure_ascii=False, indent=1))
