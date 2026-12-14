# Phân tích và thiết kế: sản phẩm đã xem gần đây

## 1. Input / Output

| Phương thức | Đầu vào | Trả về / tác dụng | Trong các bẫy |
|---|---|---|---|
| `RecentlyViewed(limit)` | `limit: int` (số nguyên dương `>= 1`) | Khởi tạo `_items = deque(maxlen=limit)` rỗng; không trả về giá trị (`None`). | Bẫy 3 (`limit = 1`): chỉ giữ tối đa 1 sản phẩm. Bẫy 5 (`0`, `-1`, `2.5`, `"3"`, `True`/`False`): báo `ValueError("Giới hạn phải là số nguyên dương")`. |
| `view(product)` | `product: str` | Không trả về (`None`). Chuẩn hóa mã và đưa lên đầu danh sách (bên trái); nếu đầy `limit`, bỏ sản phẩm cũ nhất (bên phải). | Bẫy 1 (đã có trong danh sách): đưa lên đầu, độ dài giữ nguyên, không trùng lặp. Bẫy 2 (chữ thường/thừa khoảng trắng): `" sp01 "` thành `"SP01"`; `"   "` hay `""` bị bỏ qua. Bẫy 5 (200.000 lượt xem, `limit = 20`): hoàn thành dưới 2 giây. |
| `items()` | Không có tham số | Trả về `list[str]` các mã sản phẩm theo thứ tự mới nhất trước (trái sang phải). | Danh sách rỗng hoặc sau `clear()`: trả về `[]`. |
| `set_limit(limit)`, `clear()` | `set_limit`: `limit: int >= 1`; `clear`: không tham số | Không trả về (`None`). `set_limit` đổi giới hạn tối đa; `clear` xóa toàn bộ lịch sử nhưng giữ nguyên giới hạn hiện tại. | Bẫy 4 (`set_limit` giảm từ 4 xuống 2): chỉ giữ 2 sản phẩm mới nhất; tăng lên 3 rồi xem thêm thì giữ tối đa 3. Bẫy 5 (`limit` sai ở `set_limit`): báo `ValueError("Giới hạn phải là số nguyên dương")` và **giữ nguyên danh sách hiện có**. |

## 2. Đầu nào là mới nhất; maxlen bỏ phía nào

- Chọn **đầu bên trái** (`appendleft`) của `collections.deque` làm **mới nhất**, còn **đầu bên phải** là **cũ nhất**.
- Khi `deque(maxlen=limit)` đã đầy và ta gọi `appendleft(code)` ở bên trái, `deque` tự động đẩy bỏ phần tử ở **đầu bên phải** trong **O(1)** — đó chính là **sản phẩm cũ nhất**, hoàn toàn khớp yêu cầu giữ các sản phẩm mới nhất trước.
- Nếu thêm nhầm phía (Lesson 04, mục 4.2): giả sử dùng `append(code)` (đầu phải) nhưng lại nghĩ đầu trái là mới nhất thì khi đầy, `maxlen` sẽ loại bỏ nhầm phần tử ở đầu trái hoặc làm danh sách bị đảo ngược thành cũ nhất trước.

## 3. Các bước của view; chạy tay

**Các bước của `view(product)` (nhất là khi sản phẩm đã có):**
1. Chuẩn hóa: `code = product.strip().upper()`. Nếu `code` rỗng (`""`) thì dừng (`return`).
2. Kiểm tra nhanh phần tử đầu: nếu `self._items` khác rỗng và `self._items[0] == code` thì đã ở đầu rồi, dừng ngay (`O(1)`).
3. Gỡ bản cũ (nếu có): gọi `self._items.remove(code)` trong khối `try/except ValueError` (chỉ duyệt một lượt trên `deque` thay vì kiểm tra `in` rồi mới `remove`).
4. Thêm lên đầu: gọi `self._items.appendleft(code)`. Nếu số phần tử đã bằng `maxlen`, `deque` tự xóa phần tử cũ nhất ở cuối bên phải.

**Chạy tay ví dụ mục 2.3 với `limit = 3`:**

| Lượt xem | Thao tác bên trong | Danh sách sau lượt (`items()`, trái = mới nhất) |
|---|---|---|
| `SP01` | Chuẩn hóa `SP01`, chưa có -> `appendleft('SP01')` | `['SP01']` |
| `sp02` | Chuẩn hóa `SP02`, chưa có -> `appendleft('SP02')` | `['SP02', 'SP01']` |
| `' SP03 '` | Chuẩn hóa `SP03`, chưa có -> `appendleft('SP03')` | `['SP03', 'SP02', 'SP01']` |
| `SP04` | Chuẩn hóa `SP04`, chưa có -> `appendleft('SP04')`, đầy 3 nên bỏ `'SP01'` bên phải | `['SP04', 'SP03', 'SP02']` |
| `SP02` | Chuẩn hóa `SP02`, có trong danh sách -> `remove('SP02')` còn `['SP04', 'SP03']`, rồi `appendleft('SP02')` | `['SP02', 'SP04', 'SP03']` |

## 4. set_limit

- Thuộc tính `maxlen` của một đối tượng `deque` là **chỉ đọc** (không gán lại được sau khi tạo). Vì vậy `set_limit(limit)` phải tạo một `deque` mới có `maxlen=limit`.
- Đầu tiên kiểm tra `type(limit) is not int or limit < 1`: nếu sai phải báo `ValueError("Giới hạn phải là số nguyên dương")` **trước** khi đụng tới `self._items`, bảo đảm danh sách cũ không bị thay đổi.
- **Bẫy kỹ thuật khi giảm giới hạn:** Không được viết `deque(self._items, maxlen=limit)` vì hàm tạo `deque` nạp phần tử bằng `append()` (đẩy vào bên phải), nên khi `len(self._items) > limit`, nó sẽ tự đẩy mất các phần tử đầu bên trái (mới nhất) và giữ lại phần tử cũ nhất bên phải. Do đó phải dùng `deque(islice(self._items, limit), maxlen=limit)` để chỉ lấy tối đa `limit` phần tử đầu bên trái (mới nhất).

## 5. Bộ dữ liệu thử

| STT | Dữ liệu / thao tác (phủ đủ 5 bẫy) | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| 1 | `limit=3`, xem `('SP01', 'sp02', ' SP03 ', 'SP04', 'SP02')` (Bẫy 1, 2) | `['SP02', 'SP04', 'SP03']` | `['SP02', 'SP04', 'SP03']` |
| 2 | `limit=3`, xem `('sp01', ' SP01 ', '   ', '')` (Bẫy 2) | `['SP01']` | `['SP01']` |
| 3 | `limit=1`, xem `'A'`, rồi `'B'` (Bẫy 3) | `['B']` | `['B']` |
| 4 | `limit=4`, xem `'A','B','C','D'` -> `set_limit(2)` -> `set_limit(3)`, xem `'E','F'` (Bẫy 4) | Sau `set_limit(2)`: `['D', 'C']`; sau thêm `'E','F'`: `['F', 'E', 'D']` | `['D', 'C']` và `['F', 'E', 'D']` |
| 5 | `RecentlyViewed(0/-1/2.5/"3")` và `set_limit(0)` trên danh sách ở test 4 (Bẫy 5) | Báo `ValueError("Giới hạn phải là số nguyên dương")`; danh sách cũ giữ nguyên `['F', 'E', 'D']` | Báo đúng lỗi; giữ nguyên `['F', 'E', 'D']` |
| 6 | `limit=2`, xem `'A'` -> `clear()` -> `items()` -> xem `'B'` | `[]`, sau đó `['B']` | `[]` và `['B']` |
| 7 | `limit=20`, xem 200.000 lượt `SP{k % 50}` trong `pytest` (Bẫy 5) | Xong dưới 2 giây, 2 phần tử đầu là `['SP49', 'SP48']` | Đạt (`8 passed` tổng trong `0.12s`) |

## 6. Độ phức tạp

- **Số phép so sánh khi kiểm tra "sản phẩm đã có" trên `deque`:** Trong trường hợp xấu nhất (sản phẩm ở cuối hoặc chưa có trong danh sách), `self._items.remove(code)` duyệt từ trái sang phải tối đa **N** phép so sánh (với N = `limit`). Nếu sản phẩm trùng ngay đầu danh sách thì nhánh kiểm tra `self._items[0] == code` chỉ tốn **1** phép so sánh.
- **Vì sao test dùng `limit = 20` cho 200.000 lượt xem:** Tổng số bước của 200.000 lượt là `O(200.000 * N)`. Khi `N = 20` (số sản phẩm hiển thị hợp lý trên màn hình điện thoại), mỗi lượt chỉ quét tối đa 20 ô nhớ liên tiếp nên chạy 200.000 lượt chỉ mất khoảng `0.1s` (dưới ngưỡng 2 giây rất nhiều). Nếu `N` lớn cỡ hàng chục nghìn, cách quét tuần tự `O(N)` mỗi lượt sẽ chậm đi rõ rệt.
- **So sánh với `list` và `insert(0, ...)`:**
  - Nếu dùng `list` với `insert(0, code)`: ngay cả khi sản phẩm là **mới hoàn toàn** (chưa từng xem), mỗi lần `insert(0, code)` vẫn phải **dịch sang phải toàn bộ N phần tử** trong mảng (`O(N)` phép gán dịch chuyển), và khi vượt `limit` phải gọi `pop()` hoặc cắt mảng.
  - Với `deque`: thao tác `appendleft(code)` và tự động bỏ phần tử cũ nhất bên phải khi đầy `maxlen` đều là **O(1)**, không phải dịch chuyển các phần tử còn lại trong bộ nhớ (đúng như Lesson 04 khuyên dùng `deque` cho thao tác ở hai đầu).

| Phương thức | Big-O thời gian (theo N = `limit`) | Giải thích |
|---|---|---|
| `view(product)` | **O(N)** (trường hợp đầu danh sách: **O(1)**) | Chuẩn hóa chuỗi coi như O(1) vì độ dài mã nhỏ cố định; tìm và gỡ mã trùng bằng `remove` tối đa N bước, sau đó `appendleft` tốn O(1). Chấp nhận được vì N là giới hạn hiển thị nhỏ trên giao diện (mặc định 20). |
| `items()` | **O(N)** | Sao chép tối đa N phần tử từ `self._items` sang một `list` mới. |
| `set_limit(limit)` | **O(min(len, limit))** hay **O(N)** | Dùng `islice` lấy tối đa `limit` phần tử đầu từ `deque` cũ sang `deque` mới. |
| `clear()` | **O(N)** (giải phóng các tham chiếu phần tử hiện có, hoặc **O(1)** khi rỗng) | `deque.clear()` xóa tối đa N phần tử đang lưu và giữ nguyên `maxlen`. |
