# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem thứ tự lên máy bay** | Chọn `"1"` (`str`) | Danh sách hành khách đã xếp trên bản chép theo dạng `<STT>. <mã vé> \| <nhóm> \| ghế <ghế>`. Nếu danh sách rỗng in `Không còn khách chờ`. Danh sách check-in gốc không đổi. | - **Bẫy 1 (Ba khóa xếp):** Nhóm ưu tiên trước (`Hỗ trợ đặc biệt` -> `SkyBoss` -> `Thường`), cùng nhóm hàng lớn trước, cùng hàng chữ ghế `A..F` tăng dần (`31A` trước `31F`).<br>- **Bẫy 5 (Không sửa danh sách gốc):** Xem nhiều lần không làm đổi thứ tự check-in ban đầu. |
| **2. Check-in hành khách** | Mã vé (`str`, dạng `VJ` + 4 chữ số), Nhóm (`str`, không phân biệt hoa/thường), Ghế (`str`, hàng `1-40` + chữ `A-F`, không phân biệt hoa/thường) | Chuẩn hóa dữ liệu (`VJ1007`, `Thường`, `25D`), thêm vào cuối danh sách chờ và in `Đã check-in <mã vé>`. | - **Bẫy 2 (Viết khác kiểu):** `vj1007`, `thường`, `25d` được chấp nhận và lưu dạng chuẩn.<br>- **Bẫy 3 (Trùng):**<br>  + Trùng mã vé: `Lỗi: Hành khách đã check-in: <mã vé>`<br>  + Trùng ghế (kể cả khác hoa/thường): `Lỗi: Ghế <ghế> đã có người`<br>- Sai định dạng mã vé: `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`<br>- Sai nhóm: `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`<br>- Sai ghế (`0A`, `41A`, `12G`, `A12`, `12`, rỗng): `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F` |
| **3. Mời khách lên máy bay** | Số khách `k` (`str` chuyển sang `int` từ `1` đến số khách đang chờ `n`) | Lấy `k` khách đầu theo thứ tự lên máy bay, xóa họ khỏi danh sách chờ gốc và in `Mời lên máy bay: <mã 1>, <mã 2>, ...`. Nếu không còn ai in `Không còn khách chờ`. | - **Bẫy 4 (Mời quá số khách / sai kiểu):** `k = 0`, `k > n`, hoặc nhập chữ -> `Lỗi: Số khách phải từ 1 đến <n>`.<br>- Khi mời hết toàn bộ `n` khách, danh sách chờ trở thành rỗng (`[]`). |
| **4. Thoát** | Chọn `"4"` (`str`) | In `Còn <n> khách chờ. Tạm biệt!` và kết thúc chương trình. | - Nhập lựa chọn menu chính khác `1..4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

1. Khởi tạo danh sách `passengers = make_passengers()`.
2. Lặp vô hạn (`while True`):
   - In menu chính (`show_menu()`).
   - Đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - **Nếu `choice == "1"` (Xem thứ tự lên máy bay):**
     - Nếu `passengers` rỗng: in `Không còn khách chờ`.
     - Ngược lại: gọi `ordered = boarding_order(passengers)` và in từng hành khách kèm số thứ tự từ `1`.
   - **Nếu `choice == "2"` (Check-in hành khách):**
     - Nhập mã vé, nhóm, ghế.
     - Trong khối `try`: gọi `check_in(passengers, ticket, group, seat)`, in `Đã check-in <mã vé>`.
     - Nếu có `ValueError`: in `Lỗi: <thông báo>`.
   - **Nếu `choice == "3"` (Mời khách lên máy bay):**
     - Nếu `passengers` rỗng: in `Không còn khách chờ`.
     - Ngược lại: nhập số khách `k_text`; trong khối `try`: gọi `invited = board(passengers, k_text)`, in `Mời lên máy bay: <danh sách mã cách nhau bằng dấu phẩy>`.
     - Nếu có `ValueError`: in `Lỗi: <thông báo>`.
   - **Nếu `choice == "4"` (Thoát):**
     - In `Còn <len(passengers)> khách chờ. Tạm biệt!` và thoát vòng lặp (`break`).
   - **Ngược lại:**
     - In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`

## 3. Khóa so sánh ba tiêu chí

Để so sánh hai hành khách theo 3 tiêu chí cùng lúc (trong đó **hàng ghế giảm dần**, còn **nhóm ưu tiên** và **chữ ghế tăng dần**), ta biểu diễn mỗi hành khách bằng một bộ khóa (tuple) 3 phần tử:

$$\text{key}(\text{passenger}) = (\text{group\_rank}(\text{nhóm}),\ -\text{row},\ \text{letter})$$

Trong đó:
1. `group_rank(nhóm)`: trả về `0` (`Hỗ trợ đặc biệt`), `1` (`SkyBoss`), `2` (`Thường`) — số nhỏ hơn đứng trước.
2. `-row`: lấy số đối (âm) của số hàng ghế (`1..40`). Khi so sánh tăng dần, hàng lớn hơn sẽ có giá trị âm nhỏ hơn (ví dụ `-31 < -12`), nên hành khách ngồi hàng cuối máy bay tự động đứng trước.
3. `letter`: ký tự ghế (`'A'` đến `'F'`) — so sánh tăng dần theo bảng chữ cái (ví dụ `'A' < 'F'`, nên `31A` đứng trước `31F`).

Python so sánh hai tuple từ trái sang phải, nên chỉ cần so sánh `key_a < key_b` là đáp ứng đồng thời cả ba tiêu chí mà không cần viết nhiều nhánh `if/elif` lồng nhau.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước

1. Tạo bản chép `ordered = [p[:] for p in passengers]` để giữ nguyên danh sách check-in gốc.
2. Lặp `i` từ `1` đến `len(ordered) - 1`:
   - Lưu hành khách cần chèn `current = ordered[i]` và khóa `current_key = _boarding_key(current)`.
   - Đặt `j = i - 1`.
   - Trong khi `j >= 0` và `_boarding_key(ordered[j]) > current_key`:
     - Dịch phần tử `ordered[j]` sang phải một vị trí: `ordered[j + 1] = ordered[j]`.
     - Giảm `j = j - 1`.
   - Chèn `current` vào đúng vị trí tìm được: `ordered[j + 1] = current`.
3. Trả về `ordered`.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu boarding_order(passengers)"] --> B["Sao chép passengers -> ordered<br/>i = 1"]
    B --> C{"i < len(ordered) ?"}
    C -- "Không" --> I["Trả về ordered"]
    C -- "Có" --> D["current = ordered[i]<br/>current_key = key(current)<br/>j = i - 1"]
    D --> E{"j >= 0 và key(ordered[j]) > current_key ?"}
    E -- "Có" --> F["ordered[j + 1] = ordered[j]<br/>j = j - 1"]
    F --> E
    E -- "Không" --> G["ordered[j + 1] = current<br/>i = i + 1"]
    G --> C
```

### Chạy tay trên 6 khách mẫu

Khóa từng hành khách `(rank, -row, letter)`:
- `VJ1001` (Thường, 12C) -> `(2, -12, 'C')`
- `VJ1002` (SkyBoss, 2A) -> `(1, -2, 'A')`
- `VJ1003` (Thường, 31F) -> `(2, -31, 'F')`
- `VJ1004` (Hỗ trợ đặc biệt, 18B) -> `(0, -18, 'B')`
- `VJ1005` (Thường, 31A) -> `(2, -31, 'A')`
- `VJ1006` (SkyBoss, 1C) -> `(1, -1, 'C')`

Danh sách ban đầu: `[VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006]`

- **Bước `i = 1` (`current = VJ1002`, khóa `(1, -2, 'A')`):**
  - So với `VJ1001 (2, -12, 'C')`: lớn hơn -> dịch `VJ1001` sang phải.
  - Chèn `VJ1002` vào vị trí `0`.
  - Kết quả: `[VJ1002, VJ1001 | VJ1003, VJ1004, VJ1005, VJ1006]`.

- **Bước `i = 2` (`current = VJ1003`, khóa `(2, -31, 'F')`):**
  - So với `VJ1001 (2, -12, 'C')`: lớn hơn -> dịch `VJ1001` sang phải.
  - So với `VJ1002 (1, -2, 'A')`: nhỏ hơn -> dừng.
  - Chèn `VJ1003` vào vị trí `1`.
  - Kết quả: `[VJ1002, VJ1003, VJ1001 | VJ1004, VJ1005, VJ1006]`.

- **Bước `i = 3` (`current = VJ1004`, khóa `(0, -18, 'B')`):**
  - Dịch lần lượt `VJ1001`, `VJ1003`, `VJ1002` sang phải (đều có khóa lớn hơn).
  - Chèn `VJ1004` vào vị trí `0`.
  - Kết quả: `[VJ1004, VJ1002, VJ1003, VJ1001 | VJ1005, VJ1006]`.

- **Bước `i = 4` (`current = VJ1005`, khóa `(2, -31, 'A')`):**
  - So với `VJ1001 (2, -12, 'C')`: lớn hơn -> dịch sang phải.
  - So với `VJ1003 (2, -31, 'F')`: lớn hơn (`'F' > 'A'`) -> dịch sang phải.
  - So với `VJ1002 (1, -2, 'A')`: nhỏ hơn -> dừng.
  - Chèn `VJ1005` vào vị trí `2`.
  - Kết quả: `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001 | VJ1006]`.

- **Bước `i = 5` (`current = VJ1006`, khóa `(1, -1, 'C')`):**
  - Dịch lần lượt `VJ1001`, `VJ1003`, `VJ1005` sang phải (nhóm `2 > 1`).
  - So với `VJ1002 (1, -2, 'A')`: nhỏ hơn (`-2 < -1`) -> dừng.
  - Chèn `VJ1006` vào vị trí `2`.
  - **Kết quả cuối cùng:** `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]`.
