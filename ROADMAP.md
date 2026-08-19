# Roadmap

Kế hoạch phát triển tiếp theo, ưu tiên từ trên xuống. Mỗi mục ghi rõ *vì sao* cần
làm, không chỉ *làm gì*.

## v1.1 — Xử lý các vấn đề mô hình đã phát hiện

Bốn điểm trong [docs/LIMITATIONS.md](docs/LIMITATIONS.md) cần được giải quyết ở
tầng mô hình, không chỉ ghi nhận:

- [ ] **Thống nhất Eq. 4.2 và Eq. 5.1.** Chọn một trong hai hướng đã nêu (giữ dạng
      lợi ích tách được, hoặc chuyển sang best response single-sourcing) rồi chạy
      lại toàn bộ thí nghiệm. Hàm `consumer_best_response_single_source` và
      `consumer_utility_separable` đã có sẵn để so sánh định lượng.
- [ ] **Thêm baseline theo chi phí xã hội biên** `p_j = c_v,j + E[λ_i·d_ij]`. Baseline
      tĩnh hiện tại (2.43) thấp hơn chi phí xã hội biên (~4.4) nên gây tiêu dùng vượt
      mức; con số "+99.1%" vì thế phản ánh baseline được chọn hơn là chất lượng
      thuật toán.
- [ ] **Hiệu chỉnh `R_max` theo quy mô cầu** để hiệu suất ở cấu hình cơ sở nằm trong
      dải 85–92% mà bài nêu, thay vì chỉ đạt ở chế độ cầu 2.0×–2.5×.
- [ ] **Bổ sung chỉ số ngoài SW** (lợi nhuận Provider, tô khan hiếm, tín hiệu đầu tư
      mở rộng năng lực) để lập luận không sụp khi tài nguyên bị dùng cạn.

## v1.2 — Mở rộng cơ chế

- [ ] **Cơ chế rationing khác** thay cho chia tỉ lệ đều: ưu tiên theo giá đặt, hoặc
      đấu giá. Cách chia hiện tại giữ nguyên cả các cặp Consumer–Provider có độ trễ
      lớn, nên chưa hiệu quả.
- [ ] **Ràng buộc tham gia tự nguyện** (individual rationality): chỉ nhận điểm cân
      bằng khi mọi Consumer có `U_c,i ≥ 0`.
- [ ] **Cân bằng động nhiều chu kỳ**: hiện mỗi lần chạy là một chu kỳ tĩnh; cầu
      đột biến được mô phỏng bằng cách chạy lại từ đầu chứ không phải theo thời gian.
- [ ] **Provider gia nhập/rút khỏi thị trường** tuỳ theo lợi nhuận có bù được `c_f`.

## v1.3 — Kiểm chứng tầng blockchain

Mô hình Gas hiện dùng số liệu ước lượng theo benchmark, chưa phải đo thật:

- [ ] Viết smart contract escrow + verifier mẫu, đo gas thật trên testnet
- [ ] Đo chi phí sinh proof off-chain (thời gian, RAM) — phần này hiện chưa mô hình hoá
- [ ] So sánh với rollup (Optimism/Arbitrum) chứ không chỉ L1

## v1.4 — Chất lượng công trình

- [ ] Đặt DOI qua Zenodo, cập nhật badge và `CITATION.cff`
- [ ] Kiểm chứng hội tụ bằng lý thuyết (chứng minh ánh xạ co), thay vì chỉ bằng
      thực nghiệm 20 điểm khởi tạo
- [ ] Benchmark quy mô lớn (M ≥ 50, N ≥ 500) để kiểm tính mở rộng thật sự
- [ ] Bổ sung type checking (mypy) vào CI

## Không nằm trong kế hoạch

Ghi lại để tránh mở rộng phạm vi:

- **Dataset thật**: mọi tham số hiện là số sinh ngẫu nhiên có kiểm soát seed. Nếu
  có log giá/độ trễ thật từ một mạng DePIN thì sẽ thêm `data/`, còn lại giữ nguyên.
- **Web dashboard / API**: đây là repo nghiên cứu, không phải sản phẩm.
- **Đóng gói lên PyPI**: chưa có nhu cầu; cài từ Git là đủ.
