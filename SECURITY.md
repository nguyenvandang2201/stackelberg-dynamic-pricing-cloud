# Chính sách bảo mật

## Phạm vi

Đây là repo nghiên cứu khoa học: một package Python mô phỏng chạy cục bộ, không có
server, không nhận input từ mạng, không xử lý dữ liệu người dùng và không có credential
nào. Bề mặt tấn công vì vậy rất nhỏ.

Những gì **thực sự** đáng báo cáo:

| Loại | Ví dụ |
|---|---|
| Dependency có CVE | numpy/scipy/matplotlib bản đang pin có lỗ hổng đã công bố |
| Rủi ro khi thực thi code | notebook hoặc script chạy code từ nguồn không tin cậy |
| Lộ thông tin trong repo | token, đường dẫn nội bộ, thông tin cá nhân trong file đã commit |
| Workflow CI không an toàn | quyền quá rộng, script injection trong GitHub Actions |

Những gì **không** thuộc phạm vi bảo mật (nhưng vẫn rất đáng báo cáo — hãy mở issue
thường):

- Lỗi trong mô hình toán học hoặc trong kết quả số
- Lỗi số học của thuật toán
- Vấn đề về tính đúng đắn của kết luận nghiên cứu

Xem [CONTRIBUTING.md](CONTRIBUTING.md) — chỉ ra lỗi mô hình là loại đóng góp được
hoan nghênh nhất ở đây.

## Cách báo cáo

Với lỗ hổng bảo mật, xin **không** mở issue công khai. Thay vào đó dùng
[GitHub Security Advisories](https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud/security/advisories/new)
để báo cáo riêng.

Xin kèm: mô tả vấn đề, các bước tái hiện, và mức ảnh hưởng theo đánh giá của bạn.

## Thời gian phản hồi

Đây là dự án nghiên cứu của một cá nhân, không có SLA. Kỳ vọng thực tế:

- Xác nhận đã nhận: trong vòng 7 ngày
- Đánh giá ban đầu: trong vòng 14 ngày

## Phiên bản được hỗ trợ

| Phiên bản | Hỗ trợ |
|---|---|
| 1.0.x | ✔ |
| < 1.0 | ✘ |

Chỉ nhánh `main` và bản release mới nhất được cập nhật bảo mật.

## Dependency

[Dependabot](.github/dependabot.yml) tự kiểm tra cập nhật cho dependency Python và
GitHub Actions hằng tuần.
