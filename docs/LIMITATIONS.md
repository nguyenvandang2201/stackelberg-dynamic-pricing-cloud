# Giới hạn của mô hình và các phát hiện khi kiểm chứng bằng mã nguồn

Tài liệu này ghi lại những điểm mà **kết quả mô phỏng không hoàn toàn ủng hộ**
phát biểu trong bài viết, cùng nguyên nhân toán học. Mã nguồn trong `src/` tái
lập trung thành mô hình của bài nghiên cứu (đối chiếu từng chữ số với notebook),
nên các điểm dưới đây là tính chất của *mô hình*, không phải lỗi cài đặt.

Mỗi mục đều có test tương ứng trong `tests/` để không bị bỏ sót về sau.

---

## 1. Lợi ích xã hội không phụ thuộc mức giá

Thay hàm lợi ích Consumer (Eq. 4.2) và Provider (Eq. 4.1) vào SW = Σ U_c,i + Σ U_p,j,
mọi khoản thanh toán p_j·x_ij triệt tiêu (Consumer trả bao nhiêu thì Provider thu
đúng bấy nhiêu):

```
SW = Σ_i w_i·ln(1 + x_i) − Σ_ij λ_i·d_ij·x_ij − Σ_ij c_v,j·x_ij − Σ_j c_f,j
```

SW chỉ còn phụ thuộc **ma trận phân bổ x**, không phụ thuộc **p**. Vì vậy câu
"định giá động cải thiện SW 38%" cần đọc là: *cơ chế định giá động dẫn tới một
phân bổ hiệu quả hơn*, chứ không phải bản thân mức giá tạo ra giá trị. Giá chỉ
là phương tiện điều tiết lượng.

Kéo theo: mức giá tĩnh baseline quyết định phần lớn con số cải thiện. Baseline
hiện tại là `mean(c_v) + 1.5 = 2.43`, trong khi chi phí xã hội biên thực sự của
một đơn vị tài nguyên là `c_v,j + λ_i·d_ij ≈ 1.0 + 3.4 ≈ 4.4`. Giá tĩnh thấp hơn
chi phí xã hội biên gây **tiêu dùng vượt mức**: SW tĩnh = 26.45 so với 52.67 của
Stackelberg (+99.1%) — cải thiện lớn hơn cả con số 38% trong bài, nhưng lý do là
baseline được đặt quá thấp, không phải vì thuật toán mạnh hơn như vậy.

> Test: `tests/test_model.py::test_social_welfare_independent_of_prices_given_allocation`

**Khuyến nghị:** để con số cải thiện có ý nghĩa kinh tế, nên báo cáo thêm baseline
định giá theo chi phí xã hội biên (`p_j = c_v,j + E[λ_i·d_ij]`) hoặc baseline
tối ưu hoá SW trực tiếp, thay vì chỉ một mức giá tĩnh chọn thủ công.

---

## 2. Eq. 5.1 không phải nghiệm tối ưu của Eq. 4.2

Eq. 4.2 viết giá trị của Consumer là `w_i·ln(1 + Σ_j x_ij)` — log của **tổng**
lượng tài nguyên thuê. Nhưng Eq. 5.1 lại cho

```
x_ij* = max(0, w_i/(p_j + λ_i·d_ij) − 1)   cho MỌI j
```

Đây là điều kiện bậc nhất của hàm **tách được** `Σ_j [w_i·ln(1 + x_ij) − (p_j + λ_i·d_ij)·x_ij]`,
tức mỗi Provider có một hàm log riêng. Với log của tổng, phần giá trị chỉ phụ
thuộc Σ_j x_ij nên nghiệm KKT đúng là **dồn hết cầu vào Provider có giá hiệu dụng
nhỏ nhất** (single-sourcing):

```
j* = argmin_j (p_j + λ_i·d_ij),   x_ij* = max(0, w_i/p_eff,j* − 1) tại j*, còn lại 0
```

Hệ quả định lượng tại điểm cân bằng của cấu hình cơ sở:

| | Consumer #2 |
|---|---|
| U_c theo Eq. 4.2, dùng best response Eq. 5.1 | **−11.67** |
| U_c theo Eq. 4.2, nếu chỉ mua từ Provider rẻ nhất | **+8.06** |

Đây chính là lý do **tổng thặng dư Consumer tại điểm cân bằng bị âm (−60.58)** —
con số này xuất hiện ngay trong output của notebook gốc. Một Consumer duy lý sẽ
không tham gia thị trường ở trạng thái đó, nên điểm cân bằng tìm được không thoả
điều kiện tham gia tự nguyện (individual rationality).

> Test: `tests/test_model.py::test_paper_best_response_optimises_separable_utility`
> và `::test_paper_best_response_is_dominated_under_eq42`

**Khuyến nghị:** chọn một trong hai hướng và viết lại cho nhất quán:

1. **Giữ Eq. 5.1** → sửa Eq. 4.2 thành `Σ_j w_i·ln(1 + x_ij)`. Diễn giải: Consumer
   chạy các workload độc lập trên từng Provider, mỗi workload có giá trị giảm dần
   riêng. Đây là cách đọc khớp với toàn bộ số liệu hiện có.
2. **Giữ Eq. 4.2** → thay Eq. 5.1 bằng nghiệm single-sourcing. Khi đó bài toán của
   Leader trở thành cạnh tranh Bertrand có phân biệt theo độ trễ, và kết quả số
   sẽ khác hoàn toàn (cần chạy lại mọi thí nghiệm).

Hàm `consumer_best_response_single_source` và `consumer_utility_separable` trong
`src/stackelberg/model.py` có sẵn để đối chiếu hai hướng này. Pipeline mặc định
vẫn dùng Eq. 5.1 để tái lập đúng số liệu đã công bố.

---

## 3. Hiệu suất tài nguyên 85–92% chỉ đạt ở chế độ cầu cao

Bài viết nêu hiệu suất duy trì 85–92%. Ở **cấu hình cơ sở**, hiệu suất tại điểm
cân bằng là **43.3%** (chính con số notebook in ra, cùng dòng `📌 Hiệu suất TN: 43.3%`
tức phép kiểm trong notebook đã không đạt). Vùng 85–92% chỉ xuất hiện khi cầu tăng:

| Hệ số cầu | 1.0× | 1.5× | 2.0× | 2.5× | 3.0× |
|---|---|---|---|---|---|
| Hiệu suất (động) | 43.3% | 64.6% | 83.3% | 90.9% | 95.6% |

> Test: `tests/test_experiments.py::test_utilization_reaches_target_band_only_under_high_demand`

**Khuyến nghị:** phát biểu lại kèm điều kiện, ví dụ "duy trì 85–92% trong dải cầu
2.0×–2.5× so với cấu hình cơ sở", hoặc hiệu chỉnh `R_max` xuống cho khớp quy mô
cầu của cấu hình cơ sở.

---

## 4. Lợi thế SW mất đi khi tài nguyên bị dùng cạn

Do mục 1, khi cầu đủ lớn để giá tĩnh làm bão hoà toàn bộ tài nguyên (100% từ mức
cầu 1.75×), phân bổ của định giá tĩnh đạt trần vật lý, còn markup của Stackelberg
vẫn kìm cầu ở ~96%. Lợi thế SW do đó giảm dần rồi đổi dấu:

| Hệ số cầu | 1.0× | 1.5× | 2.0× | 2.5× | 3.0× |
|---|---|---|---|---|---|
| Δ SW (động vs tĩnh) | +99.1% | +36.2% | +6.5% | −0.7% | −2.6% |

> Test: `tests/test_experiments.py::test_static_catches_up_when_capacity_saturates`

Điều này **không** phủ định giá trị của định giá động: ở chế độ bão hoà, giá tĩnh
đạt SW cao hơn nhưng bằng cách phục vụ cầu vượt mức mà không thu được tô khan
hiếm, nên lợi nhuận Provider và tín hiệu đầu tư mở rộng năng lực đều kém hơn. Đó
là lập luận cần bổ sung vào bài, thay vì chỉ so sánh một chỉ số SW.

---

## 5. Lợi thế SW cần đủ mức cạnh tranh

Trong phân tích scalability (N = 20 cố định), với **M = 2** thì Δ SW = **−6.6%**:
hai Provider đặt markup độc quyền nhóm kìm cầu xuống dưới cả mức của giá tĩnh.
Từ M = 3 trở lên cạnh tranh kéo giá về gần chi phí và lợi thế xuất hiện.

> Test: `tests/test_experiments.py::test_welfare_gain_needs_enough_competition`

Cũng lưu ý: SW trong bảng scalability âm khi M lớn vì tổng chi phí cố định Σc_f
tăng theo M trong khi cầu giữ nguyên ở N = 20 — so sánh Δ SW giữa hai cơ chế vẫn
hợp lệ, nhưng mức SW tuyệt đối ở các dòng đó không nên đọc như phúc lợi thực.

---

## 6. Lỗi số học đã sửa: vùng phẳng cầu-bằng-0

Notebook giải bài toán của Leader bằng `minimize_scalar(method="bounded")` trên
khoảng `[c_v,j + 0.01, c_v,j + 20]`. Consumer chỉ mua khi `p_j < w_i − λ_i·d_ij`,
nên với WTP thấp phần lớn khoảng tìm kiếm có lợi nhuận **phẳng bằng 0**, và
Brent's method có thể dừng lại ở một điểm bất kỳ trên vùng phẳng đó.

Biểu hiện: ở ô lưới `w_i = 6, λ_i = 0.05` của heatmap độ nhạy, giá "tối ưu" trả
về là **20.93** (sát biên trên) với cầu bằng 0 — trong khi giá đúng là **2.33**.
Quan hệ giá–WTP trong heatmap vì thế bị đảo ở vùng WTP thấp.

Bản cài đặt trong `src/` chặn khoảng tìm kiếm bằng *choke price*
`max_i(w_i − λ_i·d_ij)`, quét lưới thô rồi tinh chỉnh cục bộ. Kết quả ở cấu hình
cơ sở **không đổi một chữ số nào** so với notebook (p\* = [3.4656, 4.0725, 3.6045,
3.5330, 3.5604], SW = 52.6672, hội tụ ở vòng 37), nhưng vùng WTP thấp của heatmap
giờ mới đúng.

> Test: `tests/test_equilibrium.py::test_low_wtp_does_not_produce_spurious_high_price`,
> `::test_optimal_price_stays_below_choke_price`, `::test_equilibrium_price_increases_with_wtp`

**Khuyến nghị:** nếu Hình 6 (heatmap độ nhạy) đã đưa vào bài, cần vẽ lại bằng
`python -m stackelberg --sensitivity`.
