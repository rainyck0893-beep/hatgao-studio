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

Cách dùng:
  python3 kiem_duyet_tu_dong.py video.mp4 [--ra thu_muc_bao_cao] [--buoc 0.5]
Kết quả: <ra>/bao_cao.md, <ra>/bao_cao.json, <ra>/bang_khung.png
Mã thoát: 0 nếu ĐẠT (điểm TB ≥ 4 và không mục nào < 3), 1 nếu CHƯA ĐẠT.
Chỉ dùng ffmpeg, numpy, opencv. Không cần mạng.
"""
import argparse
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


SFX_VA_CHAM = {'thud', 'pop', 'boing', 'crack', 'clink', 'click', 'plink', 'ding'}   # tiếng va chạm phải trùng hình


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


def kiem_duyet(video, thu_muc, buoc=0.5, file_chu=None):
    os.makedirs(thu_muc, exist_ok=True)
    t0 = time.time()
    tt = thong_tin(video)
    kq = {"video": os.path.abspath(video), "thong_tin": tt}
    kq["am_thanh"] = do_am_thanh(video, tt["thoi_luong"]) if tt["co_am_thanh"] else \
        {"lufs": None, "dinh_dbtp": None, "lra": None, "khoang_lang": []}
    khung_mau, cdong = doc_khung(video, buoc)
    kq["dung_hinh"] = tim_dung_hinh(cdong, tt["thoi_luong"])
    cd = [v for t, v in cdong if t <= 1.0]
    kq["chuyen_dong_giay_dau"] = round(float(np.mean(cd)) if cd else 0.0, 3)

    file_nhip = (file_chu or os.path.splitext(video)[0] + "_chu.json").replace("_chu.json", "_nhip.json")
    kq["dong_bo"] = do_dong_bo(json.load(open(file_nhip, encoding="utf-8")), cdong) if os.path.exists(file_nhip) else None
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
    ap.add_argument("video")
    ap.add_argument("--ra", default=None, help="thư mục báo cáo")
    ap.add_argument("--buoc", type=float, default=0.5, help="giây giữa 2 khung trong bảng khung")
    ap.add_argument("--chu", default=None, help="nhật ký hộp chữ make.py ghi (mặc định <video>_chu.json)")
    a = ap.parse_args()
    ra = a.ra or os.path.splitext(a.video)[0] + "_kiem_duyet"
    kq = kiem_duyet(a.video, ra, a.buoc, a.chu)
    print(open(os.path.join(ra, "bao_cao.md"), encoding="utf-8").read())
    sys.exit(0 if kq["dat"] else 1)


if __name__ == "__main__":
    main()
