# Câu hỏi thường gặp

## Về mô hình

### Vì sao Consumer lại so sánh `p_j + λ_i·d_ij` chứ không phải `p_j`?

Vì độ trễ mạng là một chi phí thật với workload điện toán. Một Provider giá rẻ nhưng
cách 50 ms có thể tệ hơn Provider đắt hơn mà cách 5 ms. Hệ số `λ_i` cho biết Consumer
i quy đổi 1 ms độ trễ thành bao nhiêu tiền. Đây là cách mô hình hoá lợi thế địa lý
của các nút biên — cũng là điều làm bài toán này khác với đấu giá cloud tập trung.

### Vì sao cần damping (α = 0.3)? Bỏ đi có sao không?

Có. Không damping, các Provider phản ứng đồng thời với nhau và giá dao động không tắt:
j hạ giá → i hạ theo → j hạ tiếp. Hệ số α = 0.3 biến phép lặp thành ánh xạ co, đổi
lấy hội tụ chậm hơn nhưng ổn định. Có thể thử `AlgorithmConfig(alpha=1.0)` để thấy.

### Vì sao thặng dư Consumer ở điểm cân bằng lại **âm**?

Đây là vấn đề thật của mô hình, không phải lỗi code. Eq. 4.2 viết lợi ích với
`ln(1 + Σ_j x_ij)` (log của tổng) nhưng Eq. 5.1 lại là nghiệm tối ưu của dạng
`Σ_j ln(1 + x_ij)` (log từng cái). Consumer mua từ mọi Provider như thể mỗi nơi cho
giá trị độc lập, trong khi giá trị thực chỉ tính trên tổng — nên trả quá nhiều.

Chi tiết và hai cách sửa: [LIMITATIONS.md](LIMITATIONS.md) mục 2.

### Vì sao hiệu suất tài nguyên chỉ 43% mà bài lại nói 85–92%?

43.3% là con số ở cấu hình cơ sở (và notebook gốc cũng in ra đúng 43.3%). Dải 85–92%
chỉ đạt khi cầu ở mức 2.0×–2.5× so với cấu hình cơ sở. Xem
[LIMITATIONS.md](LIMITATIONS.md) mục 3 — tuyên bố cần thêm điều kiện, hoặc cần hiệu
chỉnh `R_max` xuống cho khớp quy mô cầu.

### Định giá động cải thiện SW 99% hay 38%?

Mã nguồn cho +99.1% ở cấu hình cơ sở. Nhưng con số này phụ thuộc mạnh vào mức giá
tĩnh baseline được chọn, vì **SW không phụ thuộc mức giá** — mọi khoản `p_j·x_ij`
triệt tiêu giữa Consumer và Provider, nên SW chỉ còn phụ thuộc phân bổ. Baseline hiện
tại (2.43) thấp hơn chi phí xã hội biên (~4.4) nên gây tiêu dùng vượt mức, khiến
khoảng cách bị phóng đại. Xem [LIMITATIONS.md](LIMITATIONS.md) mục 1.

### Điểm cân bằng có thật sự duy nhất?

Thực nghiệm cho thấy có: 20 điểm khởi tạo ngẫu nhiên đều về cùng `p*` với hệ số biến
thiên 0.0002%. Nhưng đó là *bằng chứng*, không phải *chứng minh*. Chứng minh giải tích
(ánh xạ best response là co) chưa có — nằm trong [ROADMAP.md](../ROADMAP.md).

## Về mã nguồn

### Vì sao dùng `RandomState` mà không dùng `default_rng`?

Để tái lập chính xác dãy số của notebook gốc. Notebook dùng `np.random.seed(42)` +
`np.random.uniform(...)`; `RandomState(42)` cho đúng dãy đó, `default_rng(42)` thì
không. Đây là bẫy phổ biến khi port code NumPy cũ.

### Vì sao không giải FOC (Eq. 5.3) trực tiếp mà lại tối ưu bằng Brent?

Vì FOC dạng đóng không mô tả được ràng buộc năng lực `R_max,j`. Tối ưu trực tiếp
`U_p,j(p_j)` xử lý được cả trường hợp Provider bị chặn bởi năng lực. Hàm
`provider_foc_residual` vẫn được giữ để kiểm chứng chéo: với Provider có nghiệm nội,
sai số FOC tại nghiệm số < 0.05.

### Chạy `--all` mất bao lâu?

~30 giây, trong đó ~20 giây là thí nghiệm độ nhạy (100 kịch bản). Chạy nhanh hơn bằng
cách bỏ nó: `python -m stackelberg --equilibrium --spike --uniqueness --scalability --gas`.

### Tôi muốn đổi tham số thị trường thì làm sao?

Tạo `SystemConfig` riêng thay vì sửa `default_config()`:

```python
import numpy as np
from stackelberg import SystemConfig, stackelberg_equilibrium

config = SystemConfig(
    cv=np.array([0.5, 0.7, 0.6]),
    cf=np.array([1.0, 1.5, 1.2]),
    r_max=np.array([30.0, 40.0, 35.0]),
    wi=np.random.RandomState(0).uniform(8, 20, 15),
    lambda_i=np.full(15, 0.1),
    d_ij=np.random.RandomState(1).uniform(5, 40, (15, 3)),
)
result = stackelberg_equilibrium(config, verbose=True)
```

`SystemConfig` kiểm tra shape lúc khởi tạo nên sai chiều báo lỗi ngay.

### Có dataset thật không?

Không. Mọi tham số là số sinh ngẫu nhiên trong khoảng hợp lý. Kết quả kiểm chứng
*tính chất của mô hình*, không dự báo thị trường thật. Xem
[REPRODUCIBILITY.md](REPRODUCIBILITY.md) mục "Giới hạn".

### Số liệu Gas lấy từ đâu?

Ước lượng theo benchmark Ethereum công khai, chưa deploy và đo thật trên testnet. Dùng
để so sánh bậc độ lớn giữa hai kiến trúc. Đo thật nằm trong [ROADMAP.md](../ROADMAP.md).

### Kết quả tôi chạy khác với trong `RESULTS.md`?

Xem mục "Nếu kết quả không trùng" trong [REPRODUCIBILITY.md](REPRODUCIBILITY.md).
Nguyên nhân thường gặp: đổi seed, hoặc phiên bản NumPy/SciPy quá cũ.

## Về việc sử dụng

### Tôi dùng được mã nguồn này cho nghiên cứu của mình không?

Được — mã nguồn theo giấy phép MIT. Nếu dùng, vui lòng trích dẫn theo
[CITATION.cff](../CITATION.cff). Bài nghiên cứu (PDF/DOCX) thuộc bản quyền tác giả,
không nằm trong phạm vi MIT.

### Tôi muốn báo lỗi hoặc góp ý?

Mở [issue](https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud/issues).
Nếu muốn gửi code, xem [CONTRIBUTING.md](../CONTRIBUTING.md).

### Có DOI để trích dẫn không?

Chưa. Việc đặt DOI qua Zenodo nằm trong [ROADMAP.md](../ROADMAP.md) v1.4. Hiện tại
trích dẫn bằng URL repo và tag phiên bản.
