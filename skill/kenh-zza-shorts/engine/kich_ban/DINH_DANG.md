# Định dạng file kịch bản .kb

Một file văn bản cho một tập. Dòng bắt đầu bằng `#` là ghi chú. Phần đầu là `khóa: giá trị`, rồi một dòng `---`, rồi mỗi dòng là một mốc:

`giây | loại | ai | hình (thấy gì) | chữ | tiếng | nối | thuộc tính`

Mỗi mốc là MỘT thay đổi mà người xem nhận ra: có hành động mới, vật mới, biểu cảm mới, cỡ cảnh mới, hoặc chỉ có chữ mới. Mốc chỉ có chữ thì để trống cột hình. Viết đúng những gì có trên phim, không viết ý định.

## Phần đầu
| Khóa | Ý nghĩa |
|---|---|
| `tap`, `ten`, `dai` | số tập (tập đặc biệt dùng số lẻ, ví dụ 8.5), tên, độ dài giây |
| `muon` | nhân vật chính muốn gì |
| `dang_le`, `nhung` | câu đảo: đáng lẽ…, nhưng… Để trống nếu truyện không có đảo ngược |
| `vat_quen` | vật người lạ nhận ra ngay ở khung 0. Để trống nếu khung 0 không có |
| `la` | điều sai, lạ của vật đó, thấy được khi che hết chữ. Để trống nếu phải đọc chữ mới hiểu |
| `can_tap_truoc` | `khong` nếu người chưa xem tập nào vẫn hiểu khung đầu, `co` nếu không |
| `kieu_moc` | kiểu mở: `chop_truoc_tua_lai`, `mo_thang`, `gioi_thieu` |
| `kieu_dinh` | cú đỉnh thuộc loại: `ket` (mắc kẹt), `bay`, `no`, `nga`, `bien_hinh`, `bi_phat_hien`, `vo_sap`, `nuot`… |
| `kieu_chot` | kiểu câu chốt: `ai_ngo` (muốn X, ai ngờ Y), `bai_hoc`, `hau_qua`, `choi_chu`, `kien_thuc`… |
| `moi_ve` | những thứ kho chưa có, phải vẽ mới, cách nhau bằng dấu phẩy, dấu phẩy trong ngoặc không tính |
| `noi_truoc`, `noi_sau` | nối tập trước, gợi tập sau |
| `giong_thu` | câu thu sẵn thật sự phát trong tập, theo thứ tự, bỏ chữ `cm_`: `a_a_a, ua`. Không ghi thì lệnh `loi_thoai` gom chữ `cm_…` ở cột tiếng |

## Loại mốc
`MOC` móc khung đầu · `TUA` chữ tua lại · `MUON` nhân vật chính nói hoặc tỏ rõ ý muốn · `NHUNG` trở ngại · `CAI` cho thấy một chi tiết sẽ dùng sau · `THU1` `THU2` `THU3` lúc bắt đầu từng lần thử · `DINH` cú lớn nhất · `LAT` lúc sự thật hoặc kết quả ngược lộ ra · `HAU` hậu quả · `PHAN` phản ứng trên mặt · `LANG` nhịp lặng · `CHOT` câu chốt · `DUOI` cú cười thêm sau câu chốt · `HOI` câu hỏi cho khán giả · `VONG` việc dẫn về khung đầu · `CANH` đổi cảnh, đổi thời gian

## Cột nối
Mốc này nối với mốc TRƯỚC bằng `VÌ VẬY` (mốc trước gây ra nó), `NHƯNG` (nó cản mốc trước) hoặc `RỒI` (chỉ xảy ra tiếp theo). Để trống ở `MOC`, `TUA`, `HOI`.

## Thuộc tính (cách nhau bằng dấu `;`)
- `may=can|trung|toan`: cỡ cảnh. Cận là mặt chiếm từ 35% bề cao khung, trung là nhân vật chiếm 20–35%, toàn là dưới 20%.
- `muc=1..5`: độ lớn của cú hình thể. 1 chạm nhẹ, 2 ngã hoặc bật ra, 3 văng, bẹp hoặc biến dạng rõ, 4 cả cảnh rung hoặc đổ, 5 lớn nhất phim, thay đổi cả bối cảnh. Chỉ ghi khi có va chạm hoặc biến dạng thấy được.
- `cach=…`: cách làm ở mỗi lần thử, 1–4 tiếng.
- `tu_gay=1`: do chính việc làm của nhân vật chính gây ra.
- `khong_chu=1`: che hết chữ vẫn hiểu mốc này.
- `cai=tên`, `tra=tên`: chi tiết được cho thấy trước, và lúc nó được dùng.
- `phan=1`: mặt người chịu trận thấy rõ ngay trong mốc này.
- `den=giây`: lúc chữ tắt.
- `en=…`: phụ đề tiếng Anh, chữ nhỏ dưới câu Việt.
- `co_y=…`: cố ý lặp câu hoặc khuôn câu, ghi lý do (lệnh `loi_thoai` hạ từ phải đổi xuống nên xem; tối đa một chỗ mỗi tập).
- `co_che=…` (cách nhau bằng dấu phẩy), kiểu gây cười:
  `hieu_lam` hiểu lầm vật hoặc người · `phan_tac_dung` càng làm càng hỏng đúng thứ muốn tránh · `vat_phan_chu` đồ vật chống lại · `biet_truoc` khán giả thấy trước, nhân vật chưa thấy · `lat_vai` đổi vai · `bien_dang` thân hoặc vật méo, phình, dài ra · `may_moc` cứ làm tiếp dù tình hình đã đổi · `dung_nham` dùng vật vào việc khác · `kich_co` to nhỏ trái ngược · `choi_chu` chơi chữ · `goi_lai` nhắc lại trò đã thấy · `mat_tinh_bo` mặt tỉnh bơ giữa chuyện lớn · `nga_va` ngã, đụng, bẹp
