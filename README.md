# Hạt Gạo Studio

Kho mã nguồn của đội làm kênh YouTube Shorts hoạt hình **@Zza-u6z**, series *Hạt Gạo & Những Người Bạn*. Chủ kênh là Minh (Nguyễn Minh Phụng).

Đội gồm 3 vai, đều do Claude đảm nhận qua các lịch chạy tự động:
- **Quản lý kênh:** dẫn dắt, đề xuất ý tưởng và công cụ.
- **Tổ sản xuất:** kịch bản, dựng hình 2D/3D, âm thanh.
- **Kiểm duyệt:** chấm chất lượng, và là người duy nhất được gộp mã vào `main`.

Mọi thứ tự làm bằng code: Python, cairo, numpy, opencv, ffmpeg, Blender `bpy`. Không dùng công cụ AI tạo hình hoặc video bên ngoài.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `skill/kenh-zza-shorts/` | Bộ công cụ chính thức: `SKILL.md` (quy trình, chiến lược), `plan.md`, `engine/` (mã vẽ, nhạc, hiệu ứng, các tập) |
| `tests/kiem_tra_nhanh.py` | Kiểm tra nhanh bắt buộc trước khi gộp vào `main` |
| `tests/so_tap_cu.py` | So hình và tiếng mọi tập cũ giữa bản `main` và bản sắp gộp, phải giống hệt |
| `thu_nghiem/` | Mã thử nghiệm của Xưởng công cụ (3D, âm thanh…), chưa phải bộ công cụ chính thức |

## Quy tắc nhánh

1. **`main`** là bản chính thức. Lịch làm video mỗi sáng lấy bộ công cụ từ đây. Không ai đẩy thẳng vào `main`, trừ Kiểm duyệt khi gộp.
2. **`xuong`** là nhánh làm việc của Xưởng công cụ ban đêm. Mọi mã mới, mã sửa đều đẩy lên đây.
3. **Gộp vào `main`** chỉ do vai Kiểm duyệt (agent độc lập) thực hiện, khi đủ cả 3 điều kiện:
   - `python3 tests/kiem_tra_nhanh.py` in `KẾT QUẢ: ĐẠT` (cần `cairocffi`, `opencv-python-headless`, `scipy`).
   - Đã chạy thử công cụ mới trên đoạn video mẫu 3–6 giây, và Kiểm duyệt xem kết quả thấy đạt.
   - `SKILL.md` đã có hướng dẫn dùng công cụ mới.
4. Mỗi lần gộp ghi rõ trong lời commit: mã đề xuất (ĐXnn), công cụ gì, số đo chính (thời gian render, độ to âm thanh…).
5. Hỏng thì quay lại: dùng `git revert` trên `main`, không viết lại lịch sử.

## Quy tắc an toàn

- Các phiên chỉ được đọc và ghi kho **rainyck0893-beep/hatgao-studio**. Không đụng vào kho nào khác của tài khoản.
- Không chạy, cài hay import mã tải từ kho của người khác. Chỉ đọc để học ý tưởng rồi tự viết lại.
- Không lưu mật khẩu, token hay thông tin cá nhân trong kho.
- **Không đưa file giọng của Minh lên kho** (bản thu, bản đã đổi giọng, nhạc có giọng): kho này công khai, Minh chọn giữ giọng lại (23/12/2026). Mã đọc giọng từ thư mục dự án và tự chạy bằng tiếng tổng hợp khi không có.
- Không đưa video thành phẩm lớn vào kho (dùng `.gitignore`). Chỉ lưu mã và ảnh hoặc video mẫu nhỏ dưới 5 MB khi cần.
