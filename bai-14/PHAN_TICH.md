# Đề xuất và phân tích giải pháp: bảng giờ toàn mạng

## 1. Input / Output

Các bẫy cần xử lý trong bài:
- **Bẫy 1 (Cùng giờ nhiều bến):** nhiều bến có chuyến khởi hành cùng giờ (ví dụ `05:30` ở `MĐ` và `MT`; `22:00` ở `MĐ` và `AS`) thì chuyến của bến đứng trước trong `schedules` phải đứng trước.
- **Bẫy 2 (Không có bến hoặc mọi bến đều rỗng):** `[]` hoặc `[[], []]` không được gây lỗi truy cập phần tử đầu/cuối.
- **Bẫy 3 (Một bến duy nhất):** phải trả về **list mới** (`result is not schedules[0]`), không trả tham chiếu trực tiếp và không sửa list gốc.
- **Bẫy 4 (Số bến lẻ):** `3, 5, 7...` bến khi chia đôi đệ quy không bỏ sót bến nào và không làm đảo thứ tự bến.
- **Bẫy 5 (Quy mô toàn mạng 512 bến × 200 chuyến):** 102.400 chuyến phải gộp xong trong dưới 2 giây.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `merge_schedules_v1` | `schedules: list[list[tuple[str, str]]]` (mỗi bến là list `(giờ "HH:MM", mã_bến)` đã xếp tăng theo giờ) | `list[tuple[str, str]]` mới đã xếp tăng theo giờ, giữ đúng thứ tự bến khi cùng giờ (Bẫy 1) | - Bẫy 2: `[]` → `[]`; `[[], []]` → `[]`.<br>- Bẫy 3: `[only]` → `only[:]` (list mới, không sửa đầu vào).<br>- Bẫy 4: số bến lẻ hoạt động bình thường.<br>- Bẫy 5: quá chậm với 512 × 200 (~16,9 giây). |
| `merge_schedules_v2` | `schedules: list[list[tuple[str, str]]]` | `list[tuple[str, str]]` mới đã xếp tăng theo giờ, giữ đúng thứ tự bến khi cùng giờ (Bẫy 1) | - Bẫy 2: `[]` → `[]`; `[[], []]` → `[]`.<br>- Bẫy 3: `[only]` → `only[:]` (list mới, không sửa đầu vào).<br>- Bẫy 4: chia đôi tại `mid = len // 2` không bỏ sót bến và vẫn giữ thứ tự trái-phải.<br>- Bẫy 5: hoàn thành 512 × 200 trong ~0,51 giây (`< 2` giây). |
| `network_board` | `schedules: list[list[tuple[str, str]]]` | `str` dạng `"Bảng toàn mạng: <N> chuyến, sớm nhất <giờ> (<bến>), muộn nhất <giờ> (<bến>)"` | - Bẫy 2: `schedules` rỗng (`[]`) → `"Không có bến"`; có bến nhưng không có chuyến (`[[], []]`) → `"Không có chuyến"`.<br>- Bẫy 1, 3, 4, 5: dùng `merge_schedules_v2` nên xử lý chính xác và nhanh dưới 2 giây. |

## 2. Giải pháp 1: ý tưởng, minh họa, giải thuật từng bước

### Ý tưởng (`merge_schedules_v1` — Gộp tuần tự)
Duyệt từng lịch bến từ trái sang phải trong `schedules`, lần lượt trộn lịch đó vào danh sách kết quả tích lũy `result` bằng hàm `merge(result, schedule)`. Cách này đơn giản nhưng mỗi lần gộp lại phải sao chép toàn bộ các chuyến đã gộp ở các bước trước.

### Minh họa (k = 4 bến: `S0, S1, S2, S3`)
```text
result = []
  └─ merge([], S0)       → R0          (chép m phần tử)
       └─ merge(R0, S1)  → R01         (chép 2m phần tử)
            └─ merge(R01, S2) → R012   (chép 3m phần tử)
                 └─ merge(R012, S3) → R0123 (chép 4m phần tử)
```

### Giải thuật từng bước
- **B1:** Nếu `schedules` rỗng, trả về `[]`.
- **B2:** Nếu `len(schedules) == 1`, trả về bản sao `schedules[0][:]`.
- **B3:** Khởi tạo `result = []`.
- **B4:** Với mỗi `schedule` trong `schedules`, cập nhật `result = merge(result, schedule)`.
- **B5:** Trả về `result`.

## 3. Giải pháp 2: ý tưởng, minh họa, giải thuật từng bước

### Ý tưởng (`merge_schedules_v2` — Gộp chia để trị)
Chia đôi danh sách `schedules` tại `mid = len(schedules) // 2`, đệ quy gộp nửa trái và nửa phải rồi gọi `merge(left_merged, right_merged)`. Nhờ cân bằng kích thước hai nửa khi trộn, mỗi chuyến chỉ bị chép qua `⌈log₂ k⌉` tầng thay vì `O(k)` lần như cách tuần tự.

### Minh họa (k = 4 bến: `S0, S1, S2, S3`)
```text
                [S0, S1, S2, S3]
                 /            \
            [S0, S1]        [S2, S3]        (Tầng 1: merge(S0,S1) và merge(S2,S3) → chép 4m)
             /    \          /    \
           [S0]  [S1]      [S2]  [S3]
                 \            /
               merge(R01, R23)              (Tầng 2: chép 4m → tổng 4m · log₂ 4 = 8m)
```

### Giải thuật từng bước
- **B1:** Nếu `schedules` rỗng, trả về `[]`.
- **B2:** Nếu `len(schedules) == 1`, trả về bản sao `schedules[0][:]`.
- **B3:** Tính `mid = len(schedules) // 2`.
- **B4:** Đệ quy tính `left_merged = merge_schedules_v2(schedules[:mid])` và `right_merged = merge_schedules_v2(schedules[mid:])`.
- **B5:** Trả về `merge(left_merged, right_merged)`.

## 4. Số phần tử được chép và số đo

### Công thức tổng số phần tử được chép qua các lần gọi `merge` (với `k` bến, mỗi bến `m` chuyến)
- **Giải pháp 1 (`merge_schedules_v1`):**
  - Với cách khởi tạo `result = []` và gọi `merge(result, s)` cho cả `k` bến: `m · (1 + 2 + ... + k) = m · k(k + 1) / 2` (nếu khởi tạo `result = schedules[0][:]` rồi trộn từ bến thứ 2 thì là `m · (k(k + 1)/2 - 1)`). Cả hai đều là `O(k² · m)`.
- **Giải pháp 2 (`merge_schedules_v2`):**
  - Khi `k` là lũy thừa của 2, cây chia có đúng `log₂ k` tầng trộn, mỗi tầng chép đúng `k · m` phần tử → tổng cộng `k · m · log₂ k`, tức `O(k · m · log k)`.

### Kết quả kiểm chứng bằng biến đếm và đo thời gian (`m = 200` chuyến/bến)

| k bến | Giải pháp 1 (đếm) | Giải pháp 2 (đếm) | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|---|---|
| 16 | 27.200 | 12.800 | 10,37 | 4,18 |
| 64 | 416.000 | 76.800 | 196,94 | 51,70 |
| 256 | 6.579.200 | 409.600 | 3.926,22 | 269,49 |
| 512 | 26.265.600 | 921.600 | 16.882,27 | 513,51 |

Phiên bản Python, máy đo: Python 3.14.6 trên Windows 11 (10.0.26300), CPU Intel64 Family 6 Model 186 Stepping 2 (16 luồng), đo bằng `timeit`.

*Nhận xét:* Số đếm thực tế khớp tuyệt đối với công thức lý thuyết (ví dụ `k = 512`: `200 · 512 · 513 / 2 = 26.265.600` và `512 · 200 · 9 = 921.600`). Khi `k = 512`, Giải pháp 2 chép ít hơn **28,5 lần** và chạy nhanh hơn gần **33 lần** (0,51 giây so với 16,88 giây).

## 5. Quy định cùng giờ

Hàm `merge(left, right)` có sẵn dùng điều kiện `left[i][0] <= right[j][0]` nên khi cùng giờ, mọi phần tử đến từ `left` luôn được đặt trước phần tử đến từ `right`.

- **Vì sao `_v1` giữ đúng thứ tự bến:** Ở bước trộn thứ `t`, `result` chỉ chứa các chuyến của bến `0 .. t-1` còn `schedule` là bến `t`. Vì `result` đứng ở tham số `left`, mọi chuyến cùng giờ của bến `0 .. t-1` luôn đứng trước bến `t`.
- **Vì sao `_v2` giữ đúng thứ tự bến:** Khi chia `schedules[:mid]` và `schedules[mid:]`, mọi bến trong `left_merged` đều có chỉ số nhỏ hơn mọi bến trong `right_merged`. Bằng quy nạp, hai nửa đã giữ đúng thứ tự bến nội bộ, và `merge(left_merged, right_merged)` đặt mọi chuyến cùng giờ của nửa trái trước nửa phải → thứ tự bến được bảo toàn tuyệt đối (kể cả khi `k` lẻ).
- **Ví dụ minh họa trên 3 bến (`MĐ` = bến 0, `MT` = bến 1, `AS` = bến 2):**
  - Với `05:30`: trong `_v2`, `MĐ` nằm ở nửa trái, `MT` nằm trong nửa phải `merge(MT, AS)`. Khi trộn cuối `merge(MĐ, merge(MT, AS))`, `05:30 MĐ <= 05:30 MT` nên `05:30 MĐ` luôn đứng trước `05:30 MT`.
  - Với `22:00`: tương tự, `22:00 MĐ` ở nửa trái luôn đứng trước `22:00 AS` ở nửa phải.
- **Nếu trộn các cặp không kề nhau (ví dụ bến 0 với bến 2 trước, rồi mới trộn với bến 1) thì sao?**
  - **Không còn bảo đảm đúng quy định.** Ví dụ cả 3 bến `B0, B1, B2` đều có chuyến `08:00`:
    - Trộn `B0` với `B2` được `[("08:00", "B0"), ("08:00", "B2")]`.
    - Tiếp theo gọi `merge([B0, B2], B1)` sẽ ra `[("08:00", "B0"), ("08:00", "B2"), ("08:00", "B1")]` (sai vì `B2` đứng trước `B1`), còn gọi `merge(B1, [B0, B2])` sẽ ra `[("08:00", "B1"), ("08:00", "B0"), ("08:00", "B2")]` (sai vì `B1` đứng trước `B0`).
  - Vì vậy bắt buộc chỉ trộn các đoạn **liền kề** và giữ đúng thứ tự trái-phải theo chỉ số bến gốc.

## 6. So sánh theo 5 tiêu chí

| Tiêu chí | Giải pháp 1 (`_v1` — Tuần tự) | Giải pháp 2 (`_v2` — Chia để trị) |
|---|---|---|
| Thời gian (Big-O) | `O(k² · m)` | `O(k · m · log k)` |
| Bộ nhớ phụ (Big-O) | `O(k · m)` | `O(k · m)` (cộng `O(log k)` ngăn xếp đệ quy) |
| Kết quả đo (`m = 200`) | `k = 16`: 10,37 ms; `k = 512`: 16.882,27 ms (~16,9 s) | `k = 16`: 4,18 ms; `k = 512`: 513,51 ms (~0,51 s) |
| Dễ đọc, dễ bảo trì | Rất ngắn gọn (vòng lặp đơn giản) | Ngắn gọn, trực quan theo mẫu chia để trị quen thuộc |
| Phù hợp bối cảnh | Chỉ ổn với vài bến nhỏ (ví dụ 3 bến thành phố); không đáp ứng khi mở rộng lên hàng trăm bến | Phù hợp cả quy mô nhỏ (3 bến) lẫn toàn mạng 512 bến mở rộng (`< 2` giây) |

## 7. Lựa chọn và lý do

- **Lựa chọn cho `network_board`:** **`merge_schedules_v2` (chia để trị)**.
- **Lý do:**
  1. Đạt tốc độ vượt trội `O(k · m · log k)`: xử lý 512 bến × 200 chuyến (102.400 chuyến) chỉ mất ~0,51 giây, thoải mái dưới ngưỡng 2 giây (trong khi `_v1` mất ~16,9 giây).
  2. Bộ nhớ phụ vẫn là `O(k · m)`, mã nguồn ngắn gọn, dễ bảo trì và bảo toàn tuyệt đối quy định cùng giờ cũng như không sửa dữ liệu đầu vào.
- **So sánh với cách nối mọi lịch rồi chạy Merge sort:**
  - Nếu nối toàn bộ `k · m` chuyến thành một list rồi mới chạy Merge sort, thời gian là `O(k · m · log(k · m)) = O(k · m · (log k + log m))`.
  - Cách này **chậm hơn `merge_schedules_v2`** vì đã bỏ phí thông tin quan trọng rằng lịch của từng bến (dài `m`) vốn đã được sắp xếp sẵn — ta phải tốn thêm `O(k · m · log m)` bước để chia nhỏ và sắp xếp lại nội bộ từng bến (với `k = 512, m = 200`: `log₂(102.400) ≈ 16,64` tầng thay vì chỉ `log₂(512) = 9` tầng của `_v2`).

## 8. Chạy tay ba bến

Dữ liệu 3 bến trong kịch bản:
- `S0 (MĐ)`: `[("05:30", "MĐ"), ("09:15", "MĐ"), ("22:00", "MĐ")]`
- `S1 (MT)`: `[("05:30", "MT"), ("13:00", "MT")]`
- `S2 (AS)`: `[("07:00", "AS"), ("22:00", "AS"), ("23:30", "AS")]`

### Chạy tay `merge_schedules_v1` (gộp tuần tự)
1. **Lần gọi `merge` 1:** `merge([], S0)`
   - Hai list đem trộn: `[]` và `[05:30 MĐ, 09:15 MĐ, 22:00 MĐ]`
   - Kết quả: `[05:30 MĐ, 09:15 MĐ, 22:00 MĐ]`
2. **Lần gọi `merge` 2:** `merge([05:30 MĐ, 09:15 MĐ, 22:00 MĐ], S1)`
   - Hai list đem trộn: `[05:30 MĐ, 09:15 MĐ, 22:00 MĐ]` và `[05:30 MT, 13:00 MT]`
   - Cùng `05:30`: `MĐ` ở `left` lấy trước `MT`.
   - Kết quả: `[05:30 MĐ, 05:30 MT, 09:15 MĐ, 13:00 MT, 22:00 MĐ]`
3. **Lần gọi `merge` 3:** `merge([05:30 MĐ, 05:30 MT, 09:15 MĐ, 13:00 MT, 22:00 MĐ], S2)`
   - Hai list đem trộn: `[05:30 MĐ, 05:30 MT, 09:15 MĐ, 13:00 MT, 22:00 MĐ]` và `[07:00 AS, 22:00 AS, 23:30 AS]`
   - Cùng `22:00`: `MĐ` ở `left` lấy trước `AS`.
   - **Kết quả cuối:** `[05:30 MĐ, 05:30 MT, 07:00 AS, 09:15 MĐ, 13:00 MT, 22:00 MĐ, 22:00 AS, 23:30 AS]`

### Chạy tay `merge_schedules_v2` (chia để trị, `mid = 3 // 2 = 1`)
- Chia `[S0, S1, S2]` thành nửa trái `[S0]` (1 bến → trả bản sao `S0[:]`) và nửa phải `[S1, S2]` (chia tiếp thành `[S1]` và `[S2]`).
1. **Lần gọi `merge` 1 (gộp nửa phải):** `merge(S1, S2)`
   - Hai list đem trộn: `[05:30 MT, 13:00 MT]` và `[07:00 AS, 22:00 AS, 23:30 AS]`
   - Kết quả: `[05:30 MT, 07:00 AS, 13:00 MT, 22:00 AS, 23:30 AS]`
2. **Lần gọi `merge` 2 (gộp nửa trái và nửa phải):** `merge(S0, [05:30 MT, 07:00 AS, 13:00 MT, 22:00 AS, 23:30 AS])`
   - Hai list đem trộn: `[05:30 MĐ, 09:15 MĐ, 22:00 MĐ]` và `[05:30 MT, 07:00 AS, 13:00 MT, 22:00 AS, 23:30 AS]`
   - Cùng `05:30`: `MĐ` ở `left` lấy trước `MT`. Cùng `22:00`: `MĐ` ở `left` lấy trước `AS`.
   - **Kết quả cuối:** `[05:30 MĐ, 05:30 MT, 07:00 AS, 09:15 MĐ, 13:00 MT, 22:00 MĐ, 22:00 AS, 23:30 AS]`

Cả hai giải pháp cho cùng một kết quả khớp hoàn toàn, và `network_board` trả về:
`"Bảng toàn mạng: 8 chuyến, sớm nhất 05:30 (MĐ), muộn nhất 23:30 (AS)"`.
