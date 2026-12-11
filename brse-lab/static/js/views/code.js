import { tracePanel } from "../core/api.js";
import { $ } from "../core/dom.js";
import { heading } from "./layout.js";

export async function renderCodeRoom() {
  $("#main").innerHTML =
    heading(
      "Phòng đọc code & phân tích issue",
      "Ngày 5, 14–15 và 20 · chuyển hành vi kỹ thuật thành hiểu biết nghiệp vụ.",
    ) +
    /* HTML */ `<section class="panel">
      <div class="panel-header">
        <h2>Đọc mã đang chạy</h2>
        <div class="row">
          <button data-action="read-source" data-part="validation">Validation</button
          ><button data-action="read-source" data-part="order">Luồng tạo đơn</button
          ><button data-action="read-source" data-part="auth">Session & quyền</button>
        </div>
      </div>
      <div id="source-code">
        <p class="muted">Chọn một đoạn code để xem trực tiếp từ module Python tương ứng.</p>
      </div>
      <div class="grid2">
        <div>
          <h3>Câu hỏi ngày 14</h3>
          <ol>
            <li>Input và kiểu dữ liệu của từng biến là gì?</li>
            <li>Điều kiện nào trả lỗi? Thông báo nào tương ứng?</li>
            <li>Có vòng lặp/hàm nào? Chuyển thành quy tắc nghiệp vụ.</li>
            <li>Chọn giá trị hợp lệ, sai và biên để viết test.</li>
          </ol>
        </div>
        <div>
          <h3>Câu hỏi ngày 15</h3>
          <ol>
            <li>Request được đọc ở đâu? Quyền kiểm tra ở đâu?</li>
            <li>Query nào đọc/ghi dữ liệu? Khi nào rollback?</li>
            <li>Giá và địa chỉ lịch sử được giữ như thế nào?</li>
            <li>Response nào khớp/khác Sequence Diagram đã vẽ?</li>
          </ol>
        </div>
      </div>
      <button class="primary" data-action="nav" data-view="workshop">
        Ghi nhận vào Xưởng BrSE
      </button>
    </section>` +
    /* HTML */ `<section class="panel">
      <span class="eyebrow">ISSUE THỰC TẾ ĐÃ XỬ LÝ TRONG DEMO</span>
      <h2>Gọi SQL nhận trang “CSRF verification failed”</h2>
      <p><strong>Hiện tượng:</strong> gọi /api/lab/sql ở cổng 8000 trả HTML 403 thay vì JSON.</p>
      <p>
        <strong>Bằng chứng đã quan sát:</strong> cổng 8000 thuộc một container khác; GET /api/config
        trả HTML với header WSGIServer. BrSE Lab trả JSON có application=brse-lab.
      </p>
      <p>
        <strong>Nguyên nhân đã xác nhận:</strong> request đến sai ứng dụng do dùng nhầm cổng. Đã đổi
        demo sang 8765 và kiểm tra quyền chiếm cổng trước khi khởi động.
      </p>
      <p>
        <strong>Bài tập 15 phút:</strong> phân biệt fact và giả thuyết; đề xuất Severity/Priority
        theo bối cảnh, Impact Scope, thông tin Dev cần xác nhận và regression scope (login, SQL,
        Postman, startup trùng cổng).
      </p>
      <div class="notice">
        Đây là hồ sơ sự cố trước đây, không yêu cầu dừng hay làm hỏng ứng dụng khác để tái hiện.
      </div>
    </section>` +
    tracePanel();
}
