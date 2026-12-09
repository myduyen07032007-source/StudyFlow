# StudyFlow - Mã nguồn hoàn chỉnh

## Lưu ý khi cập nhật dự án hiện tại

Gói này chứa mã nguồn và template đã được rà soát. Gói **không chứa** `.env` và `db.sqlite3` để tránh ghi đè thông tin đăng nhập Google và dữ liệu hiện có của bạn.

1. Sao lưu thư mục `D:\Python2\StudyFlow` trước khi thay thế.
2. Giải nén thư mục `StudyFlow` trong gói này.
3. Sao chép các thư mục/tệp bên trong vào `D:\Python2\StudyFlow`, chọn ghi đè khi được hỏi.
4. Giữ nguyên `.env` và `db.sqlite3` hiện có của bạn.
5. Không cần `makemigrations` vì gói này không thay đổi cấu trúc model.

## Chạy dự án

Mở PowerShell:

```powershell
cd D:\Python2\StudyFlow
.\venv\Scripts\Activate.ps1
python manage.py check
python manage.py migrate
python manage.py runserver
```

Mở `http://127.0.0.1:8000/`.

Nếu môi trường Python chưa có thư viện, cài đặt:

```powershell
pip install -r requirements.txt
```

## Quy trình kiểm thử StudyFlow

1. Đăng nhập.
2. Vào **Môn học**, tạo môn học và nhập ngày bắt đầu/kết thúc, thời lượng mỗi buổi.
3. Vào **Công việc**, tạo công việc, chọn môn học, nhập thời lượng dự kiến và mức độ ưu tiên. Không có trường trạng thái; công việc mới tự động là **Chưa bắt đầu**.
4. Kiểm tra công việc đã được chia thành nhiều buổi theo thời lượng mỗi buổi của môn học.
5. Vào **Thời gian rảnh**, thêm một hoặc nhiều khung giờ trong tuần.
6. Vào **Lịch học**, bấm **Tự động xếp lịch học**.
7. Kiểm tra lịch đề xuất, sau đó bấm **Xác nhận toàn bộ lịch học**.
8. Trong lịch chính thức, gửi đánh giá sau một buổi học:
   - Đánh giá 3–5: buổi học hoàn thành; công việc chuyển sang **Đang học** nếu còn buổi khác, hoặc **Hoàn thành** nếu tất cả đã xong.
   - Đánh giá 1–2: hệ thống tạo thêm một buổi ôn tập chưa xếp lịch; công việc vẫn **Đang học**.
9. Tạo lịch lại để xếp buổi ôn tập, xác nhận và hoàn thành.
10. Kiểm tra Dashboard và danh sách công việc để đối chiếu trạng thái, tiến độ.

## Quy tắc trạng thái đã chốt

- Công việc mới: `not_started` (Chưa bắt đầu).
- Xác nhận lịch không làm thay đổi trạng thái công việc.
- Khi hoàn thành buổi học đầu tiên: công việc chuyển sang `in_progress` nếu còn buổi chưa hoàn thành.
- Khi tất cả buổi học hoàn thành: công việc chuyển sang `completed`.
- Nếu đánh giá mức 1 hoặc 2: thêm buổi ôn tập; công việc chưa được đánh dấu hoàn thành.
- Trạng thái lịch (`unscheduled`, `proposed`, `confirmed`) độc lập với trạng thái hoàn thành của buổi học.

## Kiểm tra đã thực hiện

- Đã kiểm tra cú pháp biên dịch các tệp Python bằng `compileall`.
- Đã rà soát các URL name được gọi trong template so với URL name của dự án.
- Môi trường đóng gói không có Django cài sẵn, vì vậy chưa thể chạy `python manage.py check` hoặc kiểm thử tích hợp Django tại đây. Hãy chạy lệnh này trong virtualenv của dự án trước khi demo.
