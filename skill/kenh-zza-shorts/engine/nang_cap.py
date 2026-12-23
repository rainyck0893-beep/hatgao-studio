"""Buổi học tập trung 19/12 – nâng chất lượng so với video mẫu chợ nổi.
1) gao2 / nep2: nhân vật cận cảnh (thân hạt gạo thật, mắt có tròng trắng + mống nâu + 2 đốm sáng, lông mày mảnh
   luôn có, má hồng mềm, viền mảnh, tay chân mềm có bàn tay tròn, nón lá to có vân + quai).
   bieu_cam: 'vui' | 'to_mo' | 'thich' | 'hoang' | 'cuoi' | 'ngai' | 'tu_hao'.
2) Hiệu ứng nước: gon (vòng gợn), bot (nước bắn có trọng lực), vet_xuong (vệt rẽ nước), cheo_bot (bọt mái chèo).
3) hau_ky(anh, mat_troi, t): tia nắng xuyên (god rays), hào quang, chỉnh màu giờ vàng, hạt phim.
Dùng: from nang_cap import gao2, nep2, gon, bot, vet_xuong, hau_ky"""
import math, random
import cairocffi as cairo, numpy as np, cv2

INK = (0.37, 0.25, 0.16)


def _el(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(max(rx, 1e-3), max(ry, 1e-3)); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def _than_gao(c, sq=0.0):
    """Đường viền hạt gạo: đầu tròn hơi nhỏ, đáy thuôn, hơi lệch như hạt thật. Đơn vị: cao 100, rộng ~70."""
    c.move_to(0, -50)
    c.curve_to(22, -50, 36, -30, 36, -2)
    c.curve_to(36, 24, 24, 50, 3, 51)
    c.curve_to(-20, 52, -35, 28, -35, 0)
    c.curve_to(-35, -30, -21, -50, 0, -50)
    c.close_path()


BIEU_CAM = {   # (mở mắt, cỡ mống, lông mày, miệng, mắt to)
    'vui': (1.0, 1.0, 'cong', 'cuoi', 1.0),
    'to_mo': (1.0, 1.05, 'nhuong', 'o', 1.08),
    'thich': (1.0, 1.15, 'nhuong', 'ha', 1.12),
    'hoang': (1.0, 0.42, 'vot', 'hoang', 1.32),
    'cuoi': (-1, 1.0, 'cong', 'ha_to', 1.0),
    'ngai': (0.62, 1.0, 'lo', 'meo', 1.0),
    'tu_hao': (-1, 1.0, 'nhuong', 'cuoi', 1.0),
    'nham': (-2, 1.0, 'lo', 'nghien', 1.0),
}


VIEN_MIENG = False      # True: miệng nhe răng ('hoang', 'nham') có viền, không chìm vào thân trắng (bật bằng boi_canh.chuan_moi())


def mat2(c, bieu_cam='vui', look=(0.0, 0.0), chop=0.0, ex=14, ey=0, my=19, t=0.0):
    """Khuôn mặt v2 (toạ độ cục bộ thân cao 100). chop: 0..1 nhắm mắt (chớp)."""
    mo, mong, may, mieng, to = BIEU_CAM[bieu_cam]
    lx, ly = look[0] * 3.2, look[1] * 2.4
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    run = 1.2 * math.sin(t * 60) if bieu_cam == 'hoang' else 0.0
    for sd in (-1, 1):
        x = sd * ex + run * 0.3; rx, ry = 8.2 * to, 10.2 * to
        if mo > 0:
            h = ry * max(0.06, mo * (1 - chop))
            # tròng trắng
            _el(c, x, ey, rx, h); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve()
            c.save(); c.clip()
            if bieu_cam != 'hoang':
                g = cairo.LinearGradient(0, ey - ry, 0, ey + ry)   # bóng mí trên đổ xuống
                g.add_color_stop_rgba(0, 0.75, 0.68, 0.72, 0.55); g.add_color_stop_rgba(0.45, 1, 1, 1, 0)
                c.set_source(g); c.paint()
            # mống mắt nâu + đồng tử
            ir = 6.6 * mong * (to if bieu_cam != 'hoang' else 1.0)
            ix, iy = x + lx, ey + ly + 0.8
            g = cairo.RadialGradient(ix, iy + ir * 0.4, 0.3, ix, iy, ir)
            g.add_color_stop_rgba(0, 0.78, 0.5, 0.26, 1); g.add_color_stop_rgba(0.75, 0.47, 0.27, 0.12, 1)
            g.add_color_stop_rgba(1, 0.27, 0.15, 0.07, 1)
            _el(c, ix, iy, ir, ir * 1.08); c.set_source(g); c.fill()
            _el(c, ix, iy, ir * 0.46, ir * 0.5); c.set_source_rgba(0.12, 0.07, 0.04, 1); c.fill()
            c.restore()
            # đốm sáng
            if bieu_cam == 'thich':
                for (dx, dy, r) in ((-2.4, -3.2, 2.8), (2.6, 2.4, 1.4)):
                    _sao(c, ix + dx, iy + dy, r * 1.5)
            else:
                _el(c, ix - ir * 0.38, iy - ir * 0.42, ir * 0.33, ir * 0.36); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
                _el(c, ix + ir * 0.35, iy + ir * 0.38, ir * 0.14, ir * 0.14); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
            # viền: mí trên đậm, mí dưới mảnh
            c.set_source_rgba(*INK)
            c.save(); c.translate(x, ey); c.scale(rx, max(h, 0.5))
            c.arc(0, 0, 1, math.pi * 1.05, math.pi * 1.95) if bieu_cam != 'hoang' else c.arc(0, 0, 1, 0, 2 * math.pi)
            c.restore(); c.set_line_width(2.6 if bieu_cam != 'hoang' else 1.8); c.stroke()
            c.save(); c.translate(x, ey); c.scale(rx, max(h, 0.5))
            c.arc(0, 0, 1, math.pi * 0.15, math.pi * 0.85); c.restore(); c.set_line_width(1.1); c.stroke()
            # mi cong ở đuôi mắt
            if bieu_cam != 'hoang':
                c.move_to(x + sd * rx * 0.85, ey - h * 0.55); c.line_to(x + sd * (rx + 2.6), ey - h * 0.78); c.set_line_width(1.8); c.stroke()
            if mo < 0.99 and bieu_cam == 'ngai':
                c.move_to(x - rx, ey - h); c.line_to(x + rx, ey - h); c.set_line_width(2.4); c.stroke()
        elif mo == -2:   # nhắm tịt > <
            c.move_to(x - sd * 7, ey - 5); c.line_to(x + sd * 6, ey); c.line_to(x - sd * 7, ey + 5)
            c.set_source_rgba(*INK); c.set_line_width(2.8); c.stroke()
        else:   # mắt cười ^ ^
            c.move_to(x - 7, ey + 2); c.curve_to(x - 3.5, ey - 6, x + 3.5, ey - 6, x + 7, ey + 2)
            c.set_source_rgba(*INK); c.set_line_width(2.8); c.stroke()
        # lông mày mảnh
        by = ey - 10.2 * to - 5.5
        c.set_source_rgba(*INK); c.set_line_width(2.0)
        if may == 'cong':
            c.move_to(x - 5.5, by + 1); c.curve_to(x - 2, by - 2.5, x + 2, by - 2.5, x + 5.5, by + 1)
        elif may == 'nhuong':
            c.move_to(x - 5.5, by); c.curve_to(x - 2, by - 4, x + 2, by - 4, x + 5.5, by - 0.5)
        elif may == 'vot':
            c.move_to(x - sd * 6, by - 11); c.curve_to(x - sd * 2, by - 13, x + sd * 3, by - 10, x + sd * 7, by - 4)
        elif may == 'lo':
            c.move_to(x - sd * 5.5, by - 3); c.line_to(x + sd * 5.5, by + 1.5)
        c.stroke()
    # má hồng mềm
    for sd in (-1, 1):
        g = cairo.RadialGradient(sd * 22, 12, 0.5, sd * 22, 12, 8.5)
        g.add_color_stop_rgba(0, 1, 0.48, 0.55, 0.75 if bieu_cam != 'hoang' else 0.45); g.add_color_stop_rgba(1, 1, 0.48, 0.55, 0)
        _el(c, sd * 22, 12, 9, 6.5); c.set_source(g); c.fill()
    # miệng
    c.set_source_rgba(*INK); c.set_line_width(2.2)
    if mieng == 'cuoi':
        c.move_to(-4.5, my - 1); c.curve_to(-2, my + 3.5, 2, my + 3.5, 4.5, my - 1); c.stroke()
    elif mieng == 'meo':
        c.move_to(-5, my + 1); c.curve_to(-2, my - 1.5, 1, my + 3, 5, my); c.stroke()
    elif mieng == 'o':
        _el(c, 0, my + 1.5, 3.2, 3.8); c.set_source_rgba(0.45, 0.14, 0.14, 1); c.fill_preserve()
        c.set_source_rgba(*INK); c.set_line_width(1.6); c.stroke()
    elif mieng in ('hoang', 'nghien'):   # miệng méo nghiến răng: 2 hàng răng trắng, không lưỡi
        rong, sau = (13, 17) if mieng == 'hoang' else (8, 7)
        w = 1.0 * math.sin(t * 47)
        c.move_to(-rong, my - 1 + w); c.curve_to(-rong * 0.3, my - 4, rong * 0.3, my - 2, rong, my - 3 - w)
        c.curve_to(rong + 2, my + sau * 0.6, rong * 0.6, my + sau, 0, my + sau - w)
        c.curve_to(-rong * 0.6, my + sau + 1, -rong - 2, my + sau * 0.6, -rong, my - 1 + w); c.close_path()
        c.set_source_rgba(0.3, 0.08, 0.1, 1); c.fill_preserve()
        vien_ = c.copy_path() if VIEN_MIENG else None      # clip() xoá đường nét nên nét viền cuối trước đây không hiện
        c.save(); c.clip()
        c.rectangle(-rong - 3, my - 6, rong * 2 + 6, 4 + sau * 0.28); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.rectangle(-rong - 3, my + sau * 0.72, rong * 2 + 6, sau); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.set_source_rgba(0.75, 0.72, 0.72, 1); c.set_line_width(0.8)
        for i in range(-3, 4):
            c.move_to(i * rong / 3.5, my - 6); c.line_to(i * rong / 3.5, my + sau + 2); c.stroke()
        c.restore()
        if vien_ is not None:
            c.new_path(); c.append_path(vien_)
        c.set_source_rgba(*INK); c.set_line_width(1.9); c.stroke()
    else:
        rong, sau = {'ha': (6.5, 8), 'ha_to': (9, 13)}[mieng]
        c.move_to(-rong, my - 2)
        c.curve_to(-rong * 0.8, my + sau, rong * 0.8, my + sau, rong, my - 2)
        c.close_path()
        c.set_source_rgba(0.42, 0.11, 0.13, 1); c.fill_preserve()
        c.save(); c.clip()
        _el(c, 0, my + sau * 0.95, rong * 0.75, sau * 0.42); c.set_source_rgba(1, 0.47, 0.5, 1); c.fill()
        c.restore()
        c.set_source_rgba(*INK); c.set_line_width(1.8); c.stroke()
    c.restore()


def _sao(c, x, y, r):
    c.save(); c.translate(x, y); c.move_to(0, -r)
    for i in range(4):
        a0 = -math.pi / 2 + i * math.pi / 2; a1 = a0 + math.pi / 2
        c.curve_to(0.12 * r * math.cos(a0 + 0.6), 0.12 * r * math.sin(a0 + 0.6), 0.12 * r * math.cos(a1 - 0.6), 0.12 * r * math.sin(a1 - 0.6),
                   r * math.cos(a1), r * math.sin(a1))
    c.close_path(); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.restore()


def _chi(c, x0, y0, x1, y1, cong=0.0, day=4.6, tay=True, mau=INK):
    """Tay/chân mềm: đường cong thon, đầu là bàn tay/bàn chân tròn."""
    mx, my_ = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny) or 1
    cx, cy = mx + nx / L * cong, my_ + ny / L * cong
    c.set_source_rgba(*mau); c.set_line_width(day); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x0, y0); c.curve_to(cx, cy, cx, cy, x1, y1); c.stroke()
    if tay:
        _el(c, x1, y1, day * 1.15, day * 1.15); c.fill()
    else:
        a = math.atan2(y1 - cy, x1 - cx)
        c.save(); c.translate(x1, y1); c.rotate(a - math.pi / 2 if abs(x1 - x0) < 8 else 0)
        _el(c, (3 if x1 >= x0 else -3), 1.5, day * 1.7, day * 1.0); c.restore(); c.fill()


def non_la(c, tilt=0.0, dy=0.0, quai=False, rong=60):
    """Nón lá to: chóp cao, vân vòng + vân nan xoè, mép sáng, quai mảnh."""
    c.save(); c.translate(0, -47 + dy); c.rotate(tilt)
    if quai:
        c.set_source_rgba(0.55, 0.36, 0.2, 0.9); c.set_line_width(1.4)
        c.move_to(-26, 6); c.curve_to(-30, 40, -12, 62, -2, 62); c.stroke()
    c.move_to(0, -50); c.curve_to(-16, -30, -40, -4, -rong, 6)
    c.curve_to(-30, 16, 30, 16, rong, 6); c.curve_to(40, -4, 16, -30, 0, -50); c.close_path()
    g = cairo.LinearGradient(-50, -50, 50, 15)
    g.add_color_stop_rgba(0, 0.99, 0.91, 0.66, 1); g.add_color_stop_rgba(0.55, 0.92, 0.77, 0.43, 1); g.add_color_stop_rgba(1, 0.74, 0.55, 0.27, 1)
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    c.set_source_rgba(0.62, 0.44, 0.2, 0.45); c.set_line_width(0.9)
    for f in (0.22, 0.38, 0.54, 0.7, 0.86):
        c.move_to(-rong * f, -54 + 60 * f); c.curve_to(-rong * f * 0.5, -48 + 70 * f, rong * f * 0.5, -48 + 70 * f, rong * f, -54 + 60 * f); c.stroke()
    c.set_source_rgba(0.62, 0.44, 0.2, 0.22)
    for i in range(-8, 9):
        c.move_to(0, -54); c.line_to(i * rong / 8, 12); c.stroke()
    g = cairo.LinearGradient(0, 0, 0, 16)   # mép dưới tối (khối)
    g.add_color_stop_rgba(0, 0.4, 0.25, 0.1, 0); g.add_color_stop_rgba(1, 0.4, 0.25, 0.1, 0.4)
    c.set_source(g); c.paint()
    c.restore()
    c.set_source_rgba(0.5, 0.33, 0.14, 1); c.set_line_width(1.9); c.stroke()
    c.restore()


def gao2(c, x, y, s, bieu_cam='vui', look=(0.0, 0.0), chop=0.0, tay_t=(0.0, 0.0), tay_p=(0.0, 0.0), chan='dung',
         squash=1.0, rot=0.0, non_dy=0.0, non_tilt=0.0, t=0.0, mo_hoi=0, don_chan=0.0, tay_p_toi=None, chan_p_toi=None, bun=0.0):
    """Hạt Gạo v2. (x, y) = tâm thân, s = chiều cao thân (px). tay_t/tay_p: góc nâng tay trái/phải 0 (buông) .. 1 (giơ cao)
    hoặc -1 (chống nạnh/ra sau). chan: 'dung' | 'ngoi' | 'bay' (co lên, đạp) | 'cuoi' (dạng chân khi cưỡi) | 'nhun'.
    bun: 0..1, lấm bùn thành màu gạo lứt (Tập 6)."""
    c.save(); c.translate(x, y); c.rotate(rot); k = s / 100.0
    c.scale(k / math.sqrt(squash), k * squash)
    # chân
    if chan == 'ngoi':
        _chi(c, -12, 42, -30, 60, 6, tay=False); _chi(c, 12, 42, 30, 60, -6, tay=False)
    elif chan == 'bay':
        p = math.sin(t * 22)
        _chi(c, -12, 44, -24 + 6 * p, 68 - 8 * p, 9, tay=False); _chi(c, 12, 44, 22 - 6 * p, 66 + 8 * p, -9, tay=False)
    elif chan == 'cuoi':  # dạng chân khi cưỡi (Tập 6)
        _chi(c, -14, 40, -40, 58, 10, tay=False); _chi(c, 14, 40, 40, 58, -10, tay=False)
    elif chan_p_toi:      # một chân đạp vào điểm (vd. thân cây), chân kia co
        _chi(c, -12, 44, -20, 64, 10, tay=False); _chi(c, 12, 44, chan_p_toi[0], chan_p_toi[1], -6, tay=False)
    else:
        nh = 4 * don_chan
        _chi(c, -12, 44, -15, 72 - nh, 3, tay=False); _chi(c, 12, 44, 15, 72 - nh, -3, tay=False)
    # tay (sau thân khi buông)
    def tay(sd, a, rung=0.0):
        ang = math.radians(30 - 100 * a + rung)
        x0, y0 = sd * 31, 6
        x1, y1 = x0 + sd * 27 * math.cos(ang), y0 + 27 * math.sin(ang)
        _chi(c, x0, y0, x1, y1, -sd * 7 * (1 - abs(a)), day=4.4)
    vung = 18 * math.sin(t * 38) if bieu_cam == 'hoang' else 0
    tay(-1, tay_t[0], vung + tay_t[1])
    if tay_p_toi:          # tay phải nắm vào điểm cố định (toạ độ cục bộ), vd. cây bẹo
        _chi(c, 31, 6, tay_p_toi[0], tay_p_toi[1], -5, day=4.4)
    else:
        tay(1, tay_p[0], -vung + tay_p[1])
    # thân
    _than_gao(c)
    g = cairo.RadialGradient(-12, -20, 3, 0, 0, 62)
    g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(0.55, 0.995, 0.985, 0.96, 1)
    g.add_color_stop_rgba(0.85, 0.96, 0.92, 0.85, 1); g.add_color_stop_rgba(1, 0.9, 0.84, 0.75, 1)
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    g = cairo.LinearGradient(-36, 0, 36, 0)   # ánh hồng đào trong thân (cảm giác trong mờ)
    g.add_color_stop_rgba(0, 1, 0.86, 0.78, 0.0); g.add_color_stop_rgba(1, 1, 0.82, 0.7, 0.28)
    c.set_source(g); c.paint()
    g = cairo.LinearGradient(0, -52, 0, -18)  # bóng vành nón
    g.add_color_stop_rgba(0, 0.45, 0.32, 0.22, 0.45); g.add_color_stop_rgba(1, 0.45, 0.32, 0.22, 0)
    c.set_source(g); c.paint()
    if bun > 0:           # lấm bùn: phủ màu gạo lứt + đốm bùn (Tập 6)
        c.set_source_rgba(0.55, 0.36, 0.2, 0.82 * bun); c.paint()
        rb = random.Random(9)
        for _ in range(9):
            _el(c, rb.uniform(-34, 34), rb.uniform(-40, 46), rb.uniform(4, 9), rb.uniform(4, 9))
            c.set_source_rgba(0.38, 0.24, 0.12, 0.7 * bun); c.fill()
    _el(c, -17, -20, 5.5, 11); c.set_source_rgba(1, 1, 1, 0.75 * (1 - 0.6 * bun)); c.fill()
    if bieu_cam == 'hoang' and bun < 1:   # mặt tái xanh từ trán xuống (kiểu hoạt hình)
        g = cairo.LinearGradient(0, -50, 0, 5)
        g.add_color_stop_rgba(0, 0.55, 0.78, 1, 0.55 * (1 - bun)); g.add_color_stop_rgba(1, 0.66, 0.85, 1, 0)
        c.set_source(g); c.paint()
    c.restore()
    c.set_source_rgba(*INK); c.set_line_width(2.4); c.stroke()
    if bun > 0:           # 3 giọt bùn ở mép dưới thân
        for gx in (-22, 4, 24):
            _el(c, gx, 50, 3.2, 5); c.set_source_rgba(0.42, 0.27, 0.14, 0.85 * bun); c.fill()
    mat2(c, bieu_cam, look, chop, t=t)
    for i in range(mo_hoi):
        _giot(c, 30 + 8 * i, -34 + 14 * i + 6 * ((t * 1.5 + i * 0.4) % 1), 4.5)
    non_la(c, non_tilt, non_dy)
    if bun > 0:           # đốm bùn trên nón (toạ độ nón như non_la)
        c.save(); c.translate(0, -47 + non_dy); c.rotate(non_tilt)
        for bx, by, br in ((-30, 0, 9), (14, -14, 7), (36, 2, 6)):
            _el(c, bx, by, br, br * 0.7); c.set_source_rgba(0.42, 0.27, 0.14, 0.75 * bun); c.fill()
        c.restore()
    c.restore()


def nep2(c, x, y, s, bieu_cam='vui', look=(0.0, 0.0), chop=0.0, tay_t=(0.0, 0.0), tay_p=(0.0, 0.0), chan='dung',
         squash=1.0, rot=0.0, t=0.0, mo_hoi=0):
    """Hạt Nếp v2: thân tròn trắng ngà, khăn rằn ca rô đen trắng quấn đầu, nút + 2 đuôi khăn bên phải (giữ thiết kế gốc)."""
    c.save(); c.translate(x, y); c.rotate(rot); k = s / 100.0
    c.scale(k / math.sqrt(squash), k * squash)
    if chan == 'ngoi':
        _chi(c, -14, 40, -32, 56, 6, tay=False); _chi(c, 14, 40, 32, 56, -6, tay=False)
    else:
        _chi(c, -14, 40, -17, 70, 3, tay=False); _chi(c, 14, 40, 17, 70, -3, tay=False)
    for sd, a in ((-1, tay_t), (1, tay_p)):
        ang = math.radians(30 - 100 * a[0] + a[1])
        x0 = sd * 38; x1, y1 = x0 + sd * 26 * math.cos(ang), 6 + 26 * math.sin(ang)
        _chi(c, x0, 6, x1, y1, -sd * 6, day=4.4)
    _el(c, 0, 0, 41, 46)
    g = cairo.RadialGradient(-14, -16, 3, 0, 0, 60)
    g.add_color_stop_rgba(0, 1, 0.995, 0.97, 1); g.add_color_stop_rgba(0.6, 0.98, 0.95, 0.88, 1); g.add_color_stop_rgba(1, 0.86, 0.8, 0.69, 1)
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    c.save(); c.translate(0, -30); c.rotate(-0.05)
    c.rectangle(-50, -8, 100, 17); c.set_source_rgba(0.97, 0.96, 0.93, 1); c.fill()
    for i in range(-10, 10):
        for j in range(3):
            if (i + j) % 2 == 0:
                c.rectangle(i * 5.4, -8 + j * 5.7, 5.4, 5.7); c.set_source_rgba(0.15, 0.14, 0.15, 1); c.fill()
    g = cairo.LinearGradient(0, -8, 0, 9); g.add_color_stop_rgba(0, 1, 1, 1, 0.18); g.add_color_stop_rgba(1, 0, 0, 0, 0.25)
    c.rectangle(-50, -8, 100, 17); c.set_source(g); c.fill(); c.restore()
    _el(c, -18, -2, 5, 8); c.set_source_rgba(1, 1, 1, 0.6); c.fill()
    c.restore()
    c.set_source_rgba(*INK); c.set_line_width(2.4); c.stroke()
    bay = 0.18 * math.sin(t * 9)
    for dy, ang in ((8, 0.55 + bay), (-1, 0.12 + bay * 0.6)):
        c.save(); c.translate(40, -30); c.rotate(ang)
        c.move_to(0, -5); c.curve_to(12, -7, 20, -3, 28, -6); c.line_to(28, 5); c.curve_to(20, 8, 12, 4, 0, 5); c.close_path()
        c.set_source_rgba(0.15, 0.14, 0.15, 1); c.fill()
        for q in range(3):
            c.rectangle(5 + q * 8, -5, 3, 10); c.set_source_rgba(0.97, 0.96, 0.93, 1); c.fill()
        c.restore()
    _el(c, 40, -30, 7, 7); c.set_source_rgba(0.15, 0.14, 0.15, 1); c.fill()
    c.save(); c.translate(0, 4); c.scale(0.95, 0.95); mat2(c, bieu_cam, look, chop, ex=14, ey=-2, my=14, t=t); c.restore()
    for i in range(mo_hoi):
        _giot(c, -36, -10 + 10 * i, 4.5)
    c.restore()


def _giot(c, x, y, r):
    c.save(); c.translate(x, y)
    c.move_to(0, -r * 1.8); c.curve_to(r * 0.9, -r * 0.4, r, r * 0.8, 0, r); c.curve_to(-r, r * 0.8, -r * 0.9, -r * 0.4, 0, -r * 1.8)
    c.set_source_rgba(0.55, 0.8, 1, 0.95); c.fill_preserve(); c.set_source_rgba(0.2, 0.45, 0.7, 1); c.set_line_width(1.0); c.stroke()
    _el(c, -r * 0.3, -r * 0.1, r * 0.22, r * 0.4); c.set_source_rgba(1, 1, 1, 0.9); c.fill(); c.restore()


# ------------------------------------------------------------------ nước
def gon(c, x, y, t, t0, n=3, rmax=170, det=0.22, a=0.75, dur=1.4):
    """Vòng gợn lan trên mặt nước (det: độ dẹt theo phối cảnh)."""
    for i in range(n):
        p = (t - t0 - i * 0.16) / dur
        if 0 < p < 1:
            r = rmax * (1 - (1 - p) ** 2)
            c.save(); c.translate(x, y); c.scale(1, det); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(1, 1, 1, a * (1 - p) ** 1.5); c.set_line_width(3.5 * (1 - p) + 1); c.stroke()


def bot(c, x, y, t, t0, n=26, luc=1.0, seed=1, dur=0.95, rong=1.0, mau=(0.9, 0.97, 1.0)):
    """Nước bắn: vương miện nước + giọt bay theo parabol, kéo dài theo vận tốc."""
    p = t - t0
    if not 0 <= p < dur:
        return
    r = random.Random(seed)
    if p < 0.35:   # vương miện
        q = p / 0.35; hh = 90 * luc * math.sin(math.pi * q)
        c.save(); c.translate(x, y)
        for sd in (-1, 1):
            c.move_to(sd * 30 * rong, 0); c.curve_to(sd * 50 * rong, -hh * 0.6, sd * 70 * rong, -hh, sd * (85 + 40 * q) * rong, -hh * 0.8)
            c.curve_to(sd * 75 * rong, -hh * 0.4, sd * 60 * rong, 0, sd * 40 * rong, 4)
        c.set_source_rgba(*mau, 0.75 * (1 - q)); c.fill(); c.restore()
    for i in range(n):
        ang = math.radians(r.uniform(-160, -20)); v = r.uniform(380, 900) * luc
        vx, vy = v * math.cos(ang) * rong, v * math.sin(ang)
        tt = p - r.uniform(0, 0.08)
        if tt < 0:
            continue
        px, py = x + vx * tt, y + vy * tt + 0.5 * 2600 * tt * tt
        if py > y + 10:
            continue
        sp = math.hypot(vx, vy + 2600 * tt); rr = r.uniform(3, 8) * luc ** 0.5
        c.save(); c.translate(px, py); c.rotate(math.atan2(vy + 2600 * tt, vx))
        _el(c, 0, 0, rr + sp * 0.012, rr * 0.8); c.set_source_rgba(*mau, 0.9 * (1 - p / dur))
        c.fill(); _el(c, -rr * 0.2, -rr * 0.3, rr * 0.35, rr * 0.25); c.set_source_rgba(1, 1, 1, 1 - p / dur); c.fill(); c.restore()


def vet_xuong(c, x, y, t, dai=420, a=0.55, huong=-1):
    """Vệt rẽ nước sau đuôi xuồng (huong=-1: vệt kéo về bên trái)."""
    for i in range(5):
        ph = (t * 1.2 + i * 0.2) % 1
        xx = x + huong * dai * ph; w = 18 + 60 * ph
        c.save(); c.translate(xx, y + 6 * ph); c.scale(1, 0.25)
        c.arc(0, 0, w, math.pi * 0.1, math.pi * 0.9); c.restore()
        c.set_source_rgba(1, 1, 1, a * (1 - ph)); c.set_line_width(3); c.stroke()


# ------------------------------------------------------------------ hậu kỳ
_GR = {}


def hau_ky(anh, mat_troi=(790, 640), t=0.0, tia=0.3, hat=3.0, am=0.7):
    """Hậu kỳ khung BGR: tia nắng xuyên toả từ mặt trời, ánh vàng phủ vùng sáng, chỉnh màu giờ vàng, hạt phim nhẹ."""
    H, W = anh.shape[:2]
    f = anh.astype(np.float32)
    # tia nắng: lấy vùng sáng ở 1/4 độ phân giải, mờ dần theo tia hướng tâm mặt trời
    q = cv2.resize(anh, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    lum = q.mean(axis=2)
    sx, sy = mat_troi[0] / 4, mat_troi[1] / 4
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    gan = np.exp(-((xx - sx) ** 2 + (yy - sy) ** 2) / (2 * (W / 4 * 0.28) ** 2))   # chỉ vùng sáng gần mặt trời mới toả tia
    m = (np.clip((lum - 200) / 50, 0, 1) * gan)[..., None] * q
    acc = np.zeros_like(m); w = 1.0; tong = 0
    for i in range(14):
        s = 1 + 0.06 * i
        M = np.float32([[s, 0, sx - s * sx], [0, s, sy - s * sy]])
        acc += cv2.warpAffine(m, M, (W // 4, H // 4), flags=cv2.INTER_LINEAR) * w; tong += w; w *= 0.88
    acc = cv2.GaussianBlur(acc / tong, (0, 0), 3)
    f += cv2.resize(acc, (W, H)) * np.float32([0.75, 0.92, 1.15]) * tia * 2.2
    # chỉnh màu giờ vàng: vùng tối hơi tím-xanh, vùng sáng vàng ấm
    l = (f.mean(axis=2, keepdims=True) / 255.0)
    f += (np.float32([10, 2, -6]) * (1 - l) + np.float32([-10, 3, 12]) * l) * am
    # nén vùng sáng (mặt trắng không cháy): trên 215 chỉ còn 45 %
    f = np.where(f > 215, 215 + (f - 215) * 0.45, f)
    # hạt phim (đổi theo khung, nhẹ)
    key = (H, W)
    if key not in _GR:
        _GR[key] = np.random.default_rng(7).normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = _GR[key]; o = int(t * 997) % 97
    gg = cv2.resize(np.roll(np.roll(g, o, 0), o * 3, 1), (W, H), interpolation=cv2.INTER_LINEAR)
    f += gg[..., None] * hat
    return np.clip(f, 0, 255).astype(np.uint8)


def ve_chu_len(anh, ve):
    """Vẽ chữ (caption, chữ bật) SAU hậu kỳ để chữ luôn sắc, không bị tia nắng/hạt phim làm bẩn."""
    H, W = anh.shape[:2]
    b = np.empty((H, W, 4), np.uint8); b[:, :, :3] = anh; b[:, :, 3] = 255
    s = cairo.ImageSurface.create_for_data(memoryview(b.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    ve(cairo.Context(s)); s.flush()
    return np.ascontiguousarray(b[:, :, :3])


# ---------------------------------------------------------------- màu cuối + bong bóng thoại (Tập 9, Xưởng 23/12)
_TOI_GOC = {}


def cham(img, tam=(0.5, 0.52)):
    """Chấm màu cuối: kéo đen nhẹ, tối góc quanh tam (tỉ lệ khung) – Sổ tay bài 38. Gọi SAU hau_ky, TRƯỚC ve_chu_len; ảnh 1080×1920."""
    if tam not in _TOI_GOC:
        yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32); d = ((xx / 1080 - tam[0]) / 0.72) ** 2 + ((yy / 1920 - tam[1]) / 0.70) ** 2
        v = np.clip(1.03 - 0.30 * d ** 1.4, 0.55, 1.03); _TOI_GOC[tam] = np.dstack([v * 0.99, v, v * 1.01])
    x = np.arange(256, dtype=np.float32) / 255; lut = np.clip((x - 0.035) * 1.05 + 0.055 * np.sin(2 * np.pi * (x - 0.5)) * 0.5, 0, 1) * 255
    return np.clip(cv2.LUT(img, lut.astype(np.float32)) * _TOI_GOC[tam], 0, 255).astype(np.uint8)


def thoai(c, text, x, y, dx, dy, size=52):
    """Bong bóng thoại tâm (x, y), đuôi cong gọn chỉ vào người nói (dx, dy) – toạ độ KHUNG. Tự ghi hộp chữ cho kiểm duyệt.
    Gọi trong hàm vẽ chữ, bọc bằng 'if a < T < b:' để kiem_duyet --tap đọc được mốc."""
    from core import rrect, ghi_hop_chu
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(size); ls = text.split('\n'); lh = size * 1.27
    w = max(c.text_extents(l)[4] for l in ls) + 72; h = lh * len(ls) + 42
    ax = max(x - w / 2 + 70, min(x + w / 2 - 70, dx)); hy = y + h / 2 - 4; L = min(1.0, 150 / max(1.0, math.hypot(dx - ax, dy - hy)))
    tx, ty = ax + (dx - ax) * L, hy + (dy - hy) * L
    def duoi():
        c.move_to(ax - 26, hy); c.curve_to(ax - 14, hy + 30, tx - 6, ty - 20, tx, ty); c.curve_to(tx + 4, ty - 26, ax + 22, hy + 26, ax + 28, hy)
    duoi(); c.set_source_rgba(0.42, 0.2, 0.06, 1); c.set_line_width(10); c.set_line_join(1); c.stroke()
    rrect(c, x - w / 2, y - h / 2, w, h, 36); c.set_source_rgba(1, 0.99, 0.95, 1); c.fill_preserve(); c.set_source_rgba(0.42, 0.2, 0.06, 1); c.set_line_width(5); c.stroke()
    duoi(); c.close_path(); c.set_source_rgba(1, 0.99, 0.95, 1); c.fill()
    ghi_hop_chu(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, text, '#4a2f17', '#fffcf2', 'bong_thoai')
    for i, l in enumerate(ls):
        c.move_to(x - c.text_extents(l)[4] / 2, y - h / 2 + 21 + size * 0.98 + i * lh); c.set_source_rgba(0.29, 0.18, 0.09, 1); c.show_text(l); c.new_path()


# ------------------------------------------------------------------ chữ song ngữ Việt – Anh (Tập 10–11, vào kho 24/12)
def _hop_sn(c, vi, en, size):
    c.select_font_face('Montserrat', 0, 1); c.set_font_size(size); ls = vi.split('\n'); w1 = [c.text_extents(l)[4] for l in ls]
    e = size * .56; c.select_font_face('Montserrat', 0, 0); c.set_font_size(e); w2 = c.text_extents(en)[4] if en else 0; lh = size * 1.25
    return ls, w1, e, w2, lh, max(w1 + [w2]) + 76, lh * len(ls) + (e * 1.5 if en else 0) + 40


def _viet_sn(c, ls, w1, en, e, w2, lh, size, h, a=1.0):
    y = -h / 2 + 20
    for l, w in zip(ls, w1):
        y += lh; c.select_font_face('Montserrat', 0, 1); c.set_font_size(size); c.move_to(-w / 2, y - size * .28); c.set_source_rgba(.27, .13, .09, a); c.show_text(l)
    if en:
        c.select_font_face('Montserrat', 0, 0); c.set_font_size(e); c.move_to(-w2 / 2, y + e * 1.05); c.set_source_rgba(.45, .27, .45, a); c.show_text(en)
    c.new_path()


def phu_de(c, vi, en, T, t0, t1, y=400, size=58):
    """Hộp lời kể tiếng Việt, phụ đề tiếng Anh nhỏ bên dưới; hiện từ giây t0 đến t1, tự ghi hộp chữ cho kiểm duyệt. Gọi trong hàm vẽ chữ."""
    from core import rrect, rgb, ease, ghi_hop_chu
    from fx import back
    if not t0 <= T <= t1 + .2:
        return
    s = max(.02, back((T - t0) / .28, 1.7)); a = 1 - ease((T - t1) / .2); ls, w1, e, w2, lh, w, h = _hop_sn(c, vi, en, size)
    c.save(); c.translate(510, y); c.scale(s, s); c.rotate(-.012)
    rrect(c, -w / 2 + 6, -h / 2 + 10, w, h, 34); c.set_source_rgba(.08, .02, .15, .35 * a); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, 34); c.set_source_rgba(1, .985, .94, .97 * a); c.fill_preserve(); c.set_source_rgba(*rgb('#ff8a3c', a)); c.set_line_width(6); c.stroke()
    if T - t0 > .28 and a > .5:
        ghi_hop_chu(c, -w / 2, -h / 2, w / 2, h / 2, vi, '#45211a', '#fffbf0', 'caption_pop')
    _viet_sn(c, ls, w1, en, e, w2, lh, size, h, a); c.restore()


def thoai_sn(c, vi, en, x, y, dx, dy, T, t0, t1, size=54):
    """Bong bóng thoại song ngữ tâm (x, y), đuôi chỉ vào người nói (dx, dy) – toạ độ KHUNG (đổi từ toạ độ cảnh bằng boi_canh.proj)."""
    from core import rrect, ghi_hop_chu
    from fx import back
    if not t0 <= T <= t1:
        return
    s = max(.02, back((T - t0) / .22, 1.6)); ls, w1, e, w2, lh, w, h = _hop_sn(c, vi, en, size); c.save(); c.translate(x, y); c.scale(s, s)
    dx, dy = dx - x, dy - y; ax = max(-w / 2 + 70, min(w / 2 - 70, dx)); hy = h / 2 - 4; L = min(1.0, 120 / max(1.0, math.hypot(dx - ax, dy - hy)))
    tx, ty = ax + (dx - ax) * L, hy + (dy - hy) * L

    def duoi():
        c.move_to(ax - 26, hy); c.curve_to(ax - 14, hy + 26, tx - 6, ty - 16, tx, ty); c.curve_to(tx + 4, ty - 22, ax + 22, hy + 22, ax + 28, hy)
    duoi(); c.set_source_rgba(.35, .12, .25, 1); c.set_line_width(10); c.set_line_join(1); c.stroke()
    rrect(c, -w / 2, -h / 2, w, h, 34); c.set_source_rgba(1, .99, .95, 1); c.fill_preserve(); c.set_source_rgba(.35, .12, .25, 1); c.set_line_width(5); c.stroke()
    duoi(); c.close_path(); c.set_source_rgba(1, .99, .95, 1); c.fill()
    if T - t0 > .22:
        ghi_hop_chu(c, -w / 2, -h / 2, w / 2, h / 2, vi, '#45211a', '#fffbf0', 'bong_thoai')
    _viet_sn(c, ls, w1, en, e, w2, lh, size, h); c.restore()


def the_buoc(c, b, buoc, y=330, size=56, nen='#3a2358'):
    """Bốn thẻ bước nhảy song ngữ, thẻ đúng phách phóng to: buoc = [('CHÈO', 'ROW', '#d6247f'), …4 thẻ]; b: số phách từ lúc vào điệu (âm = chưa sáng thẻ nào)."""
    from core import rrect, rgb, ghi_hop_chu
    hien = int(b % 4) if b >= 0 else -1
    for i in [q for q in range(4) if q != hien] + ([hien] if hien >= 0 else []):
        vi, en, m = buoc[i]; on = i == hien; s = 1 + (.12 + .12 * math.exp(-(b % 1) * 5)) * on
        c.save(); c.translate(160 + i * 215, y); c.scale(s, s); rrect(c, -95, -62, 190, 124, 28)
        c.set_source_rgba(*rgb(m if on else nen)[:3], 1 if on else .85); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1 if on else .5); c.set_line_width(6 if on else 3.5); c.stroke()
        c.select_font_face('Montserrat', 0, 1); c.set_source_rgba(1, 1, 1, 1 if on else .85)
        c.set_font_size(size); w = c.text_extents(vi)[4]; c.move_to(-w / 2, 8); c.show_text(vi)
        c.set_font_size(26); w = c.text_extents(en)[4]; c.move_to(-w / 2, 46); c.show_text(en); c.new_path()
        ghi_hop_chu(c, -95, -62, 95, 62, vi, '#ffffff', m if on else nen, 'the_buoc'); c.restore()
