# BÁO CÁO THIẾT KẾ KIẾN TRÚC
## Hệ thống đăng ký Workshop cho sinh viên

---

## PHẦN 1.1 — Phân tích nhu cầu

### 1. Khách hàng đang gặp vấn đề gì?

Trung tâm đào tạo hiện quản lý đăng ký workshop bằng Google Form và Excel, dẫn đến các vấn đề:

- Sinh viên đăng ký trùng một workshop nhiều lần.
- Workshop đã đủ người nhưng hệ thống (form) vẫn tiếp tục nhận đăng ký.
- Workshop đã đóng/đã diễn ra nhưng sinh viên vẫn đăng ký được.
- Nhân viên khó tra cứu: một sinh viên đã tham gia những workshop nào, một workshop có những ai đăng ký.
- Toàn bộ việc kiểm tra, tổng hợp dữ liệu phải làm thủ công, tốn thời gian và dễ sai sót.

### 2. Người dùng chính của hệ thống là ai?

- **Sinh viên**: người đăng ký tham gia workshop, xem các workshop mình đã đăng ký, có thể hủy đăng ký.
- **Nhân viên trung tâm đào tạo (admin)**: người tạo và quản lý danh sách workshop, quản lý danh sách sinh viên, tra cứu danh sách người tham gia của từng workshop.

### 3. Hệ thống cần giải quyết những chức năng nào?

- Quản lý sinh viên (tạo, xem danh sách).
- Quản lý workshop (tạo, xem danh sách, xem chi tiết).
- Đăng ký / hủy đăng ký workshop.
- Tra cứu 2 chiều: workshop theo sinh viên, sinh viên theo workshop.
- Áp dụng đầy đủ các ràng buộc nghiệp vụ (chống trùng, chống vượt sức chứa, chống đăng ký workshop đã đóng/không tồn tại).

### 4. Chức năng quan trọng nhất là gì?

Chức năng **đăng ký workshop** (`POST /registrations`) là quan trọng nhất, vì đây là nơi tập trung toàn bộ các ràng buộc nghiệp vụ cốt lõi mà hệ thống cũ (Google Form) không kiểm soát được:

1. Sinh viên và workshop phải tồn tại.
2. Sinh viên phải đang ở trạng thái hoạt động (active).
3. Workshop phải đang mở (open) và chưa bắt đầu.
4. Không được đăng ký trùng (khi đang có một đăng ký ở trạng thái `registered`).
5. Không được vượt quá `maximum_participants`.

---

## PHẦN 1.2 — Thiết kế cơ sở dữ liệu

### Các bảng

| Bảng | Vai trò |
|---|---|
| `students` | Lưu thông tin sinh viên |
| `workshops` | Lưu thông tin workshop |
| `registrations` | Bảng trung gian, lưu quan hệ N-N giữa sinh viên và workshop |

### 1. Bảng `students`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| id | INT | Khóa chính (PK), tự tăng |
| student_code | VARCHAR(20) | Duy nhất (UNIQUE) |
| full_name | VARCHAR(100) | |
| email | VARCHAR(100) | Duy nhất (UNIQUE) |
| status | ENUM('active','inactive') | Mặc định `active` |

### 2. Bảng `workshops`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| id | INT | Khóa chính (PK), tự tăng |
| title | VARCHAR(200) | |
| description | VARCHAR(1000) | Có thể null |
| maximum_participants | INT | Phải > 0 |
| status | ENUM('open','closed','cancelled') | Mặc định `open` |
| start_time | DATETIME | |

### 3. Bảng `registrations`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| id | INT | Khóa chính (PK), tự tăng |
| student_id | INT | Khóa ngoại (FK) → students.id |
| workshop_id | INT | Khóa ngoại (FK) → workshops.id |
| registered_at | DATETIME | Tự động gán thời điểm đăng ký |
| status | ENUM('registered','cancelled') | Mặc định `registered` |

### Khóa chính / khóa ngoại

- **Khóa chính**: `students.id`, `workshops.id`, `registrations.id`.
- **Khóa ngoại**:
  - `registrations.student_id` → `students.id`
  - `registrations.workshop_id` → `workshops.id`

### Loại quan hệ

- `Student (1) ─── (N) Registration (N) ─── (1) Workshop`
- Tương đương: `Student (N) ─────── (N) Workshop`, thông qua bảng trung gian `Registration`.

Lưu ý: Bảng `registrations` **không** đặt ràng buộc UNIQUE(student_id, workshop_id) ở tầng
database, vì khi sinh viên hủy đăng ký, bản ghi được **giữ lại** (đổi `status = cancelled`)
thay vì xóa, nhằm giữ lịch sử đăng ký. Việc chống đăng ký trùng được xử lý ở tầng service:
chỉ chặn khi đã tồn tại bản ghi có `status = registered` cho cùng cặp (student_id, workshop_id).

---

## PHẦN 1.3 — Các quyết định thiết kế (mục 5 đề bài)

| Câu hỏi | Quyết định |
|---|---|
| Workshop có những trạng thái nào? | `open` (đang mở), `closed` (đã đóng), `cancelled` (đã hủy) |
| Sinh viên có những trạng thái nào? | `active` (đang hoạt động), `inactive` (ngừng hoạt động) |
| Hủy đăng ký: xóa hay đổi trạng thái? | Đổi trạng thái sang `cancelled`, không xóa, để giữ lịch sử |
| Sinh viên inactive có được đăng ký không? | Không. Bị chặn với lỗi 400 |
| Workshop đã bắt đầu (start_time đã qua) có được đăng ký không? | Không. Bị chặn với lỗi 400 |
| Workshop bị hủy thì đăng ký xử lý sao? | Sinh viên không thể đăng ký mới vào workshop đã `cancelled`. Với các đăng ký đã tồn tại trước khi hủy, admin có thể xử lý thủ công (ngoài phạm vi API tối thiểu) |
| Email hay mã sinh viên cần duy nhất? | Cả hai đều duy nhất (UNIQUE) |
| API trả về dữ liệu phẳng hay lồng nhau? | Danh sách (`GET /students`, `GET /workshops`) trả về dữ liệu phẳng. Các API tra cứu quan hệ (`/students/{id}/workshops`, `/workshops/{id}/students`) trả về dữ liệu lồng nhau (kèm thông tin đăng ký + đối tượng liên quan) |
| Những chức năng nào tách thành service? | Tách 3 service riêng: `student_service`, `workshop_service`, `registration_service`, giúp router chỉ đóng vai trò điều phối HTTP, toàn bộ logic nghiệp vụ nằm trong service |

---

## Mã trạng thái HTTP sử dụng

| Tình huống | Mã HTTP |
|---|---|
| Tạo thành công | 201 |
| Lấy dữ liệu thành công | 200 |
| Không tìm thấy sinh viên/workshop/đăng ký | 404 |
| Dữ liệu đầu vào không hợp lệ (thiếu field, sai kiểu) | 422 |
| Vi phạm nghiệp vụ (đăng ký trùng, email/mã trùng) | 409 |
| Vi phạm điều kiện nghiệp vụ khác (đã đóng, đủ người, đã bắt đầu, sinh viên inactive) | 400 |
