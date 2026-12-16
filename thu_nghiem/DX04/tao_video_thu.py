#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tạo 2 video thử 5 giây (540×960) để kiểm chứng công cụ kiểm duyệt:
  tot.mp4  – đạt chuẩn: chuyển động liên tục, chữ bật trong vùng an toàn, âm thanh -14 LUFS
  loi.mp4  – cố tình lỗi: 2 giây đầu đứng hình, chữ sát đáy (dưới nút YouTube),
             âm thanh nhỏ (~-30 LUFS) và có khoảng lặng 1,5 giây.
"""
import math
import os
import subprocess
import sys

import cairocffi as cairo
import numpy as np

W, H, FPS, T = 540, 960, 30, 5.0
RA = sys.argv[1] if len(sys.argv) > 1 else "."


def ve(t, loi):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.55, 0.80, 0.95)
    g.add_color_stop_rgb(1, 0.70, 0.88, 0.55)
    c.set_source(g); c.paint()
    tt = 0.0 if (loi and t < 2.0) else t          # lỗi: đứng hình 2 giây đầu
    # Hạt Gạo nhảy có bẹp/giãn
    pha = (tt * 1.6) % 1.0
    cao = abs(math.sin(pha * math.pi))
    y = 640 - 260 * cao
    bep = 1.0 + (0.25 if cao < 0.08 else -0.08 * cao)
    x = 270 + 60 * math.sin(tt * 1.3)
    c.save(); c.translate(x, y); c.scale(1 / bep, bep)
    c.set_source_rgb(0.98, 0.97, 0.92)
    c.scale(1.0, 1.35); c.arc(0, 0, 70, 0, 2 * math.pi); c.fill_preserve()
    c.set_source_rgb(0.45, 0.35, 0.25); c.set_line_width(4); c.stroke(); c.restore()
    for dx in (-24, 24):
        c.set_source_rgb(0.1, 0.08, 0.05); c.arc(x + dx, y - 15, 9, 0, 2 * math.pi); c.fill()
    # chữ bật trắng viền nâu đậm
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(64)
    chu = "BOING!"
    ext = c.text_extents(chu)
    ty = 900 if loi else 250                      # lỗi: sát đáy, dưới vùng giao diện
    c.move_to((W - ext[2]) / 2, ty)
    c.text_path(chu)
    c.set_source_rgb(0.30, 0.15, 0.05); c.set_line_width(10); c.stroke_preserve()
    c.set_source_rgb(1, 1, 1); c.fill()
    buf = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)
    return buf[..., :3].copy()          # BGRx -> BGR (cairo little-endian)


def am_thanh(loi, duong):
    sr = 44100
    t = np.arange(int(sr * T)) / sr
    nhac = np.zeros_like(t)
    notes = [523.25, 659.25, 783.99, 659.25]
    for k in range(int(T * 4)):
        a, b = int(k * sr / 4), int((k + 1) * sr / 4)
        tt = t[a:b] - t[a]
        nhac[a:b] = np.sin(2 * np.pi * notes[k % 4] * tt) * np.exp(-tt * 6)
    nhac += 0.3 * np.sin(2 * np.pi * 130.8 * t)
    if loi:
        nhac[int(2.0 * sr):int(3.5 * sr)] = 0     # lặng 1,5 giây
    nhac /= np.abs(nhac).max()
    pcm = (nhac * 0.9 * 32767).astype(np.int16)
    raw = duong + ".raw"
    pcm.tofile(raw)
    return raw


def tao(ten, loi):
    out = os.path.join(RA, ten)
    raw = am_thanh(loi, out)
    af = "volume=-24dB" if loi else "loudnorm=I=-14:TP=-1.5:LRA=11"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "s16le", "-ar", "44100", "-ac", "1", "-i", raw,
                          "-af", af, "-ar", "44100",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "128k", "-shortest", out], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)):
        p.stdin.write(ve(i / FPS, loi).tobytes())
    p.stdin.close(); p.wait()
    os.remove(raw)
    print("đã tạo", out)


if __name__ == "__main__":
    os.makedirs(RA, exist_ok=True)
    tao("tot.mp4", False)
    tao("loi.mp4", True)
