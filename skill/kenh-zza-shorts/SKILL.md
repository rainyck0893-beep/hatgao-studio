---
name: "kenh-zza-shorts"
description: "Sản xuất và vận hành kênh YouTube Shorts hoạt hình @Zza-u6z của Minh (series Hạt Gạo). Dùng khi làm tập video hằng ngày, đánh giá tuần, hoặc khi Minh nhắc đến kênh, Hạt Gạo, video Shorts."
---

# Kênh YouTube Shorts @Zza-u6z – Hạt Gạo & Những Người Bạn

Minh (Nguyễn Minh Phụng) giao kênh cho Claude: Claude lên chiến lược, làm video mỗi ngày và cập nhật kênh. Mọi chữ gửi Minh và chữ trong video viết **tiếng Việt có dấu đầy đủ**, ngắn gọn, dễ đọc trên điện thoại.

**Kênh chỉ làm trên điện thoại của Minh, không liên kết máy tính.**
- Không dùng Claude in Chrome, trình duyệt hay máy tính của Minh.
- Minh tự đăng video từ app YouTube trên điện thoại.
- Số liệu kênh chỉ có từ ảnh chụp màn hình app YouTube Studio do Minh gửi.

## 0. Đội ngũ – 3 vai

**Nhật ký kênh** (Claude Sheet, trí nhớ chung giữa các lần chạy): https://claude.ai/artifact/N89KPpsPmT7ExQ2is4N8JH
- Sheet "Nhật ký tập": Tập, Ngày, Tên tập, Trụ cột, Trạng thái, Kiểm duyệt, Tiêu đề đăng, Giờ đăng, Lượt xem 48h, Tỉ lệ xem (%), Đăng ký mới, Bài học của quản lý kênh.
- Sheet "Đánh giá tuần".
- Đọc và ghi bằng các tool Claude Docs: gọi `guide` với `topic.sheets` trước, tìm node bằng `read` project. Chỉ thêm hoặc cập nhật dòng liên quan. Không xoá dữ liệu cũ.

**1. Quản lý kênh (vai quyết định thành bại).** Mỗi ngày làm 2 việc, mở đầu và kết thúc mỗi lần chạy:
- *Họp đầu ngày:*
  - Đọc Nhật ký kênh: tập hôm nay theo cột Ngày, các bài học gần nhất, số liệu Minh đã gửi.
  - Quyết định giữ tập theo kế hoạch hay đổi (trụ cột đang thắng, dịp lễ, xu hướng).
  - Viết "đơn đặt hàng" cho tổ sản xuất: câu móc câu, cảm xúc chủ đạo, độ dài, điểm cần tránh rút ra từ bài học cũ.
- *Đóng gói sau khi có video:*
  - Viết 2 phương án tiêu đề rồi chọn 1, viết mô tả và hashtag.
  - Chọn giờ đăng đề xuất và giây làm ảnh bìa.
  - Ghi dòng của tập vào Nhật ký kênh (Trạng thái "Đã làm", kết quả Kiểm duyệt, Tiêu đề đăng) và một bài học ngắn nếu có.
- *Khi Minh gửi ảnh chụp số liệu:* đọc ảnh, ghi số vào đúng dòng tập trong Nhật ký kênh, rút bài học.

**2. Tổ sản xuất** gồm kịch bản, dựng hình, âm thanh. Đây là các bước nối tiếp trong cùng agent chính, làm theo mục 3, đúng đơn đặt hàng của Quản lý kênh.

**3. Kiểm duyệt (agent độc lập).**
- Sau khi render, gọi Agent tool (general-purpose) với: đường dẫn 6 khung hình cắt từ video, kịch bản và chữ trên màn hình, tiêu đề dự kiến. Agent này chưa thấy quá trình làm.
- Khi gửi khung hình cho agent, gửi kèm ảnh cắt ở độ phân giải gốc cho các chữ bật (khung thu nhỏ dễ làm nhìn nhầm màu).
- Agent chấm theo danh sách kiểm tra:
  - Lỗi chính tả, dấu tiếng Việt.
  - Chữ bị che hoặc nằm ngoài vùng an toàn.
  - Nhân vật Hạt Gạo có đúng thiết kế không.
  - Câu chuyện có dễ hiểu khi tắt tiếng không.
  - Giây đầu có đủ móc người xem không.
  - Có yếu tố bản quyền hoặc nội dung không phù hợp không.
  - Đạt chuẩn "sinh động – vui vẻ" chưa.
- Kết quả trả về: "Đạt" hoặc "Sửa lại" kèm danh sách lỗi cụ thể.
- Nếu "Sửa lại": sửa, render lại, kiểm duyệt lại. Tối đa 2 vòng. Vòng 2 vẫn chưa đạt thì gửi Minh kèm ghi chú lỗi còn lại.

## 1. Chiến lược kênh

**Định vị:** hoạt hình màu nước dễ thương mang chất Việt (miền Tây, đồ ăn, phong tục). Nhân vật chính là **Hạt Gạo** đội nón lá. Video không lời thoại, kể bằng chữ trên màn hình và nhạc ngũ cung tự soạn, nên người không nghe tiếng vẫn hiểu.

**Vì sao chọn hướng này:**
- Nhân vật riêng (OC) làm thành series giúp người xem nhận ra kênh và quay lại.
- Định dạng "hành trình từ A đến B" có kết thúc rõ ràng, nên người xem dễ xem hết video.
- Nhân vật và nhạc đều tự sáng tạo, không vướng bản quyền.

**Lịch dự phòng 1 ngày:** cột Ngày trong Nhật ký kênh là ngày đăng. Mỗi lần chạy làm tập "Kế hoạch" có Ngày sớm nhất (thường là ngày mai). Không làm lại tập đã "Đã làm" hoặc "Đã đăng".

**Ba trụ cột** (xoay vòng H–B–M, chi tiết trong `plan.md` và Nhật ký kênh):
- **H – Hành trình** (khoảng 50%)
- **B – Bạn bè** (khoảng 35%)
- **M – Mùa lễ** (khoảng 15%)

**Định dạng mỗi video:**
- Dài 25–40 giây, khung 1080×1920, 30 fps, gồm 5–7 cảnh.
- Giây đầu tiên phải có cảnh đẹp và chữ móc câu. Cảnh cuối có câu chốt và có thể quay vòng về cảnh đầu.
- Chữ đặt trong vùng an toàn của Shorts: tránh 330 px dưới cùng và 140 px bên phải (bị nút YouTube che). Hộp chữ để ở y ≈ 400–520 hoặc 1350–1700.
- Không để hộp chữ hay nhân vật che mặt nhân vật khác.

**Chuẩn "sinh động – vui vẻ" (Minh yêu cầu, áp dụng từ tập 2, bắt buộc mọi tập):**
- Nhịp nhanh: mỗi cảnh 4–6 giây, tổng 28–35 giây. Mỗi cảnh có ít nhất một "khoảnh khắc bật": chữ bật kiểu truyện tranh, zoom đập hoặc rung máy.
- Nhân vật không bao giờ đứng yên: nhảy tưng có bẹp/giãn (`hop`, `squash_from_hop`), xoay, vẫy, đổi biểu cảm (`mouth='o'|'wide'|'yawn'|'wavy'`, `brows`, `star=True`).
- Dùng bộ hiệu ứng `engine/fx.py`: `Cam` + `punch` + `shake_at` (máy quay), `pop_text` (chữ bật, nên dùng chữ trắng viền nâu đậm `#6b3410` trên nền nổ), `caption_pop` (caption nảy, có thể ngắt dòng bằng `\n`), `confetti`, `speed_lines`, `trail`, `dust`, `zzz`, `sweat`, `back`/`elastic`.
- Âm thanh: trong file tập đặt `MOOD = 'vui'` (nhạc nhanh có trống gõ) và `SFX = [(giây, 'tên'), ...]` khớp từng khoảnh khắc. Âm có sẵn trong `engine/sfx.py`: pop, boing, whoosh, click, crack, plink, clink, ding, fanfare, sizzle, snore, slide, thud, cheer.
- Caption câu chuyện phải hiện suốt cảnh. Chữ bật không được che mặt nhân vật hoặc caption.
- Kết video bằng một câu hỏi để khán giả bình luận, kèm "Theo dõi để xem tập sau!".
- Mẫu đầy đủ của chuẩn này: `engine/ep02_caphe.py`.

**Tiêu đề và mô tả:**
- Tiêu đề: `<câu móc câu ngắn> | Hạt Gạo #<số tập> 🍚`, tối đa 70 ký tự.
- Mô tả: 1–2 câu kể chuyện, một dòng "Theo dõi để xem Hạt Gạo phiêu lưu mỗi ngày!".
- Hashtag: `#Shorts #hoathinh #hatgao` cộng thêm 2–3 tag theo chủ đề.

**Lịch đăng:** mỗi ngày 1 video. Giờ đăng gợi ý: 18:00–20:00 (giả định ban đầu, điều chỉnh theo số liệu khi họp tuần).

**Mục tiêu tháng đầu** (mục tiêu nội bộ, không phải cam kết): đăng đủ 30 tập; tìm ra trụ cột có tỉ lệ xem hết cao nhất để tăng tỉ trọng.

## 2. Nhân vật (giữ nhất quán)

- **Hạt Gạo:** dùng hàm `grain()` trong `engine/core.py`. Thân bầu dục trắng ngọc viền nâu, mắt to long lanh, má hồng, đội nón lá vàng rơm, tay chân que. Tham số: `eyes` (1 mở, 0.1 ngủ, -1 cười híp), `smile` (>0.8 là há miệng cười), `wave`, `arm_up`, `legs_sit`, `look`, `squash`, `rot`.
- **Hạt Nếp** (từ tập 1): dùng hàm `nep()` trong `engine/ep01_hatnep.py` (`from ep01_hatnep import nep`). Thân tròn trắng ngà, khăn rằn ca rô đen trắng quấn đầu, nút khăn bên phải. Tính cách: dính người, thân thiện. Cùng file có sẵn đạo cụ: `strands()` (sợi nếp kéo giãn), `banh_tet()`, `heart()`, `qmark()`, `drop()`, nền bếp `kitchen_bg`.
- **Hạt Cà Phê** (từ tập 2): hàm `caphe()` trong `engine/ep02_caphe.py`. Mầm lá xanh trên đầu là dấu nhận diện, mắt lim dim (tính hay buồn ngủ). `stage='cherry'` là quả chín đỏ tròn, `stage='bean'` là hạt với `roast` từ 0 (xanh nhạt) đến 1 (nâu rang). Có thể đeo kính râm (`shades=True`). Cùng file có đạo cụ: `gui()` (gùi Tây Nguyên), `phin()`, `glass_back()`, `sun_face()`, `leaf()`, `bean_small()`, nền `hill_bg`, `yard_bg`, `roast_bg`, `cafe_bg`.
- Bạn mới (Giọt Mưa…): viết hàm vẽ theo cùng phong cách: thân tròn, mắt to, má hồng, viền nâu `#6e5238`, mỗi nhân vật một phụ kiện nhận diện. Khi đã tạo, giữ nguyên thiết kế cho các tập sau (ghi mô tả vào cột Bài học của Nhật ký kênh).
- Tuyệt đối không dùng nhân vật, linh vật, logo có bản quyền, người nổi tiếng hay nhạc của người khác.

## 3. Quy trình làm một tập (hằng ngày)

0. **Quản lý kênh – họp đầu ngày** (xem mục 0).
1. **Xác định tập:** tập có Trạng thái "Kế hoạch" với Ngày sớm nhất trong Nhật ký kênh (giờ Việt Nam), theo lịch dự phòng 1 ngày. Nếu sheet không có dòng hôm nay, số tập = số ngày kể từ 16/12/2026, lấy trong `plan.md`. Nếu vượt danh sách, tự nghĩ tập mới theo trụ cột và không trùng tập cũ.
2. **Chuẩn bị:** `pip install cairocffi opencv-python-headless --break-system-packages`. Chép thư mục `engine/` vào thư mục làm việc.
3. **Viết file tập** `epNN_<ten>.py` trong cùng thư mục engine, theo mẫu `ep01_hatgao_phieuluu.py`:
   - `from core import *`
   - Có thể import đạo cụ từ tập mẫu: `draw_bowl`, `draw_bowl_front`, `draw_rice_heap`, `draw_girl`, `draw_hands`, `steam`, `boat`, `basket_back`, `basket_front`, các nền `s1_land`…
   - Mỗi cảnh là hàm `scene(c, t, dur)`. Nền tĩnh vẽ một lần bằng `make_bg()` rồi lưu cache. Phần chuyển động vẽ mỗi khung. Dùng `caption()`, `title_text()`, `dip()` để chuyển cảnh.
   - Cuối file khai báo `SCENES = [(scene1, giây), ...]`, `MOOD = 'vui'` và `SFX = [...]` (xem chuẩn sinh động ở mục 1).
   - `from fx import *` để dùng bộ hiệu ứng.
4. **Kiểm tra trước khi render:** vẽ thử 1 khung ở giữa mỗi cảnh bằng `frame(fn, t, d)`, ghép thành một ảnh và xem bằng Read. Sửa lỗi bố cục, chữ bị che, nhân vật lệch.
5. **Render:** `python3 make.py epNN_<ten> /home/claude/out/HatGao_TapNN.mp4 --seed NN` (bản 1080p, không cần cờ `--small`). Thời gian render khoảng 1 phút.
6. **Kiểm duyệt tự động (bắt buộc):** đứng trong thư mục engine như khi chạy `make.py`, chạy `python3 kiem_duyet_tu_dong.py /home/claude/out/HatGao_TapNN.mp4 --ra /home/claude/out/TapNN_kiem_duyet` (khoảng 7 giây). Mục có điểm dưới 4 thì sửa trước khi gửi agent Kiểm duyệt (xem mục 3b). Hai mục chữ chỉ là cảnh báo: xem `bang_khung.png` bằng Read để xác nhận, cắt thêm ảnh độ phân giải gốc cho chữ bật.
7. **Kiểm duyệt độc lập** bằng agent riêng (xem mục 0, vai 3). Chỉ gửi Minh khi đạt hoặc đã hết 2 vòng sửa.
8. **Quản lý kênh – đóng gói** và ghi Nhật ký kênh (xem mục 0, vai 1).
9. **Gửi Minh:**
   - SendUserFile: file 1080p.
   - SendUserMessage: tên tập; tiêu đề, mô tả, hashtag (mỗi phần tách riêng để Minh dễ chép); giờ đăng đề xuất; kết quả kiểm duyệt; ghi chú nhân vật mới (nếu có).
   - Kèm cách đăng nhanh: tải file → mở app YouTube → nút + → Tạo video ngắn → chọn file → dán tiêu đề, mô tả.
   - Cuối tin nhắn, nhờ Minh nếu tiện: trả lời "đã đăng" sau khi đăng; gửi ảnh chụp số liệu video hôm qua trong app YouTube Studio (lượt xem, tỉ lệ xem/vuốt qua).
10. Khi Minh trả lời: cập nhật Trạng thái "Đã đăng", Giờ đăng và số liệu vào Nhật ký kênh.

## 3b. Kiểm duyệt tự động (ĐX04) – `engine/kiem_duyet_tu_dong.py`

Chạy trên mọi video thành phẩm TRƯỚC khi gửi agent Kiểm duyệt (Cổng 3). Gửi kèm `bao_cao.md` và `bang_khung.png` cho agent.

```bash
cd <thư mục engine>        # cùng chỗ chạy make.py
python3 kiem_duyet_tu_dong.py /home/claude/out/HatGao_Tap03.mp4 --ra /home/claude/out/Tap03_kiem_duyet
# mã thoát 0 = ĐẠT, 1 = CHƯA ĐẠT (chỉ tính các mục đo tự động)
```

Đầu ra trong thư mục `--ra`:
- `bao_cao.md`: điểm 1–5 từng mục kèm số đo, kết luận theo chuẩn Cổng 3 (trung bình ≥ 4, không mục nào < 3).
- `bao_cao.json`: số đo đầy đủ, dùng để ghi Nhật ký tập.
- `bang_khung.png`: khung mỗi 0,5 giây (đổi bằng `--buoc`). Khung vàng là vùng an toàn Shorts. Hộp xanh là vùng công cụ nhận là chữ, hộp đỏ là vùng đó lấn giao diện YouTube.

| Mục | Cách đo | Chuẩn |
|---|---|---|
| Độ to âm thanh | ffmpeg `ebur128=peak=true` | -14 LUFS ±2, đỉnh ≤ -1 dBTP |
| Khoảng lặng | ffmpeg `silencedetect` (-45 dB, ≥ 0,5 s) | không có |
| Đứng hình | % điểm ảnh đổi giữa 2 khung < 0,02% liên tục > 1,5 s | không có (trừ dừng có chủ ý) |
| Chuyển động giây đầu | % điểm ảnh đổi trung bình trong giây đầu | ≥ 0,15% (điểm 5 khi ≥ 1%) |
| Tương phản chữ bật (chỉ cảnh báo) | tìm nét sáng sát nét tối, tỉ lệ WCAG | ≥ 4,5:1 |
| Vùng an toàn (chỉ cảnh báo) | chữ không lấn: trên 8%, dưới 20%, trái 4%, phải 14% | không lấn |

**Sửa độ to (dùng 2 lượt, đừng dùng loudnorm 1 lượt):** loudnorm 1 lượt làm đỉnh vượt 0 dBTP (đã gặp ở Tập 2 ngày 17/12). Cách đúng:

```bash
J=$(ffmpeg -hide_banner -i in.mp4 -af loudnorm=I=-14:TP=-2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
# lấy input_i, input_tp, input_lra, input_thresh, target_offset từ J rồi:
ffmpeg -i in.mp4 -c:v copy -af "loudnorm=I=-14:TP=-2:LRA=11:measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:offset=..:linear=true,aresample=44100" -c:a aac -b:a 192k out.mp4
```

Lưu ý:
- Bộ nhận chữ chưa đủ tin: nó vẫn có thể nhận nhầm mặt nhân vật, khăn ca rô của Hạt Nếp, mép bánh tét là chữ (Kiểm duyệt phát hiện 17/12). Vì vậy Tương phản và Vùng an toàn có điểm "–", chỉ cảnh báo, không tính vào kết luận. Agent Kiểm duyệt xem hộp đỏ trên bảng khung: là chữ thật thì bắt sửa, là nhân vật hay đạo cụ thì bỏ qua. Nếu báo "Không phát hiện chữ", Kiểm duyệt tự xem bảng khung.
- Không dùng ffmpeg `freezedetect`: nó lấy trung bình cả khung nên bỏ sót nhân vật nhỏ đang chuyển động.
- Công cụ đo khách quan, không thay agent Kiểm duyệt: câu chuyện, cảm xúc, đúng thiết kế nhân vật vẫn do agent chấm.
- Kiểm chứng 17/12: Tập 1 → 4,83 ĐẠT; Tập 2 bản đầu → -22 LUFS (lỗi thật, bản đầu đã bỏ sót), sau khi sửa → 4,83 ĐẠT; video mẫu lỗi cố ý (`thu_nghiem/DX04/tao_video_thu.py`) → 2,5 CHƯA ĐẠT.

## 4. Đăng video

- Minh tự đăng từ điện thoại. Claude không đăng, không sửa, không xoá video trên YouTube.
- Mục "Nội dung dành cho trẻ em" khi đăng là cam kết pháp lý của chủ kênh: Minh tự quyết. Nếu Minh hỏi, giải thích ý nghĩa hai lựa chọn, không chọn thay.

## 5. Quản lý kênh – họp tuần (tối Chủ nhật, lịch riêng)

- Đọc toàn bộ Nhật ký kênh của tuần.
- Nhờ Minh: mở app YouTube Studio → Số liệu phân tích → 7 ngày qua, chụp màn hình trang Tổng quan và tab Nội dung, gửi vào phiên. Nếu Nhật ký đã đủ số liệu thì phân tích luôn.
- Phân tích tập và trụ cột tốt nhất, kém nhất, và vì sao. So sánh với tuần trước. Không suy đoán khi chưa đủ số liệu.
- Đề xuất tối đa 3 điều chỉnh cụ thể cho tuần tới. Ghi một dòng vào sheet "Đánh giá tuần" (cột Minh duyệt để "Chờ duyệt").
- Khi Minh đồng ý: cập nhật cột Minh duyệt và các tập kế tiếp trong sheet "Nhật ký tập". Từ đó các lần chạy hằng ngày làm theo sheet thay vì `plan.md`.

## 6. Giới hạn cần nói thật với Minh

- Video do đội tự vẽ bằng code nên nét còn đơn giản; chất lượng nâng dần qua Xưởng công cụ (3D, âm thanh).
- Không có giọng đọc tiếng Việt. Nếu Minh muốn có giọng, Minh dùng chức năng chuyển văn bản thành giọng nói trong CapCut.
- Claude không đọc được số liệu YouTube nếu Minh không gửi ảnh chụp màn hình.