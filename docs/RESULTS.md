# Kết quả mô phỏng

Mọi số liệu dưới đây sinh từ `python -m stackelberg --all` với seed 42, và trùng
khít với output đã lưu trong notebook. Bảng đầy đủ ở `results/*.csv`.

## 1. Điểm cân bằng Stackelberg (cấu hình cơ sở M = 5, N = 12)

| Provider | c_v | p\* | Markup | Cầu | R_max | Hiệu suất |
|---|---|---|---|---|---|---|
| P1 | 0.80 | 3.4656 | 2.6656 | 10.39 | 20 | 52.0% |
| P2 | 1.00 | 4.0725 | 3.0725 | 6.10 | 25 | 24.4% |
| P3 | 0.90 | 3.6045 | 2.7045 | 10.78 | 22 | 49.0% |
| P4 | 1.10 | 3.5330 | 2.4330 | 11.17 | 18 | 62.1% |
| P5 | 0.85 | 3.5604 | 2.7104 | 8.73 | 24 | 36.4% |

Hội tụ sau **38 vòng lặp**, ‖Δp‖ cuối = 9.29e-07.

Nhận xét: P2 có chi phí biến đổi cao nhất *và* độ trễ trung bình lớn nhất tới
nhóm Consumer, nên tuy đặt giá cao nhất lại bán được ít nhất — đúng cơ chế giá
hiệu dụng `p_j + λ_i·d_ij`.

## 2. So sánh với định giá tĩnh

| Chỉ số | Tĩnh (p = 2.43) | Stackelberg | Δ |
|---|---|---|---|
| Giá trung bình | 2.4300 | 3.6472 | — |
| Lợi ích xã hội | 26.4488 | 52.6672 | **+99.1%** |
| Lợi nhuận Provider | 98.3965 | 113.2469 | +15.1% |
| Thặng dư Consumer | −71.9477 | −60.5796 | — |
| Hiệu suất tài nguyên | 68.4% | 43.3% | −25.1 điểm |

Hai con số cần đọc cẩn thận, chi tiết ở [LIMITATIONS.md](LIMITATIONS.md):

- **+99.1%** lớn hơn con số 38% trong bài, nhưng phần lớn do baseline tĩnh 2.43
  thấp hơn chi phí xã hội biên (~4.4) nên gây tiêu dùng vượt mức (mục 1).
- **Thặng dư Consumer âm** là hệ quả của mâu thuẫn Eq. 4.2 ↔ Eq. 5.1 (mục 2).

## 3. Biến động cầu đột biến

| Hệ số cầu | Giá động | SW động | SW tĩnh | Δ SW | Util động | Util tĩnh |
|---|---|---|---|---|---|---|
| 1.00× | 3.647 | 52.67 | 26.45 | +99.1% | 43.3% | 68.4% |
| 1.25× | 4.227 | 91.77 | 54.79 | +67.5% | 54.5% | 87.5% |
| 1.50× | 4.777 | 137.65 | 101.04 | +36.2% | 64.6% | 96.2% |
| 1.75× | 5.227 | 188.62 | 159.44 | +18.3% | 75.6% | 100.0% |
| 2.00× | 5.764 | 243.51 | 228.57 | +6.5% | 83.3% | 100.0% |
| 2.50× | 7.204 | 366.03 | 368.78 | −0.7% | 90.9% | 100.0% |
| 3.00× | 8.739 | 497.31 | 510.37 | −2.6% | 95.6% | 100.0% |

Giá động phản ứng đơn điệu với cầu (3.65 → 8.74) và hiệu suất tăng đều mà không
bao giờ vượt trần. Vùng 85–92% mà bài nêu tương ứng dải cầu **2.0×–2.5×**.

## 4. Tính duy nhất của điểm cân bằng

20 điểm khởi tạo ngẫu nhiên `c_v + U(0.5, 8.0)`:

| | Giá trị |
|---|---|
| p\* trung bình | [3.46561, 4.07251, 3.60450, 3.53297, 3.56045] |
| Độ lệch chuẩn | ~7e-06 trên mọi Provider |
| CV lớn nhất | **0.0002%** |
| SW | 52.6673 ± 3.59e-05 |

Kết luận: điểm cân bằng là duy nhất trong phạm vi sai số số học — thuật toán không
phụ thuộc điểm khởi tạo.

## 5. Khả năng mở rộng (N = 20 cố định)

| M | Vòng lặp | Thời gian | Δ SW | Util động |
|---|---|---|---|---|
| 2 | 36 | 0.041 s | −6.6% | 50.7% |
| 3 | 37 | 0.061 s | +4.3% | 59.0% |
| 5 | 35 | 0.094 s | +93.0% | 38.6% |
| 8 | 37 | 0.171 s | +101.0% | 43.1% |
| 10 | 38 | 0.219 s | +75.7% | 54.0% |
| 15 | 40 | 0.360 s | +49.9% | 66.2% |

Hai điểm quan trọng:

- **Số vòng lặp gần như không đổi (35–40)** khi M tăng 7.5 lần — độ phức tạp nằm
  ở chi phí mỗi vòng (M bài toán tối ưu một biến), không ở số vòng. Thời gian
  tăng gần tuyến tính theo M.
- **M = 2 cho Δ SW âm**: cần đủ mức cạnh tranh để định giá động có lợi thế
  (xem [LIMITATIONS.md](LIMITATIONS.md) mục 5).

## 6. Chi phí Gas: Hybrid vs Full On-chain

Gas price 30 Gwei, ETH = $3000.

| M | N | Full on-chain | Hybrid | Tiết kiệm |
|---|---|---|---|---|
| 3 | 10 | $3,429 | $72 | 97.9% |
| 5 | 20 | $4,680 | $139 | 97.0% |
| 8 | 30 | $6,309 | $207 | 96.7% |
| 10 | 50 | $7,695 | $342 | 95.6% |
| 15 | 100 | $10,260 | $679 | 93.4% |
| 20 | 200 | $13,860 | $1,354 | 90.2% |

Trung bình **95.1%**, xác nhận tuyên bố "> 90%".

Cơ chế: chi phí hybrid tỉ lệ với **số Consumer** (khoá + giải ngân escrow) và một
khoản verify zk-SNARK **cố định 50,000 gas**, hoàn toàn độc lập với số vòng lặp
của thuật toán. Chi phí full on-chain ngược lại tỉ lệ với số vòng lặp — mà theo
mục 5, số vòng lặp lại khá ổn định, nên tỉ lệ tiết kiệm *giảm* nhẹ khi N tăng
(97.9% → 90.2%): điểm mạnh của kiến trúc lai là chặn được chi phí *tính toán*, còn
chi phí *settlement* theo từng Consumer vẫn phải trả.

## 7. Độ nhạy theo WTP và độ trễ

Lưới 10×10, w_i ∈ [4, 18], λ_i ∈ [0.02, 0.25]. Giá cân bằng nằm trong
**[1.354, 5.910]**, tăng theo w_i và giảm theo λ_i — Provider phải bù cho phần
phạt độ trễ mà Consumer chịu.

Lưu ý: hình heatmap trong bản notebook gốc bị sai ở vùng WTP thấp do lỗi số học
đã nêu ở [LIMITATIONS.md](LIMITATIONS.md) mục 6; bản trong `figures/` đã đúng.

## Tổng kết đối chiếu với tuyên bố của bài

| Tuyên bố | Kết quả | Trạng thái |
|---|---|---|
| Điểm cân bằng tồn tại và hội tụ | 38 vòng lặp, ‖Δp‖ < 1e-6 | Đạt |
| Điểm cân bằng duy nhất | CV = 0.0002% qua 20 inits | Đạt |
| SW vượt định giá tĩnh ≥ 38% | +99.1% ở cầu gốc | Đạt, nhưng phụ thuộc baseline (mục 1) |
| Hiệu suất tài nguyên 85–92% | 43.3% ở cầu gốc; 85–92% ở cầu 2.0×–2.5× | Đạt có điều kiện (mục 3) |
| Hybrid tiết kiệm Gas > 90% | 95.1% trung bình | Đạt |
| Ổn định dưới cầu ×3.0 | Util 95.6%, giá phản ứng đơn điệu | Đạt |
