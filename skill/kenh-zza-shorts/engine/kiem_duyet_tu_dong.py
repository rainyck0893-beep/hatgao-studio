#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ĐX04 – Công cụ kiểm duyệt tự động cho video Shorts (Hạt Gạo Studio).

Đo khách quan một video MP4 và xuất báo cáo điểm:
  1. Âm thanh: độ to tích hợp (LUFS), đỉnh thật (dBTP)    – ffmpeg ebur128
  2. Khoảng lặng ngoài ý muốn                              – ffmpeg silencedetect
  3. Đoạn hình đứng yên > 1,5 giây                         – sai khác khung (opencv)
  4. Chuyển động trong giây đầu (móc câu)                  – sai khác khung (numpy)
  5. Chữ bật: độ tương phản chữ trắng / viền tối (WCAG)    – opencv
  6. Vùng an toàn Shorts: chữ không nằm dưới nút/giao diện – opencv
  7. Bảng khung mỗi 0,5 giây (ảnh PNG) để Kiểm duyệt xem   – opencv
  8. (ĐX13, --tap) Nhịp truyện và Vật trong khung đọc từ FILE TẬP, chạy được TRƯỚC render (Cổng 2)
  9. (23/12) Vệt lạ sát mép khung, chỗ cắt cảnh, đoạn kết đứng yên: chỉ cảnh báo, không tính điểm

Cách dùng:
  python3 kiem_duyet_tu_dong.py video.mp4 [--ra thu_muc_bao_cao] [--buoc 0.5] [--tap epNN_ten.py]
  python3 kiem_duyet_tu_dong.py --tap epNN_ten.py        (Cổng 2: chỉ kiểm file tập, không cần video)
Kết quả: <ra>/bao_cao.md, <ra>/bao_cao.json, <ra>/bang_khung.png
Mã thoát: 0 nếu ĐẠT (điểm TB ≥ 4 và không mục nào < 3), 1 nếu CHƯA ĐẠT.
Chỉ dùng ffmpeg, numpy, opencv. Không cần mạng.
"""
import argparse
import ast
import json
import os
import re
import subprocess
import sys
import time

import cv2
import numpy as np

# ---------------- Ngưỡng chuẩn của kênh (Quy trình đội, mục kiểm duyệt 9–10) ----
LUFS_MUC_TIEU = -14.0
LUFS_SAI_LECH = 2.0
DINH_TOI_DA = -1.0          # dBTP
LANG_NGUONG_DB = -45.0      # dưới mức này coi là lặng
LANG_TOI_THIEU = 0.5        # giây; khoảng lặng ngắn hơn bỏ qua
DUNG_HINH_TOI_DA = 1.5      # giây
DUNG_HINH_NGUONG = 0.02     # % điểm ảnh đổi; dưới mức này coi khung là đứng yên
CHUYEN_DONG_GIAY_DAU = 0.15 # % điểm ảnh đổi trung bình tối thiểu trong giây đầu
TUONG_PHAN_TOI_THIEU = 4.5  # WCAG AA cho chữ
TI_LE_NGANG_CHU = 2.0       # rộng/cao tối thiểu của một cụm chữ (sửa 17/12: 1,2 nhận nhầm mặt nhân vật)
# Vùng an toàn Shorts (tỉ lệ khung dọc 9:16): giao diện YouTube che
VUNG_AN_TOAN = dict(tren=0.08, duoi=0.20, trai=0.04, phai=0.14)


def chay(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return r.stdout + r.stderr


def thong_tin(video):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,width,height,r_frame_rate:format=duration",
         "-of", "json", video], stdout=subprocess.PIPE, text=True).stdout
    j = json.loads(out)
    tt = {"thoi_luong": float(j["format"]["duration"]), "co_am_thanh": False}
    for s in j["streams"]:
        if s["codec_type"] == "video":
            tt["rong"], tt["cao"] = s["width"], s["height"]
            a, b = s["r_frame_rate"].split("/")
            tt["fps"] = float(a) / float(b)
        elif s["codec_type"] == "audio":
            tt["co_am_thanh"] = True
    return tt


# ---------------- 1–2. Âm thanh ----------------------------------------------
def do_am_thanh(video, thoi_luong):
    kq = {"lufs": None, "dinh_dbtp": None, "lra": None, "khoang_lang": []}
    log = chay(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn",
                "-af", "ebur128=peak=true", "-f", "null", "-"])
    tom = log[log.rfind("Summary:"):] if "Summary:" in log else ""
    m = re.search(r"I:\s+(-?[\d.]+|-inf)\s+LUFS", tom)
    if m and m.group(1) != "-inf":
        kq["lufs"] = float(m.group(1))
    m = re.search(r"LRA:\s+(-?[\d.]+)\s+LU", tom)
    if m:
        kq["lra"] = float(m.group(1))
    m = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf)\s+dBFS", tom)
    if m and m.group(1) != "-inf":
        kq["dinh_dbtp"] = float(m.group(1))

    log = chay(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af",
                f"silencedetect=noise={LANG_NGUONG_DB}dB:d={LANG_TOI_THIEU}",
                "-f", "null", "-"])
    bd = None
    for line in log.splitlines():
        m = re.search(r"silence_start:\s*(-?[\d.]+)", line)
        if m:
            bd = max(0.0, float(m.group(1)))
        m = re.search(r"silence_end:\s*([\d.]+)", line)
        if m and bd is not None:
            kq["khoang_lang"].append([round(bd, 2), round(float(m.group(1)), 2)])
            bd = None
    if bd is not None:
        kq["khoang_lang"].append([round(bd, 2), round(thoi_luong, 2)])
    return kq


# ---------------- Đọc khung -------------------------------------------------------
def doc_khung(video, buoc):
    """Trả về: danh sách (thời điểm, khung BGR) mỗi `buoc` giây và
    danh sách (thời điểm, % điểm ảnh đổi so với khung trước) cho mọi khung."""
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    khung_mau, chuyen_dong = [], []
    truoc, i, moc = None, 0, 0.0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        t = i / fps
        nho = cv2.cvtColor(cv2.resize(f, (180, 320), interpolation=cv2.INTER_AREA),
                           cv2.COLOR_BGR2GRAY)
        if truoc is not None:
            chuyen_dong.append((t, float((cv2.absdiff(nho, truoc) > 10).mean() * 100)))
        truoc = nho
        if t + 1e-6 >= moc:
            khung_mau.append((round(t, 2), f.copy()))
            moc += buoc
        i += 1
    cap.release()
    return khung_mau, chuyen_dong


def tim_dung_hinh(chuyen_dong, thoi_luong):
    """Đoạn liên tục mà mỗi khung đổi dưới DUNG_HINH_NGUONG % điểm ảnh, dài > 1,5 s.
    Tự đo thay cho ffmpeg freezedetect, vì freezedetect lấy trung bình cả khung
    nên bỏ sót nhân vật nhỏ đang chuyển động (báo nhầm đứng hình)."""
    doan, bd = [], None
    for t, cd in chuyen_dong:
        if cd < DUNG_HINH_NGUONG:
            if bd is None:
                bd = t
        else:
            if bd is not None and t - bd > DUNG_HINH_TOI_DA:
                doan.append([round(bd, 2), round(t, 2)])
            bd = None
    if bd is not None and thoi_luong - bd > DUNG_HINH_TOI_DA:
        doan.append([round(bd, 2), round(thoi_luong, 2)])
    return doan


# ---------------- 5–6. Chữ bật: tương phản và vùng an toàn ------------------------
def do_hinh_anh(khung_mau, chuyen_dong, thoi_luong):
    """(Lớp hình ảnh 23/12, chỉ cảnh báo) vệt màu lạ sát mép khung; chỗ cắt cảnh và đoạn máy dài nhất; đoạn kết có chuyển động so với cả clip."""
    vet = {}
    for t, f in khung_mau:
        g = f.astype(np.int16); h, w = g.shape[:2]; n = 5 * h // 1920 or 1; q = 16 * h // 1920
        for ten, a, b in (("trên", g[:n], g[q:q + n]), ("dưới", g[-n:], g[-q - n:-q]), ("trái", g[:, :n].swapaxes(0, 1), g[:, q:q + n].swapaxes(0, 1)), ("phải", g[:, -n:].swapaxes(0, 1), g[:, -q - n:-q].swapaxes(0, 1))):
            if float((np.abs(a.mean(0) - b.mean(0)).max(1) > 60).mean()) > .30:      # hơn 30% chiều dài mép khác hẳn màu ngay phía trong
                vet.setdefault(ten, []).append(t)
    vet = {k: v for k, v in vet.items() if len(v) >= max(3, .15 * len(khung_mau))}
    cd = np.array([v for _, v in chuyen_dong] or [0.0]); tg = [t for t, _ in chuyen_dong] or [0.0]
    cat = [0.0]
    for i in range(1, len(cd) - 1):                    # cắt cảnh: một khung đổi vọt, hai khung kề bên thì không
        if cd[i] > 22 and cd[i] > 2.6 * max(cd[i - 1], cd[i + 1]) and tg[i] - cat[-1] > .2:
            cat.append(tg[i])
    dai = max(((b - a, a, b) for a, b in zip(cat, cat[1:] + [thoi_luong])), default=(0, 0, 0))
    kc = [v for t, v in chuyen_dong if t > thoi_luong - 3]
    return {"vet_mep": vet, "cat_canh": [round(t, 2) for t in cat[1:]], "doan_may_dai_nhat": [round(x, 2) for x in dai],
            "chuyen_dong_3s_cuoi": round(float(np.median(kc)) if kc else 0.0, 2), "chuyen_dong_ca_clip": round(float(np.median(cd)), 2)}


def cham_hinh_anh(ha):
    v, (d, a, b) = ha["vet_mep"], ha["doan_may_dai_nhat"]; c3, cc = ha["chuyen_dong_3s_cuoi"], ha["chuyen_dong_ca_clip"]
    return {"Vệt lạ sát mép khung": (None, "Không thấy" if not v else "CẢNH BÁO: mép " + "; mép ".join(f"{k} ({len(t)} khung mẫu, từ {t[0]}s)" for k, t in v.items()) + " – xem khung nguyên cỡ: viền sáng của vật chạm mép hay lỗi dựng"),
            "Đổi cỡ cảnh": (None, ("CẢNH BÁO: " if d > 9 else "") + f"{len(ha['cat_canh'])} chỗ cắt; đoạn không cắt dài nhất {d:.1f}s ({a:.1f}–{b:.1f}s)" + (" – thêm cận mặt bằng boi_canh.co_canh / cat" if d > 9 else "")),
            "Đoạn kết": (None, ("CẢNH BÁO: kết gần đứng yên, " if c3 < .45 * cc else "") + f"3 giây cuối đổi {c3:.1f}% điểm ảnh mỗi khung, cả clip {cc:.1f}%")}


def do_sang_tuong_doi(bgr):
    c = np.asarray(bgr, dtype=np.float64)[..., ::-1] / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def ti_le_tuong_phan(mau1_bgr, mau2_bgr):
    l1, l2 = do_sang_tuong_doi(mau1_bgr), do_sang_tuong_doi(mau2_bgr)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def tim_chu(f):
    """Tìm vùng giống chữ bật của kênh: nét sáng gần trắng có viền tối bao quanh.
    Trả về danh sách hộp (x, y, w, h, tương phản)."""
    h, w = f.shape[:2]
    xam = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    sang = ((xam > 225) & (hsv[..., 1] < 40)).astype(np.uint8)
    toi = (xam < 90).astype(np.uint8)
    k = max(3, w // 180) | 1
    gan_toi = cv2.dilate(toi, np.ones((k, k), np.uint8))
    net = sang & gan_toi                      # điểm sáng nằm sát viền tối
    # nối các nét thành cụm chữ
    kx, ky = max(9, w // 40), max(5, h // 160)
    cum = cv2.morphologyEx(net * 255, cv2.MORPH_CLOSE,
                           cv2.getStructuringElement(cv2.MORPH_RECT, (kx, ky)))
    n, nhan, tk, _ = cv2.connectedComponentsWithStats(cum, 8)
    hop = []
    for j in range(1, n):
        x, y, ww, hh, dt = tk[j]
        mat_do = net[y:y + hh, x:x + ww].mean()
        # chữ: đủ lớn, dạng ngang, mật độ nét vừa phải
        if ww < w * 0.05 or hh < h * 0.012 or hh > h * 0.25:
            continue
        # dòng chữ luôn dẹt ngang (≥ 2:1); mặt nhân vật, khăn ca rô gần vuông nên bị loại
        if ww / max(hh, 1) < TI_LE_NGANG_CHU or not (0.03 < mat_do < 0.6):
            continue
        vung = f[y:y + hh, x:x + ww]
        ms = sang[y:y + hh, x:x + ww].astype(bool)
        mt = toi[y:y + hh, x:x + ww].astype(bool)
        if ms.sum() < 20 or mt.sum() < 20:
            continue
        mau_sang = np.median(vung[ms], axis=0)
        mau_toi = np.median(vung[mt], axis=0)
        hop.append((int(x), int(y), int(ww), int(hh),
                    round(float(ti_le_tuong_phan(mau_sang, mau_toi)), 2)))
    return hop


def ngoai_vung_an_toan(hop, w, h):
    x, y, ww, hh = hop[:4]
    va = VUNG_AN_TOAN
    x0, x1 = w * va["trai"], w * (1 - va["phai"])
    y0, y1 = h * va["tren"], h * (1 - va["duoi"])
    # phần diện tích hộp nằm ngoài vùng an toàn
    ix = max(0, min(x + ww, x1) - max(x, x0))
    iy = max(0, min(y + hh, y1) - max(y, y0))
    return 1 - (ix * iy) / float(ww * hh)


# ---------------- 7. Bảng khung -------------------------------------------------------
def ve_bang_khung(khung_mau, duong_dan, cot=6, rong_o=180, hop_theo_t=None):
    if not khung_mau:
        return
    h0, w0 = khung_mau[0][1].shape[:2]
    cao_o = int(rong_o * h0 / w0)
    hang = (len(khung_mau) + cot - 1) // cot
    bang = np.full((hang * (cao_o + 22), cot * rong_o, 3), 30, np.uint8)
    va = VUNG_AN_TOAN
    for k, (t, f) in enumerate(khung_mau):
        r, c = divmod(k, cot)
        o = cv2.resize(f, (rong_o, cao_o), interpolation=cv2.INTER_AREA)
        # hộp chữ công cụ nhận ra: xanh = trong vùng an toàn, đỏ = lấn vùng giao diện
        tl = rong_o / float(w0)
        for b in (hop_theo_t or {}).get(t, []):
            x, y, ww, hh = [int(v * tl) for v in b[:4]]
            mau = (0, 0, 255) if ngoai_vung_an_toan(b, w0, h0) > 0.25 else (0, 200, 0)
            cv2.rectangle(o, (x, y), (x + ww, y + hh), mau, 1)
        # khung vùng an toàn (vàng mảnh)
        cv2.rectangle(o, (int(rong_o * va["trai"]), int(cao_o * va["tren"])),
                      (int(rong_o * (1 - va["phai"])), int(cao_o * (1 - va["duoi"]))),
                      (0, 220, 255), 1)
        y = r * (cao_o + 22)
        bang[y + 22:y + 22 + cao_o, c * rong_o:(c + 1) * rong_o] = o
        cv2.putText(bang, f"{t:.1f}s", (c * rong_o + 6, y + 16),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(duong_dan, bang)


# ---------------- Chấm điểm ------------------------------------------------------------
def cham(kq):
    d = {}
    am = kq["am_thanh"]
    if not kq["thong_tin"]["co_am_thanh"] or am["lufs"] is None:
        d["Độ to âm thanh"] = (1, "Không có âm thanh hoặc không đo được")
    else:
        lech = abs(am["lufs"] - LUFS_MUC_TIEU)
        diem = 5 if lech <= 1 else 4 if lech <= LUFS_SAI_LECH else 3 if lech <= 4 else 2 if lech <= 6 else 1
        dinh = am["dinh_dbtp"]
        ghi = f"{am['lufs']:.1f} LUFS (mục tiêu {LUFS_MUC_TIEU:.0f} ±{LUFS_SAI_LECH:.0f})"
        if dinh is not None:
            ghi += f", đỉnh {dinh:.1f} dBTP"
            if dinh > DINH_TOI_DA:
                diem = min(diem, 3)
                ghi += f" – vượt {DINH_TOI_DA:.0f} dBTP"
        d["Độ to âm thanh"] = (diem, ghi)

    lang = kq["am_thanh"]["khoang_lang"]
    tong = sum(b - a for a, b in lang)
    dai = max([b - a for a, b in lang], default=0)
    diem = 5 if not lang else 4 if dai < 1.0 else 3 if dai < 2.0 else 2 if dai < 3.0 else 1
    d["Khoảng lặng"] = (diem, "Không có" if not lang else
                        f"{len(lang)} đoạn, dài nhất {dai:.1f} s, tổng {tong:.1f} s: " +
                        ", ".join(f"{a:.1f}–{b:.1f}s" for a, b in lang))

    dh = kq["dung_hinh"]
    dai = max([b - a for a, b in dh], default=0)
    diem = 5 if not dh else 3 if dai < 2.5 else 2 if dai < 4 else 1
    d["Đứng hình > 1,5 s"] = (diem, "Không có" if not dh else
                             ", ".join(f"{a:.1f}–{b:.1f}s" for a, b in dh))

    cd = kq["chuyen_dong_giay_dau"]
    diem = 5 if cd >= 1.0 else 4 if cd >= 0.5 else 3 if cd >= CHUYEN_DONG_GIAY_DAU else 2 if cd >= 0.03 else 1
    d["Chuyển động giây đầu"] = (diem, f"{cd:.2f}% điểm ảnh đổi mỗi khung (tối thiểu {CHUYEN_DONG_GIAY_DAU})")

    # Hai mục chữ CHỈ CẢNH BÁO (điểm None, không tính vào kết luận): bộ nhận chữ còn có thể
    # nhận nhầm mặt nhân vật, khăn ca rô, bánh tét là chữ (Kiểm duyệt phát hiện 17/12).
    # Kiểm duyệt xem bang_khung.png: hộp xanh = trong vùng an toàn, hộp đỏ = lấn giao diện.
    chu = kq["chu"]
    if "giay_vi_pham" in chu:    # ĐX11: có nhật ký hộp chữ → 2 mục chữ được tính điểm
        d.update(cham_chu_khai_bao(chu))
    elif not chu["so_hop"]:
        d["Tương phản chữ bật"] = (None, "Không phát hiện chữ bật – Kiểm duyệt tự xem bảng khung")
        d["Vùng an toàn"] = (None, "Không phát hiện chữ – Kiểm duyệt tự xem bảng khung")
    else:
        tp = chu["tuong_phan_thap_nhat"]
        canh = "CẢNH BÁO: " if tp < TUONG_PHAN_TOI_THIEU else ""
        d["Tương phản chữ bật"] = (None, f"{canh}thấp nhất {tp:.1f}:1 tại {chu['thoi_diem_tp_thap']}s "
                                         f"(chuẩn ≥ {TUONG_PHAN_TOI_THIEU}:1) – xác nhận hộp đó là chữ trên bảng khung")
        vp = chu["vi_pham_vung_an_toan"]
        d["Vùng an toàn"] = (None, "Không thấy hộp chữ lấn giao diện" if not vp else
                             "CẢNH BÁO: hộp đỏ lấn giao diện tại " + ", ".join(f"{t}s" for t in vp[:8]) +
                             " – Kiểm duyệt xem bảng khung: là chữ thật thì sửa, là nhân vật/đạo cụ thì bỏ qua")
    db = kq.get("dong_bo")      # ĐX09: chỉ cảnh báo
    if db is None:
        d["Đồng bộ âm – hình"] = (None, "Không có file _nhip.json (render bằng make.py mới để có)")
    else:
        ghi = f"{db['so_sfx']} tiếng va chạm; lệch ngoài ngưỡng (-45…+125 ms): " + (
            ", ".join(f"{n} {t:.2f}s ({o:+d} ms)" for t, n, o in db["lech"][:6]) if db["lech"] else "không")
        if db["khong_thay_hinh"]:
            ghi += "; không thấy chuyển động mạnh quanh: " + ", ".join(f"{n} {t:.2f}s" for t, n in db["khong_thay_hinh"][:6])
        d["Đồng bộ âm – hình"] = (None, ("CẢNH BÁO: " if db["lech"] else "") + ghi)
    if kq.get("hinh_anh"):      # Lớp hình ảnh 23/12: chỉ cảnh báo
        d.update(cham_hinh_anh(kq["hinh_anh"]))
    if kq.get("tap"):           # ĐX13: chỉ cảnh báo
        d.update(cham_tap(kq["tap"]))
    co_diem = [v[0] for v in d.values() if v[0] is not None]
    tb = sum(co_diem) / len(co_diem)
    dat = tb >= 4 and min(co_diem) >= 3
    return d, round(tb, 2), dat


def do_chu(khung_mau):
    """Đo chữ bật trên các khung mẫu. Trả về (tóm tắt, {thời điểm: [hộp]})."""
    tp_min, t_min, vp, so_hop, hop_theo_t = None, None, [], 0, {}
    for t, f in khung_mau:
        h, w = f.shape[:2]
        hop = tim_chu(f)
        hop_theo_t[t] = hop
        so_hop += len(hop)
        for b in hop:
            if tp_min is None or b[4] < tp_min:
                tp_min, t_min = b[4], t
        if any(ngoai_vung_an_toan(b, w, h) > 0.25 for b in hop):
            vp.append(t)
    return ({"so_hop": so_hop, "tuong_phan_thap_nhat": tp_min,
             "thoi_diem_tp_thap": t_min, "vi_pham_vung_an_toan": vp}, hop_theo_t)


def _hex_bgr(h):
    h = h.lstrip('#'); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def do_chu_khai_bao(nhat_ky, w=1080, h=1920):
    """ĐX11: chấm chữ theo hộp chữ do make.py ghi (<video>_chu.json) – không nhận nhầm mặt/khăn/bánh là chữ.
    Tương phản = màu chữ so với màu nền/viền khai báo; Vùng an toàn = hộp chữ lấn vùng giao diện Shorts > 2%."""
    tp_min, t_tp, chu_tp, vp, hop_theo_t = None, None, None, [], {}
    for e in nhat_ky:
        x0, y0, x1, y1 = e["hop"]
        b = (x0, y0, max(1, x1 - x0), max(1, y1 - y0))
        hop_theo_t.setdefault(round(e["t"] * 2) / 2, []).append(b)
        if e.get("mau_nen"):
            tp = ti_le_tuong_phan(_hex_bgr(e["mau_chu"]), _hex_bgr(e["mau_nen"]))
            if tp_min is None or tp < tp_min:
                tp_min, t_tp, chu_tp = tp, e["t"], e["chu"]
        if ngoai_vung_an_toan(b, w, h) > 0.02:
            vp.append((e["t"], e["chu"], e["loai"]))
    # gộp vi phạm theo từng chữ: (chữ, từ giây, đến giây)
    gop = {}
    for t, chu, loai in vp:
        a = gop.setdefault((chu, loai), [t, t]); a[0] = min(a[0], t); a[1] = max(a[1], t)
    return ({"so_hop": len(nhat_ky), "tuong_phan_thap_nhat": tp_min, "thoi_diem_tp_thap": t_tp, "chu_tp_thap": chu_tp,
             "vi_pham": [(k[0], k[1], v[0], v[1]) for k, v in gop.items()],
             "giay_vi_pham": round(len({round(t * 30) for t, _, _ in vp}) / 30.0, 2)}, hop_theo_t)


def cham_chu_khai_bao(chu):
    d = {}
    tp = chu["tuong_phan_thap_nhat"]
    if tp is None:
        d["Tương phản chữ bật"] = (5, "Không có chữ có nền/viền khai báo")
    else:
        diem = 5 if tp >= TUONG_PHAN_TOI_THIEU else 4 if tp >= 3.0 else 3 if tp >= 2.2 else 2
        d["Tương phản chữ bật"] = (diem, f"thấp nhất {tp:.1f}:1 – \"{chu['chu_tp_thap']}\" tại {chu['thoi_diem_tp_thap']:.1f}s "
                                         f"(chuẩn ≥ {TUONG_PHAN_TOI_THIEU}:1; theo hộp chữ khai báo)")
    g = chu["giay_vi_pham"]
    diem = 5 if g == 0 else 3 if g <= 0.2 else 2 if g <= 1.5 else 1      # lấn lề > 0,2 s là lỗi phải sửa
    d["Vùng an toàn"] = (diem, "Không hộp chữ nào lấn giao diện (theo hộp chữ khai báo)" if not g else
                         f"Lấn giao diện tổng {g:.1f} s: " + "; ".join(f"\"{c}\" ({l}) {a:.1f}–{b:.1f}s"
                                                                     for c, l, a, b in chu["vi_pham"][:6]))
    return d


SFX_VA_CHAM = {'thud', 'pop', 'boing', 'crack', 'clink', 'click', 'plink', 'ding', 'bom', 'go'}   # tiếng va chạm phải trùng hình


def do_dong_bo(nhip, chuyen_dong):
    """ĐX09: mỗi tiếng động (SFX khai báo) so với sự kiện hình gần nhất (±0,35 s).
    Lệch = tiếng sớm hơn hình > 45 ms hoặc trễ hơn > 125 ms (ngưỡng phát hiện ITU-R BT.1359)."""
    if not chuyen_dong:
        return {"so_sfx": 0, "lech": [], "khong_thay_hinh": []}
    ts = np.array([t for t, _ in chuyen_dong]); ms = np.array([m for _, m in chuyen_dong])
    # sự kiện hình = chuyển động đổi đột ngột (va chạm dừng lại, bật lên, cắt cảnh): đỉnh của |Δ chuyển động|
    e = np.abs(np.diff(ms, prepend=ms[0]))
    dinh = []
    for i in range(len(e)):
        nen = np.median(np.r_[e[max(0, i - 7):i], e[i + 1:i + 8]]) if len(e) > 1 else 0
        if e[i] >= 0.8 and e[i] >= 2.5 * nen and e[i] == e[max(0, i - 2):i + 3].max():
            # chuyển động tắt đột ngột (va chạm dừng) → sự kiện ở khung trước đó; bùng lên (cắt cảnh, bật) → khung này
            t_ev = ts[i - 1] if i > 0 and ms[i] < ms[i - 1] else ts[i]
            dinh.append((t_ev, e[i]))
    lech, khong, bo_qua = [], [], 0
    for t_s, ten in nhip.get("sfx", []):
        if ten not in SFX_VA_CHAM:          # whoosh, slide… thường đi trước chuyển động: không đo
            bo_qua += 1; continue
        gan = [(t, m) for t, m in dinh if abs(t - t_s) <= 0.35]
        if not gan:
            khong.append((t_s, ten)); continue
        t_v = min(gan, key=lambda x: abs(x[0] - t_s))[0]
        o = t_s - t_v
        if o < -0.045 or o > 0.125:
            lech.append((t_s, ten, round(o * 1000)))
    return {"so_sfx": len(nhip.get("sfx", [])) - bo_qua, "lech": lech, "khong_thay_hinh": khong}


# ---------------- ĐX13: kiểm file tập TRƯỚC render (Cổng 2) – đọc dạng văn bản, không import ----
NHIP_NGUONG = 3.0           # giây; đoạn dài hơn mà không có nhịp mới (chữ bật, caption, thoại, tiếng lớn, đổi cảnh) → cảnh báo
LAN1_TRE_NHAT = 8.0         # giây tuyệt đối; LẦN 1 phải trước mốc này (khung Tập 8)
AM_LON = ('pop', 'bom', 'hoang', 'oa', 'ting', 'haha', 'go', 'rung_cay')   # tên am_thanh2 tính là nhịp, cùng mọi câu cửa miệng 'cm_…'
AM_VA_CHAM = {'pop', 'bom', 'go'}           # tiếng va chạm trong SU_KIEN → đưa vào mục Đồng bộ âm – hình
# vùng an toàn theo pixel 1080×1920 (thu_nghiem/hoc/khung_an_toan.py, Sổ tay bài 35)
KH_TRAI, KH_PHAI, KH_TREN, KH_DAY = 40, 1040, 160, 1920 - 330
KH_NUT_X, KH_NUT_Y = 930, (1000, 1700)      # cột nút YouTube bên phải
CAO_CHINH_TOI_THIEU = 0.25                  # nhân vật chính ≥ 25% chiều cao khung


def _gia_tri(n, hang=None):
    """Tính biểu thức literal, có thể kèm tên hằng cấp mô-đun và + - * / (vd T_SAP + 0.02). Không chạy mã tập; không tính được → ValueError."""
    if isinstance(n, ast.Name) and hang and n.id in hang:
        return hang[n.id]
    if isinstance(n, (ast.Tuple, ast.List)):
        v = [_gia_tri(e, hang) for e in n.elts]
        return tuple(v) if isinstance(n, ast.Tuple) else v
    if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
        a, b = _gia_tri(n.left, hang), _gia_tri(n.right, hang)
        if not all(isinstance(v, (int, float)) for v in (a, b)) or (isinstance(n.op, ast.Div) and b == 0):
            raise ValueError
        return a + b if isinstance(n.op, ast.Add) else a - b if isinstance(n.op, ast.Sub) else a * b if isinstance(n.op, ast.Mult) else a / b
    return ast.literal_eval(n)


def _so(n, hang=None):
    try:
        v = _gia_tri(n, hang)
        return float(v) if isinstance(v, (int, float)) else None
    except Exception:
        return None


def _hang(tree):
    """Các hằng số cấp mô-đun gán bằng biểu thức literal (MOC…, HOP_VAT, SU_KIEN), kể cả gán nhiều tên 'A, B = 1.0, 2.0'
    và biểu thức dùng hằng đã khai báo phía trên."""
    out = {}
    for n in tree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            try:
                v = _gia_tri(n.value, out)
            except Exception:
                continue
            d = n.targets[0]
            if isinstance(d, ast.Name):
                out[d.id] = v
            elif isinstance(d, ast.Tuple) and isinstance(v, (tuple, list)) and len(v) == len(d.elts):
                out.update({e.id: x for e, x in zip(d.elts, v) if isinstance(e, ast.Name)})
    return out


def _ten_ham(call):
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None


def _khoang_if(node, cha, lech=None, hang=None):
    """Tìm 'if a < t < b' bao quanh node → a (giây trong cảnh). lech: {biến: hằng} của 'T = hằng + t' (xem _bien_lech)."""
    while node in cha:
        node = cha[node]
        if isinstance(node, ast.If):
            for c in ast.walk(node.test):
                if isinstance(c, ast.Compare) and len(c.ops) == 2 and all(isinstance(o, (ast.Lt, ast.LtE)) for o in c.ops):
                    a = _so(c.left, hang)
                    if a is not None:
                        return a - _lech_cua(c.comparators[0], lech)
    return None


def _bien_lech(fn):
    """Biến thời gian dời gốc trong hàm cảnh: 'T = 10.0 + t' (hoặc 't + 10.0') → {'T': 10.0}.
    Tập viết theo kiểu này (vd ep_hai_xoai.py) ghi mốc chữ/máy theo T chứ không theo t của cảnh."""
    out = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) \
                and isinstance(n.value, ast.BinOp) and isinstance(n.value.op, ast.Add):
            l, r = n.value.left, n.value.right
            for k, bien in ((l, r), (r, l)):
                v = _so(k)
                if v is not None and isinstance(bien, ast.Name) and bien.id == 't':
                    out[n.targets[0].id] = v
    return out


def _lech_cua(bieu_thuc, lech):
    """Hằng dời gốc nếu đối số thời gian là biến trong lech, không thì 0."""
    return (lech or {}).get(bieu_thuc.id, 0.0) if isinstance(bieu_thuc, ast.Name) else 0.0


def _ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def _may(t, moc):
    """Như boi_canh.may (không rung): trả (F, S, Z)."""
    if t <= moc[0][0]:
        return moc[0][1:]
    if t >= moc[-1][0]:
        return moc[-1][1:]
    for (t0, F0, S0, Z0), (t1, F1, S1, Z1) in zip(moc, moc[1:]):
        if t0 <= t <= t1:
            k = _ease((t - t0) / max(1e-6, t1 - t0)); L = lambda a, b: a + (b - a) * k
            return (L(F0[0], F1[0]), L(F0[1], F1[1])), (L(S0[0], S1[0]), L(S0[1], S1[1])), max(1.0, L(Z0, Z1))
    return moc[-1][1:]


def _hop_man(F, S, Z, h):
    return ((h[0] - F[0]) * Z + S[0], (h[1] - F[1]) * Z + S[1], (h[2] - F[0]) * Z + S[0], (h[3] - F[1]) * Z + S[1])


def _loi_khung(h):
    x0, y0, x1, y1 = h; ra = {}
    phai = KH_NUT_X if (y1 > KH_NUT_Y[0] and y0 < KH_NUT_Y[1]) else KH_PHAI
    if x1 > phai: ra['phải' + (' (cột nút)' if phai == KH_NUT_X else '')] = x1 - phai
    if x0 < KH_TRAI: ra['trái'] = KH_TRAI - x0
    if y0 < KH_TREN: ra['trên'] = KH_TREN - y0
    if y1 > KH_DAY: ra['đáy'] = y1 - KH_DAY
    return ra


def _goi_y_F(F, S, Z, h):
    """Dời F theo x để hộp vào vùng an toàn (giữ S, Z); None nếu hộp rộng hơn vùng."""
    x0, y0, x1, y1 = _hop_man(F, S, Z, h)
    phai = KH_NUT_X if (y1 > KH_NUT_Y[0] and y0 < KH_NUT_Y[1]) else KH_PHAI
    if x1 - x0 > phai - KH_TRAI:
        return None
    d = (x1 - phai) if x1 > phai else (x0 - KH_TRAI) if x0 < KH_TRAI else 0.0
    return round(F[0] + d / Z), round(F[1])


def kiem_tap(file_tap, nguong=NHIP_NGUONG, buoc=0.1):
    """Đọc file tập (văn bản) → nhịp truyện + vật trong khung + tiếng va chạm SU_KIEN. Không cần render."""
    src = open(file_tap, encoding="utf-8").read()
    tree = ast.parse(src)
    hang = _hang(tree)
    cha = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    canh, off, bd = [], {}, 0.0
    for n in tree.body:            # SCENES = [(scene_x, 8.0), ...]
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SCENES':
            for e in n.value.elts:
                ten, d = e.elts[0].id, _so(e.elts[1], hang) or 0.0
                canh.append((ten, d)); off[ten] = bd; bd += d
    tong = bd
    ev = [(off[t], 'cảnh ' + t) for t, _ in canh]
    moc_canh, moc_lech, lech_canh = {}, {}, {}
    for fn in tree.body:
        if not (isinstance(fn, ast.FunctionDef) and fn.name in off):
            continue
        o = off[fn.name]
        lech = _bien_lech(fn)
        lech_canh[fn.name] = lech
        for c in ast.walk(fn):
            if not isinstance(c, ast.Call):
                continue
            ten = _ten_ham(c)
            chu = c.args[1].value if len(c.args) > 1 and isinstance(c.args[1], ast.Constant) and isinstance(c.args[1].value, str) else None
            t = None
            if ten == 'pop_text' and len(c.args) > 5:
                t = _so(c.args[5], hang); loai = 'chữ'
                t = None if t is None else t - _lech_cua(c.args[4], lech)
            elif ten == 'caption_pop' and len(c.args) > 3:
                t = _so(c.args[3], hang); loai = 'caption'
                t = None if t is None else t - _lech_cua(c.args[2], lech)
            elif ten in ('bong_thoai', 'thoai'):      # thoai: nang_cap.thoai (từ Tập 9)
                t = _khoang_if(c, cha, lech, hang); loai = 'thoại'
            elif ten == 'may' and len(c.args) > 1 and isinstance(c.args[1], ast.Name):
                moc_canh[fn.name] = c.args[1].id
                moc_lech[fn.name] = _lech_cua(c.args[0], lech)
            if t is not None and chu is not None:
                ev.append((o + t, f"{loai} {chu.replace(chr(10), ' ')}"))
    su_kien = hang.get('SU_KIEN') or []
    am = [(float(e[0]), str(e[1])) for e in su_kien if isinstance(e, tuple) and len(e) >= 2]
    ev += [(a, 'âm ' + b) for a, b in am if b.split('@')[0] in AM_LON or b.startswith('cm_')]
    ev.sort()
    mocs = sorted(set([0.0, tong] + [round(t, 3) for t, _ in ev]))
    gap = [(round(a, 2), round(b, 2)) for a, b in zip(mocs, mocs[1:]) if b - a > nguong]
    lan1 = next((t for t, n in ev if re.search(r'LẦN 1', n)), None)
    kq = {"file": os.path.abspath(file_tap), "tong_giay": tong, "so_nhip": len(ev), "nhip": ev,
          "khoang_trong": gap, "lan1": lan1, "nguong": nguong,
          "va_cham_su_kien": [(a, b) for a, b in am if b.split('@')[0] in AM_VA_CHAM]}
    # vật trong khung: HOP_VAT = [('scene_x', t0, t1, 'tên', (x0, y0, x1, y1) toạ độ cảnh, chính?), ...]
    vat = []
    for h in hang.get('HOP_VAT') or []:
        sc, t0, t1, ten, hop = h[:5]; chinh = bool(h[5]) if len(h) > 5 else False
        moc = hang.get(moc_canh.get(sc, ''))
        if not moc:
            vat.append({"vat": ten, "canh": sc, "loi": "không tìm thấy mốc máy BC.may(t, MOC…) của cảnh"}); continue
        xau, cao_min = None, None
        t = t0
        while t <= t1 + 1e-9:
            F, S, Z = _may(t + moc_lech.get(sc, 0.0), moc)      # mốc máy ghi theo T = hằng + t thì dời giờ
            hm = _hop_man(F, S, Z, hop)
            l = _loi_khung(hm); m = max(l.values(), default=0)
            if l and (xau is None or m > xau[0]):
                xau = (m, t, l, F, S, Z)
            if chinh:
                c = (hm[3] - hm[1]) / 1920
                if cao_min is None or c < cao_min[0]:
                    cao_min = (c, t)
            t = round(t + buoc, 3)
        r = {"vat": ten, "canh": sc, "tu": off.get(sc, 0) + t0, "den": off.get(sc, 0) + t1}
        if xau:
            m, t, l, F, S, Z = xau
            r["loi"] = ", ".join(f"lấn {k} {v:.0f}px" for k, v in l.items()) + f" ở {off.get(sc, 0) + t:.1f}s (Z {Z:.2f})"
            g = _goi_y_F(F, S, Z, hop)
            r["goi_y"] = f"dời F về {g} ở mốc gần {t:.1f}s trong cảnh" if g else "giảm Z hoặc đặt các vật gần nhau hơn"
        if chinh and cao_min:
            r["cao_thap_nhat"] = round(cao_min[0], 3)
            if cao_min[0] < CAO_CHINH_TOI_THIEU:
                r["loi_cao"] = f"chỉ cao {cao_min[0]:.0%} khung ở {off.get(sc, 0) + cao_min[1]:.1f}s (cần ≥ {CAO_CHINH_TOI_THIEU:.0%}: tăng s hoặc Z)"
        vat.append(r)
    kq["vat"] = vat
    kq["co_hop_vat"] = 'HOP_VAT' in hang
    return kq


def cham_tap(kt):
    """Hai mục CẢNH BÁO (điểm None) cho báo cáo."""
    d = {}
    ghi = f"{kt['so_nhip']} nhịp trong {kt['tong_giay']:.1f} s; "
    ghi += ("đoạn > %.0f s không nhịp mới: " % kt['nguong'] + ", ".join(f"{a}–{b}s" for a, b in kt['khoang_trong'])) \
        if kt['khoang_trong'] else "không có đoạn trống nhịp"
    if kt['lan1'] is None:
        ghi += "; không thấy chữ 'LẦN 1'"
    elif kt['lan1'] > LAN1_TRE_NHAT:
        ghi += f"; LẦN 1 ở {kt['lan1']:.1f}s – trễ hơn mốc {LAN1_TRE_NHAT:.0f}s"
    else:
        ghi += f"; LẦN 1 ở {kt['lan1']:.1f}s"
    xau = kt['khoang_trong'] or (kt['lan1'] or 0) > LAN1_TRE_NHAT
    d["Nhịp truyện (file tập)"] = (None, ("CẢNH BÁO: " if xau else "") + ghi)
    if not kt['co_hop_vat']:
        d["Vật trong khung (file tập)"] = (None, "File tập chưa khai báo HOP_VAT – xem SKILL.md 3b-4")
    else:
        loi = [f"{v['vat']}: {v.get('loi', '')}{'; ' if v.get('loi') and v.get('loi_cao') else ''}{v.get('loi_cao', '')}"
               + (f" → {v['goi_y']}" if v.get('goi_y') else "") for v in kt['vat'] if v.get('loi') or v.get('loi_cao')]
        d["Vật trong khung (file tập)"] = (None, ("CẢNH BÁO: " + " | ".join(loi)) if loi else
                                           f"{len(kt['vat'])} vật trong vùng an toàn, nhân vật chính đủ cao")
    return d


def kiem_duyet(video, thu_muc, buoc=0.5, file_chu=None, file_tap=None):
    os.makedirs(thu_muc, exist_ok=True)
    t0 = time.time()
    tt = thong_tin(video)
    kq = {"video": os.path.abspath(video), "thong_tin": tt}
    kq["am_thanh"] = do_am_thanh(video, tt["thoi_luong"]) if tt["co_am_thanh"] else \
        {"lufs": None, "dinh_dbtp": None, "lra": None, "khoang_lang": []}
    khung_mau, cdong = doc_khung(video, buoc)
    kq["hinh_anh"] = do_hinh_anh(khung_mau, cdong, tt["thoi_luong"])
    kq["dung_hinh"] = tim_dung_hinh(cdong, tt["thoi_luong"])
    cd = [v for t, v in cdong if t <= 1.0]
    kq["chuyen_dong_giay_dau"] = round(float(np.mean(cd)) if cd else 0.0, 3)

    goc_chu = file_chu or os.path.splitext(video)[0] + "_chu.json"     # góp ý ĐX09: chỉ suy _nhip.json từ tên đúng đuôi
    file_nhip = goc_chu[:-len("_chu.json")] + "_nhip.json" if goc_chu.endswith("_chu.json") else os.path.splitext(video)[0] + "_nhip.json"
    nhip = json.load(open(file_nhip, encoding="utf-8")) if os.path.exists(file_nhip) else None
    kq["tap"] = kiem_tap(file_tap) if file_tap else None
    if kq["tap"] and kq["tap"]["va_cham_su_kien"]:      # tiếng động khai báo ở SU_KIEN (am_thanh_lop) cũng được đo
        nhip = dict(nhip or {}); nhip["sfx"] = list(nhip.get("sfx", [])) + [[t, n.split('@')[0]] for t, n in kq["tap"]["va_cham_su_kien"]]
    kq["dong_bo"] = do_dong_bo(nhip, cdong) if nhip is not None else None
    file_chu = file_chu or os.path.splitext(video)[0] + "_chu.json"
    nhat_ky = json.load(open(file_chu, encoding="utf-8")) if os.path.exists(file_chu) else None
    if nhat_ky is not None:      # ĐX11: chấm theo hộp chữ khai báo
        kq["chu"], hop_theo_t = do_chu_khai_bao(nhat_ky, tt.get("rong") or 1080, tt.get("cao") or 1920)
        kq["chu"]["nguon"] = file_chu
    else:                        # không có nhật ký: đoán từ ảnh, chỉ cảnh báo như cũ
        kq["chu"], hop_theo_t = do_chu(khung_mau)
    anh = os.path.join(thu_muc, "bang_khung.png")
    ve_bang_khung(khung_mau, anh, hop_theo_t=hop_theo_t)
    diem, tb, dat = cham(kq)
    kq["diem"] = {k: {"diem": v[0], "ghi_chu": v[1]} for k, v in diem.items()}
    kq["diem_trung_binh"], kq["dat"] = tb, dat
    kq["thoi_gian_do_giay"] = round(time.time() - t0, 2)
    kq["bang_khung"] = anh

    with open(os.path.join(thu_muc, "bao_cao.json"), "w", encoding="utf-8") as fp:
        json.dump(kq, fp, ensure_ascii=False, indent=2)
    dong = [f"# Báo cáo kiểm duyệt tự động – {os.path.basename(video)}", "",
            f"- Thời lượng: {tt['thoi_luong']:.1f} s, {tt.get('rong')}×{tt.get('cao')}, {tt.get('fps', 0):.0f} khung/giây",
            f"- Thời gian đo: {kq['thoi_gian_do_giay']} s",
            f"- Bảng khung mỗi {buoc} s: `{anh}` (khung vàng = vùng an toàn Shorts)", "",
            "| Mục | Điểm (1–5) | Số đo |", "|---|---|---|"]
    for k, v in diem.items():
        dong.append(f"| {k} | {'–' if v[0] is None else v[0]} | {v[1]} |")
    dong += ["", f"**Điểm trung bình (các mục đo tự động): {tb} – {'ĐẠT' if dat else 'CHƯA ĐẠT'}** "
                 "(chuẩn Cổng 3: TB ≥ 4 và không mục nào < 3).",
             "Mục có điểm \"–\" là cảnh báo, không tính vào kết luận: Kiểm duyệt tự xác nhận trên bảng khung."]
    with open(os.path.join(thu_muc, "bao_cao.md"), "w", encoding="utf-8") as fp:
        fp.write("\n".join(dong) + "\n")
    return kq


def main():
    ap = argparse.ArgumentParser(description="Kiểm duyệt tự động video Shorts")
    ap.add_argument("video", nargs="?", default=None)
    ap.add_argument("--ra", default=None, help="thư mục báo cáo")
    ap.add_argument("--buoc", type=float, default=0.5, help="giây giữa 2 khung trong bảng khung")
    ap.add_argument("--chu", default=None, help="nhật ký hộp chữ make.py ghi (mặc định <video>_chu.json)")
    ap.add_argument("--tap", default=None, help="file tập epNN_ten.py: kiểm nhịp truyện + vật trong khung (ĐX13)")
    a = ap.parse_args()
    if a.video is None:         # Cổng 2: chỉ kiểm file tập, trước render
        if not a.tap:
            ap.error("cần video hoặc --tap <file tập>")
        kt = kiem_tap(a.tap)
        print(f"# Kiểm file tập trước render – {os.path.basename(a.tap)}\n")
        for t, n in kt["nhip"]:
            print(f"{t:6.2f}  {n}")
        print()
        for k, v in cham_tap(kt).items():
            print(f"- {k}: {v[1]}")
        sys.exit(0)
    ra = a.ra or os.path.splitext(a.video)[0] + "_kiem_duyet"
    kq = kiem_duyet(a.video, ra, a.buoc, a.chu, a.tap)
    print(open(os.path.join(ra, "bao_cao.md"), encoding="utf-8").read())
    sys.exit(0 if kq["dat"] else 1)


if __name__ == "__main__":
    main()
