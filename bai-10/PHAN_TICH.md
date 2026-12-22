# Phân tích và thiết kế: thứ tự lấy hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `priority_rank` | `label` (`str`) | `int`: `0` (Hỏa tốc), `1` (Nhanh), `2` (Tiêu chuẩn) | Bẫy 1 (`" hỏa tốc "`, `"NHANH"`): vẫn trả `0`, `1`. Bẫy 2 (`"Siêu tốc"`, `""`, không phải `str`): trả `-1`. |
| `time_to_minutes` | `text` (`str`, dạng `"HH:MM"`) | `int`: số phút từ `00:00` (`0` đến `1439`) | Bẫy 2 (`"24:00"`, `"8:05"`, `"07:60"`, `"ab:cd"`, sai kiểu): trả `-1`. |
| `dispatch_order` | `orders` (`list` các tuple `(ma, muc_uu_tien, gio)`) | `list[str]`: các đơn hợp lệ đã xếp dạng `"mã \| nhãn chuẩn \| HH:MM"`, sau đó là các dòng `"Bỏ qua ..."` theo thứ tự nhận | Bẫy 1: chuẩn hóa nhãn khi in. Bẫy 2: đưa đơn sai xuống cuối theo thứ tự nhận (kiểm tra mức ưu tiên trước giờ). Bẫy 3: trùng mức và giờ thì xếp mã tăng dần. Bẫy 4: không sửa `orders`; rỗng trả về `["Không có đơn"]`. Bẫy 5: 5.003 đơn chạy dưới 1 giây. |

## 2. Dữ liệu dùng để so sánh hai đơn

Mỗi đơn hợp lệ được chuyển thành một bộ (tuple) gồm 4 phần tử:
`(rank, minutes, order_id, time_text)`

`rank` (`int`): hạng ưu tiên (`0`, `1`, `2`).
`minutes` (`int`): số phút tính từ `00:00` (`0` đến `1439`).
`order_id` (`str`): mã đơn hàng.
`time_text` (`str`): chuỗi giờ gốc `"HH:MM"` dùng để in ra kết quả.

Vì Python so sánh tuple lần lượt từ trái sang phải, chỉ cần một phép so sánh `a > b` (hoặc `a < b`) là đủ cả 3 quy tắc:
1. So sánh `rank` (nhỏ hơn lên trước: Hỏa tốc < Nhanh < Tiêu chuẩn).
2. Nếu `rank` bằng nhau, so sánh `minutes` (đặt sớm hơn lên trước).
3. Nếu `minutes` bằng nhau, so sánh `order_id` (so sánh chuỗi tăng dần).

Mã giả:
tạo tuple_don = (rank, minutes, order_id, time_text)
nếu don_A > don_B thì don_A phải đứng sau don_B

## 3. Chọn thuật toán

Với dữ liệu Bẫy 5 (n = 5.003, gồm 5.000 đơn đã xếp đúng thứ tự và 3 đơn Hỏa tốc nhỏ nhất ở cuối):

| Thuật toán | Số phép so sánh ước lượng (Bẫy 5) | Nhận xét |
|---|---|---|
| Selection | (5003 x 5002)/2 = (25.025.006/2) = 12.512.503 | Luôn duyệt hết phần còn lại để tìm min, không tận dụng được dữ liệu gần xếp xong. |
| Bubble (có cờ) | ~ 12,5 \text{ triệu} | Không nhanh, vì 3 phần tử nhỏ nhất ở cuối mỗi lượt chỉ nhích sang trái được 1 vị trí, phải lặp ~5.000 lượt nên cờ dừng sớm gần như không kích hoạt. |
| Insertion | 4999 + (5000 + 5001 + 5002) ~ 20.000 | Rất nhanh. 5.000 phần tử đầu chỉ so sánh 1 lần/phần tử; chỉ 3 đơn Hỏa tốc ở cuối phải dịch chuyển lên đầu. |

Lựa chọn: Chọn Insertion Sort vì dữ liệu kho hàng gần như đã đúng thứ tự, giúp thời gian chạy thực tế xấp xỉ O(n) và vượt qua giới hạn dưới 1 giây ở Bẫy 5.

## 4. Giải thuật từng bước và lưu đồ

Các bước của `dispatch_order(orders)`:
B1: Nếu `orders` rỗng, trả về `["Không có đơn"]`.
B2: Tạo hai list mới `valid_orders = []` và `skipped_lines = []` (không sửa `orders`).
B3: Duyệt từng đơn `(order_id, label, time_text)` trong `orders`:
-Gọi `rank = priority_rank(label)`. Nếu `rank == -1`, thêm `"Bỏ qua {order_id}: mức ưu tiên '{label}' không hợp lệ"` vào `skipped_lines`.
-Nếu hợp lệ, gọi `minutes = time_to_minutes(time_text)`. Nếu `minutes == -1`, thêm `"Bỏ qua {order_id}: giờ '{time_text}' không hợp lệ"` vào `skipped_lines`.
-Nếu cả hai đều hợp lệ, thêm `(rank, minutes, order_id, time_text)` vào `valid_orders`.
B4:Sắp xếp `valid_orders` tăng dần bằng Insertion Sort.
B5: Định dạng mỗi đơn trong `valid_orders` thành `"{order_id} | {LABELS[rank]} | {time_text}"`, nối tiếp `skipped_lines` vào cuối rồi trả về.

## 5. Chạy tay kịch bản

Đầu vào hợp lệ: `[LZ1001, LZ1002, LZ1003, LZ1004, LZ1006, LZ0999]`

i=1 (`LZ1002`): `[LZ1002, LZ1001, LZ1003, LZ1004, LZ1006, LZ0999]`
i=2 (`LZ1003`): `[LZ1003, LZ1002, LZ1001, LZ1004, LZ1006, LZ0999]`
i=3 (`LZ1004`): `[LZ1003, LZ1004, LZ1002, LZ1001, LZ1006, LZ0999]`
i=4 (`LZ1006`): `[LZ1003, LZ1006, LZ1004, LZ1002, LZ1001, LZ0999]`
i=5 (`LZ0999`): `[LZ0999, LZ1003, LZ1006, LZ1004, LZ1002, LZ1001]`

Nối thêm 2 dòng bỏ qua: `LZ1005`, `LZ1007`.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Bẫy 1: `" hỏa tốc "`, `"NHANH"` | In `Hỏa tốc`, `Nhanh` | Khớp |
| Bẫy 2: `"Siêu tốc"`, `"24:00"`, `"8:05"`, `"07:60"`, `"ab:cd"` | 5 dòng `Bỏ qua` đúng thứ tự | Khớp |
| Bẫy 3: 3 đơn Hỏa tốc cùng `08:40` (`LZ1006`, `LZ0999`, `LZ1003`) | `LZ0999`, `LZ1003`, `LZ1006` | Khớp |
| Bẫy 4: `orders = []` | `["Không có đơn"]` | Khớp |
| Bẫy 4: kiểm tra `orders` sau khi gọi hàm | `orders` giữ nguyên | Khớp |
| Bẫy 5: 5.000 đơn Tiêu chuẩn + 3 đơn Hỏa tốc cuối | 3 đơn Hỏa tốc lên đầu, < 1 giây | Khớp |

## 7. Độ phức tạp

Thời gian tốt nhất: O(n) (danh sách đã có thứ tự).
Thời gian xấu nhất: O(n^2) (danh sách xếp ngược).
Bộ nhớ phụ: O(n) (tạo list mới, không sửa `orders`).
