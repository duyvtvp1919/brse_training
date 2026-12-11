# SRS thực hành — [Tên chức năng]

Phiên bản: 0.1 | Tác giả: [...] | Người review: [...] | Trạng thái: Draft

## Mục tiêu và phạm vi

Mô tả vấn đề nghiệp vụ, người dùng và kết quả mong muốn. Liệt kê phần không thuộc phạm vi đã thống nhất.

## Actor / quyền

| Actor | Đọc | Tạo | Sửa | Xóa | Điều kiện bổ sung |
| --- | --- | --- | --- | --- | --- |
| [...] | [...] | [...] | [...] | [...] | [...] |

## Dữ liệu và quy tắc

| Field / rule ID | Kiểu / giới hạn | Required / default | Validation backend | Thông báo |
| --- | --- | --- | --- | --- |
| [...] | [...] | [...] | [...] | [...] |

## Use case

- ID, tên, actor, trigger.
- Preconditions: quyền, dữ liệu tồn tại, trạng thái cần có.
- Main flow: từng bước User → UI → API → DB.
- Alternative / exception flow: chỉ rõ rẽ nhánh từ bước nào.
- Postconditions thành công; trạng thái dữ liệu khi thất bại.
- Concurrency / transaction / idempotency nếu áp dụng.

## API / UI

Endpoint + method, request/response mẫu, mã trạng thái, component/field, trạng thái loading/empty/error/success.

## Acceptance criteria

Viết Given / When / Then có điều kiện đo được; gắn test case và bằng chứng.

## Traceability

| REQ ID | UI/API | Bảng/field | Test case | Bằng chứng |
| --- | --- | --- | --- | --- |
| [...] | [...] | [...] | [...] | [...] |

## Open questions và quyết định

| ID | Câu hỏi / giả định | Người xác nhận | Hạn trả lời | Quyết định / ngày |
| --- | --- | --- | --- | --- |
| [...] | [...] | [...] | [...] | [...] |
