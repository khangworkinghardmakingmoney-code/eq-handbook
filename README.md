# EQ Handbook: trang tải PDF miễn phí

- `index.html`: landing page
- `cam-on.html`: trang cảm ơn sau khi đăng ký
- `wireframe/*-hifi.html`: file nguồn của từng phần

## Sửa trang

1. Sửa phần cần đổi trong `wireframe/*-hifi.html`.
2. Trong thư mục `wireframe`, chạy `python3 ghep.py`.
3. Chép `wireframe/eq-handbook.html` ra ngoài thành `index.html`, `wireframe/cam-on.html` thành `cam-on.html`.

## Nhận đăng ký

- `google-apps-script/eq-handbook.gs` (chỉ có trên máy, không đưa lên repo): ghi vào tab EQ của Google Sheet rồi thêm người đăng ký vào nhóm "EQ Handbook" trên MailerLite. Cách cài nằm ở đầu file.
- `wireframe/endpoint.txt`: link `/exec` của script. Đổi link thì chạy lại `python3 ghep.py`. Khi còn trống, form trên mạng báo lỗi thay vì giả vờ đã gửi.
- Token MailerLite chỉ nằm trong Script Properties, không đưa vào repo.
