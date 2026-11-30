# Phân tích và thiết kế: đối soát đơn hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `same_orders_v1(ours, carrier)` | `ours: list[str]`, `carrier: list[str]` (danh sách mã đơn của Shopee và đơn vị vận chuyển, không bị thay đổi) | `bool` (`True` nếu hai danh sách có cùng các mã sau chuẩn hóa và cùng số lần xuất hiện, ngược lại `False`) | **Bẫy 1** (khác thứ tự, khác hoa/thường/khoảng trắng): `True`. **Bẫy 2** (cùng mã nhưng khác số lần): `False`. **Bẫy 3** (khác độ dài): `False` ngay từ đầu. **Bẫy 4** (cả hai rỗng `[]`, `[]`): `True`. **Bẫy 5** (50.000 đơn): trả về đúng kết quả nhưng chậm do $O(n^2)$ (vượt 3 giây), không sửa 2 list gốc. |
| `same_orders_v2(ours, carrier)` | `ours: list[str]`, `carrier: list[str]` (không bị thay đổi) | `bool` (`True` nếu khớp hoàn toàn sau chuẩn hóa, ngược lại `False`) | **Bẫy 1**: `True`. **Bẫy 2**: `False`. **Bẫy 3**: `False` ngay từ đầu. **Bẫy 4**: `True`. **Bẫy 5**: `True`/`False` trong dưới 3 giây, không sửa 2 list gốc. |
| `reconcile_message(ours, carrier)` | `ours: list[str]`, `carrier: list[str]` (không bị thay đổi) | `str`: `"Khớp {n} đơn."` nếu khớp; `"Lệch: có mã đơn không khớp."` nếu cùng số đơn nhưng có mã lệch | **Bẫy 1**: `"Khớp 5 đơn."`. **Bẫy 2**: `"Lệch: có mã đơn không khớp."`. **Bẫy 3**: `"Lệch: số đơn khác nhau ({len(ours)} và {len(carrier)})."`. **Bẫy 4**: `"Chưa có đơn để đối soát."`. **Bẫy 5**: Trả về thông báo trong dưới 3 giây, giữ nguyên 2 list gốc. |

## 2. Giải pháp 1

**Ý tưởng:**
Kiểm tra nhanh độ dài hai danh sách (nếu khác nhau trả về `False`, nếu cùng rỗng trả về `True`). Tạo một danh sách mới chứa các mã đã chuẩn hóa của `carrier` kèm mảng đánh dấu `used_flags` để ghi nhận những phần tử đã được ghép cặp. Với từng mã trong `ours` (sau khi chuẩn hóa), duyệt tuần tự danh sách `carrier` đã chuẩn hóa để tìm một phần tử giống hệt và chưa được đánh dấu; nếu tìm thấy thì đánh dấu đã dùng, ngược lại trả về `False`.

**Minh họa trên ví dụ ở mục 1:**
Với `ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]` và `carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]`:
- Chuẩn hóa `carrier` thành `["DH9003", "DH9001", "DH9005", "DH9002", "DH9004"]`, khởi tạo `used = [F, F, F, F, F]`.
- Duyệt `"DH9001"`: tìm thấy ở vị trí `1` -> `used = [F, T, F, F, F]`.
- Duyệt `"DH9002"`: tìm thấy ở vị trí `3` -> `used = [F, T, F, T, F]`.
- Duyệt `"DH9003"`: tìm thấy ở vị trí `0` -> `used = [T, T, F, T, F]`.
- Duyệt `"DH9004"`: tìm thấy ở vị trí `4` -> `used = [T, T, F, T, T]`.
- Duyệt `"DH9005"`: tìm thấy ở vị trí `2` -> `used = [T, T, T, T, T]`.
- Mọi mã đều ghép cặp thành công -> trả về `True`.

**Mã giả:**
```text
HÀM same_orders_v1(ours, carrier):
    NẾU độ_dài(ours) != độ_dài(carrier) THÌ TRẢ VỀ False
    NẾU độ_dài(ours) == 0 THÌ TRẢ VỀ True

    norm_carrier <- [normalize_code(x) với mỗi x trong carrier]
    used <- mảng False có độ dài độ_dài(norm_carrier)

    VỚI MỖI code TRONG ours:
        target <- normalize_code(code)
        found <- False
        VỚI i TỪ 0 ĐẾN độ_dài(norm_carrier) - 1:
            NẾU (KHÔNG used[i]) VÀ (norm_carrier[i] == target) THÌ:
                used[i] <- True
                found <- True
                THOÁT VÒNG LẶP TRONG
        NẾU KHÔNG found THÌ TRẢ VỀ False

    TRẢ VỀ True
```

## 3. Giải pháp 2

**Ý tưởng:**
Kiểm tra độ dài hai danh sách trước (khác độ dài trả về `False`, cùng rỗng trả về `True`). Tạo hai danh sách mới bằng cách chuẩn hóa từng phần tử của `ours` và `carrier`, sau đó sắp xếp cả hai danh sách theo thứ tự tăng dần mà không làm thay đổi dữ liệu gốc. Cuối cùng, duyệt song song từng cặp phần tử ở cùng chỉ số `i`: chỉ cần một cặp khác nhau thì trả về `False`, nếu khớp hết thì trả về `True`.

**Minh họa trên ví dụ ở mục 1:**
Với `ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]` và `carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]`:
- Chuẩn hóa và sắp xếp `ours`: `["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]`.
- Chuẩn hóa `carrier`: `["DH9003", "DH9001", "DH9005", "DH9002", "DH9004"]`, sau khi sắp xếp thành `["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]`.
- So sánh từng vị trí `i = 0..4`: tất cả đều bằng nhau -> trả về `True`.

**Mã giả:**
```text
HÀM same_orders_v2(ours, carrier):
    NẾU độ_dài(ours) != độ_dài(carrier) THÌ TRẢ VỀ False
    NẾU độ_dài(ours) == 0 THÌ TRẢ VỀ True

    sorted_ours <- sắp_xếp([normalize_code(x) với mỗi x trong ours])
    sorted_carrier <- sắp_xếp([normalize_code(x) với mỗi x trong carrier])

    VỚI i TỪ 0 ĐẾN độ_dài(sorted_ours) - 1:
        NẾU sorted_ours[i] != sorted_carrier[i] THÌ TRẢ VỀ False

    TRẢ VỀ True
```

## 4. Đo thời gian bằng timeit

Đo trên trường hợp xấu nhất (hai danh sách khớp nhau hoàn toàn, độ dài `n`, danh sách `carrier` đảo ngược thứ tự so với `ours`), lấy trung bình 5 lần chạy mỗi kích thước:

| n | Giải pháp 1 (giây) | Giải pháp 2 (giây) |
|---|---|---|
| 1.000 | 0.018979 | 0.000234 |
| 2.000 | 0.076604 | 0.000445 |
| 4.000 | 0.303403 | 0.000955 |

Phiên bản Python và máy đo: Python 3.14.5, Windows 11 (x64), CPU AMD64 Family 25 Model 68 Stepping 1, AuthenticAMD.

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | $O(n^2)$ | $O(n \log n)$ |
| Bộ nhớ phụ (Big-O) | $O(n)$ | $O(n)$ |
| Kết quả đo | 0.019s (1k), 0.077s (2k), 0.303s (4k) — tăng ~4 lần khi `n` tăng gấp đôi | 0.00023s (1k), 0.00045s (2k), 0.00096s (4k) — tăng gần tuyến tính |
| Dễ đọc, dễ bảo trì | Trung bình (hai vòng lặp lồng nhau và mảng cờ đánh dấu) | Cao (ngắn gọn, rõ ràng: chuẩn hóa -> sắp xếp -> so sánh) |
| Phù hợp với bối cảnh | Không phù hợp: với 50.000 đơn, thời gian ước tính ~47 giây, vượt xa giới hạn 3 giây | Rất phù hợp: xử lý 50.000 đơn trong vài chục mili-giây, dưới xa ngưỡng 3 giây |

**Giải pháp được chọn và lý do:**
Chọn **Giải pháp 2 (`same_orders_v2`)** cho `reconcile_message`. Dựa trên bảng so sánh, cả hai giải pháp đều dùng $O(n)$ bộ nhớ phụ và không làm biến đổi hai danh sách gốc, nhưng Giải pháp 2 có độ phức tạp thời gian $O(n \log n)$ thay vì $O(n^2)$. Kết quả đo thực tế tại $n = 4.000$ cho thấy Giải pháp 2 nhanh hơn Giải pháp 1 hơn 300 lần (`0.000955s` so với `0.303403s`), nhờ đó dễ dàng đáp ứng yêu cầu đối soát 50.000 đơn mỗi bên dưới 3 giây vào cuối ngày sale, đồng thời mã nguồn gọn và dễ bảo trì hơn.

## 6. Chạy tay

Chạy tay trên Bẫy 2 với `ours = ["DH9001", "DH9001", "DH9002"]` và `carrier = ["DH9001", "DH9002", "DH9002"]`:

| Bước | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| 1 | Kiểm tra `len(ours) == len(carrier)` (`3 == 3`), không rỗng -> tiếp tục. | Kiểm tra `len(ours) == len(carrier)` (`3 == 3`), không rỗng -> tiếp tục. |
| 2 | Tạo `normalized_carrier = ["DH9001", "DH9002", "DH9002"]` và `used_flags = [False, False, False]`. | Chuẩn hóa và sắp xếp `sorted_ours = ["DH9001", "DH9001", "DH9002"]`. |
| 3 | Xét `ours[0] = "DH9001"`: tìm thấy ở `idx = 0` chưa dùng -> `used_flags = [True, False, False]`. | Chuẩn hóa và sắp xếp `sorted_carrier = ["DH9001", "DH9002", "DH9002"]`. |
| 4 | Xét `ours[1] = "DH9001"`: duyệt `idx = 0` (đã dùng), `idx = 1` (`"DH9002" != "DH9001"`), `idx = 2` (`"DH9002" != "DH9001"`) -> `found = False`. | So sánh `idx = 0`: `sorted_ours[0]` (`"DH9001"`) == `sorted_carrier[0]` (`"DH9001"`) -> khớp, tiếp tục. |
| 5 | Do `found == False`, hàm trả về `False` ngay lập tức. | So sánh `idx = 1`: `sorted_ours[1]` (`"DH9001"`) != `sorted_carrier[1]` (`"DH9002"`) -> hàm trả về `False` ngay lập tức. |
