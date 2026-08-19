# Changelog

Mọi thay đổi đáng kể của dự án được ghi ở đây. Định dạng theo
[Keep a Changelog](https://keepachangelog.com/vi/1.1.0/), phiên bản theo
[Semantic Versioning](https://semver.org/lang/vi/).

## [Unreleased]

Xem [ROADMAP.md](ROADMAP.md) cho kế hoạch tiếp theo.

## [1.0.0] — 2026-08-19

Bản đầu tiên hoàn chỉnh: bài nghiên cứu, package Python tái lập toàn bộ kết quả,
bộ test và CI.

### Added

- **Package `stackelberg`** tách từ notebook mô phỏng thành module dùng lại được:
  - `config` — `SystemConfig`/`AlgorithmConfig` có kiểm tra shape, các cấu hình sẵn dùng
  - `model` — hàm lợi ích (Eq. 4.1, 4.2), best response (Eq. 5.1) đã vector hoá,
    rationing khi tổng cầu vượt `R_max`
  - `equilibrium` — Backward Induction + Iterative Best Response kiểu Gauss–Seidel
    có giảm xóc; `provider_foc_residual` để kiểm chứng nghiệm số với Eq. 5.3
  - `baselines` — định giá tĩnh làm mốc so sánh
  - `experiments` — cầu đột biến, tính duy nhất, scalability, độ nhạy
  - `gas` — chi phí Gas kiến trúc hybrid off-chain/on-chain vs full on-chain
  - `plotting` — 6 hình kết quả
  - `cli` — `python -m stackelberg --all` chạy toàn bộ pipeline
- **92 test** (pytest), coverage 97%
- **CI** (GitHub Actions): pytest + ruff trên Python 3.10–3.12, cộng một job chạy
  lại toàn bộ pipeline và so từng chỉ số chính với `docs/RESULTS.md`
- **Tài liệu**: `METHODOLOGY`, `RESULTS`, `LIMITATIONS`, `ARCHITECTURE`,
  `EXPERIMENTS`, `REPRODUCIBILITY`, `FAQ`
- Đóng gói bằng `pyproject.toml`, entry point `stackelberg-sim`; `Dockerfile` và
  `environment.yml` cho môi trường tái lập

### Fixed

- **Bước tìm giá của Provider mắc vào vùng phẳng cầu-bằng-0.** Consumer chỉ mua từ
  Provider j khi `p_j < w_i − λ_i·d_ij`, nên với WTP thấp phần lớn khoảng tìm kiếm
  `[c_v + 0.01, c_v + 20]` có lợi nhuận phẳng bằng 0, và Brent's method có thể dừng
  ở một điểm bất kỳ trên vùng đó. Biểu hiện: ô lưới `w_i = 6, λ_i = 0.05` của
  heatmap độ nhạy trả về giá 20.93 với cầu bằng 0, trong khi giá đúng là 2.33 —
  quan hệ giá–WTP bị đảo ở toàn bộ vùng WTP thấp.

  Nay khoảng tìm kiếm bị chặn trên bởi choke price `max_i(w_i − λ_i·d_ij)`, quét
  lưới thô rồi tinh chỉnh cục bộ. Kết quả ở cấu hình cơ sở **không đổi một chữ số
  nào**: `p* = [3.4656, 4.0725, 3.6045, 3.5330, 3.5604]`, `SW = 52.6672`, hội tụ
  ở vòng 37.

### Documented

Bốn phát hiện khi kiểm chứng mô hình bằng test, chi tiết trong
[docs/LIMITATIONS.md](docs/LIMITATIONS.md):

- SW không phụ thuộc mức giá (mọi khoản `p_j·x_ij` triệt tiêu giữa hai phía), nên
  so sánh SW giữa hai cơ chế thực chất là so sánh hiệu quả phân bổ
- Eq. 5.1 không tối đa hoá Eq. 4.2 — hệ quả là thặng dư Consumer tại điểm cân bằng
  bị âm (−60.58)
- Hiệu suất tài nguyên 85–92% chỉ đạt ở dải cầu 2.0×–2.5×, cấu hình cơ sở là 43.3%
- Lợi thế SW đổi dấu khi tài nguyên bị dùng cạn, và cần M ≥ 3 mới xuất hiện

### Changed

- Chuyển bài nghiên cứu vào `paper/` và notebook vào `notebooks/`, đổi sang tên
  file dạng ASCII ngắn gọn (tiêu đề gốc ghi trong [paper/README.md](paper/README.md))

[Unreleased]: https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud/releases/tag/v1.0.0
