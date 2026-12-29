# Phân tích và thiết kế: cước taxi Vinasun

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Trường hợp lỗi / bẫy |
|---|---|---|---|
| 1. Xem bảng cước | Không nhập thêm; dùng loại xe đang chọn (str) | In 4 bậc và đơn giá tương ứng với xe 4 hoặc 7 chỗ | Không có dữ liệu nhập để sai; bảng luôn lấy từ `RATES` |
| 2. Chọn loại xe | Mã xe (str): `4` hoặc `7` | Cập nhật loại xe; in `Đang tính cho xe 4 chỗ` hoặc `Đang tính cho xe 7 chỗ` | Mã khác 4/7: `Lỗi: Loại xe phải là 4 hoặc 7`; giữ nguyên xe cũ |
| 3. Tính một chuyến | Quãng đường (str), ví dụ `12.5` | In `12.5 km | bậc 3 | 188.200đ` (xe 4 chỗ) | `0`, `1000`, `12.55`, `1,5`, `5.`, chữ hoặc chuỗi rỗng: `Lỗi: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân` |
| 4. Tính nhiều chuyến | Một str gồm các số km phân cách bằng dấu chấm phẩy, ví dụ `12.5; 0.8; 31` | In từng chuyến và `Tổng 3 chuyến: ...` | Bỏ qua mục rỗng; không có mục: `Lỗi: Chưa nhập chuyến nào`. Nếu một mục sai: `Lỗi: Chuyến thứ k: ...`, không in chuyến nào và không in tổng |
| 5. Thoát | Không nhập thêm | In `Tạm biệt!` và kết thúc | Không có |

## 2. Luồng chương trình và menu phụ

1. Khởi tạo loại xe đang chọn là `"4"`.
2. In menu chính theo loại xe hiện tại, sau đó nhận lựa chọn.
3. Lựa chọn 1: in bảng cước từ `RATES[car]`.
4. Lựa chọn 2: nhận mã xe ở menu phụ; kiểm tra bằng `check_car`. Chỉ cập nhật xe khi hợp lệ.
5. Lựa chọn 3: đọc km bằng `parse_km`, tìm bậc bằng `tier_of`, tính cước bằng `fare`, rồi in kết quả.
6. Lựa chọn 4: gọi `many_trips`. Hàm kiểm tra toàn bộ danh sách trước khi trả kết quả. Chỉ khi toàn bộ hợp lệ, menu mới in từng chuyến và tổng tiền.
7. Lựa chọn 5: in lời chào và kết thúc. Lựa chọn khác hoặc dữ liệu sai chỉ in lỗi, sau đó quay lại menu.

Các hàm trong `cuoc_taxi.py` chỉ xử lý dữ liệu và trả kết quả hoặc phát sinh `ValueError`; không gọi `input()` hay `print()`.

## 3. bisect_left hay bisect_right: bảng bậc

`LIMITS = [10, 100, 300]` tương ứng 1.0 km, 10.0 km, 30.0 km (đơn vị lưu là 0,1 km). Quy tắc "đến" nghĩa là đúng ngưỡng vẫn thuộc bậc dưới, do đó dùng `bisect_left`.

| Quãng đường | Giá trị lưu | `bisect_left` (chỉ số / bậc) | `bisect_right` (chỉ số / bậc) | Bậc đúng |
|---:|---:|---:|---:|---:|
| 1.0 km | 10 | 0 / 1 | 1 / 2 | 1 |
| 1.1 km | 11 | 1 / 2 | 1 / 2 | 2 |
| 10.0 km | 100 | 1 / 2 | 2 / 3 | 2 |
| 10.1 km | 101 | 2 / 3 | 2 / 3 | 3 |
| 30.0 km | 300 | 2 / 3 | 3 / 4 | 3 |
| 30.1 km | 301 | 3 / 4 | 3 / 4 | 4 |

`bisect_left` trả vị trí chèn bên trái của ngưỡng bằng giá trị tìm kiếm, vì vậy giá trị đúng 10, 100, 300 vẫn nhận chỉ số bậc dưới. `bisect_right` chèn bên phải và đẩy các giá trị đúng ngưỡng sang bậc trên.

## 4. Cước lũy tiến: giải thuật, chạy tay 12.5 km

Quãng đường được lưu theo đơn vị 0,1 km. Với `tenths = 125`, xe 4 chỗ có đơn giá lần lượt 12.000, 15.800, 13.600 và 11.000 đồng/km.

| Bậc | Phần quãng đường | Phép tính | Thành tiền |
|---|---:|---:|---:|
| 1 | 1.0 km | 1.0 × 12.000 | 12.000đ |
| 2 | 9.0 km | 9.0 × 15.800 | 142.200đ |
| 3 | 2.5 km | 2.5 × 13.600 | 34.000đ |
| 4 | 0 km | 0 × 11.000 | 0đ |
| Tổng | 12.5 km | 12.000 + 142.200 + 34.000 | 188.200đ |

Trong chương trình, mỗi phần quãng đường được biểu diễn bằng số nguyên phần mười km. Công thức mỗi bậc là `(số đơn vị 0,1 km trong bậc × đơn giá) / 10`. Ví dụ bậc 3 có 25 đơn vị, nên `25 × 13.600 / 10 = 34.000` đồng.

Dùng số nguyên theo đơn vị 0,1 km giúp tránh sai số biểu diễn số thực (ví dụ các số thập phân như 0.1 không phải lúc nào cũng biểu diễn chính xác trong hệ nhị phân). Việc kiểm tra giới hạn và cộng/trừ quãng đường cũng chính xác, nhất quán.

## 5. Thêm bậc mới; Big-O

Khi thêm bậc, chỉ cần bổ sung ngưỡng vào `LIMITS` theo thứ tự tăng dần và bổ sung đơn giá tương ứng vào từng danh sách trong `RATES`. Hàm `tier_of` và thuật toán tính cước dùng dữ liệu bảng nên không phải viết thêm nhánh điều kiện cho bậc mới. Nếu thay đổi cách hiển thị bảng, phần in bảng vẫn dựa trên độ dài danh sách ngưỡng và đơn giá.

Với `if ... elif`, mỗi lần thêm bậc thường phải sửa chuỗi điều kiện, dễ bỏ sót hoặc sai dấu so sánh ở ngưỡng. Dùng `bisect_left` giúp tách dữ liệu ngưỡng khỏi logic tra cứu.

Tra bậc bằng tìm kiếm nhị phân có độ phức tạp thời gian `O(log m)`, trong đó `m` là số ngưỡng. Với 3 ngưỡng hiện tại, số phép so sánh rất nhỏ. Tính cước duyệt các bậc nên có độ phức tạp `O(m)`; với bảng cước có số bậc cố định, thao tác tính cước là `O(1)`.
