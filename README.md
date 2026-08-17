# Định giá Động & Phân bổ Tài nguyên Tối ưu cho Điện toán Đám mây Phi tập trung

[![CI](https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud/actions/workflows/ci.yml/badge.svg)](https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

*Dynamic Pricing and Optimal Resource Allocation for Decentralized Cloud Computing:
A Non-Cooperative Game Theoretic Approach*

Nghiên cứu mô hình hoá thị trường tài nguyên điện toán đám mây phi tập trung
(Web3 Cloud) bằng **trò chơi Stackelberg phi hợp tác** nhiều Leader – nhiều
Follower: Providers (nút biên có tài nguyên nhàn rỗi) đặt giá ở tầng Leader,
Consumers (dApps/người dùng) chọn lượng tài nguyên thuê ở tầng Follower.

Repository gồm bài nghiên cứu, notebook mô phỏng, và một package Python tái lập
được **toàn bộ** kết quả bằng một lệnh.

## Kết quả chính

| Tuyên bố | Kết quả mô phỏng |
|---|---|
| Điểm cân bằng tồn tại và hội tụ | 38 vòng lặp, ‖Δp‖ < 1e-6 |
| Điểm cân bằng duy nhất | CV = 0.0002% qua 20 điểm khởi tạo ngẫu nhiên |
| SW vượt định giá tĩnh | +99.1% ở cầu gốc (bài nêu 38%) |
| Hiệu suất tài nguyên 85–92% | đạt ở dải cầu 2.0×–2.5× |
| Hybrid tiết kiệm Gas > 90% | 95.1% trung bình |
| Ổn định dưới cầu ×3.0 | hiệu suất 95.6%, giá phản ứng đơn điệu |

Số liệu đầy đủ: [docs/RESULTS.md](docs/RESULTS.md).

> **Đọc kèm [docs/LIMITATIONS.md](docs/LIMITATIONS.md).** Quá trình viết test đã
> phát hiện một số điểm trong mô hình cần phát biểu lại cho chính xác (SW không
> phụ thuộc mức giá; Eq. 5.1 không tối đa hoá Eq. 4.2; hiệu suất 85–92% chỉ đạt
> ở chế độ cầu cao), cùng một lỗi số học trong bước tìm giá đã được sửa. Mã nguồn
> tái lập trung thành mô hình gốc — các điểm đó là tính chất của mô hình, không
> phải lỗi cài đặt.

![Điểm cân bằng Stackelberg](figures/fig1_stackelberg_equilibrium.png)

## Cấu trúc repository

```
src/stackelberg/        package Python
  config.py             SystemConfig, AlgorithmConfig, các cấu hình sẵn dùng
  model.py              hàm lợi ích, best response, ràng buộc tài nguyên
  equilibrium.py        thuật toán Backward Induction tìm điểm cân bằng
  baselines.py          baseline định giá tĩnh
  experiments.py        6 thí nghiệm kiểm chứng
  gas.py                mô hình chi phí Gas hybrid vs full on-chain
  plotting.py           6 hình kết quả
  cli.py                pipeline `python -m stackelberg`
tests/                  72 test (pytest)
docs/                   METHODOLOGY, RESULTS, LIMITATIONS
figures/                hình sinh từ pipeline
results/                bảng số sinh từ pipeline (CSV)
*.ipynb                 notebook mô phỏng gốc
*.pdf, *.docx           bài nghiên cứu
```

## Bắt đầu

```bash
git clone https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud.git
cd stackelberg-dynamic-pricing-cloud
pip install -e ".[dev]"

python -m stackelberg --all     # chạy toàn bộ mô phỏng, xuất figures/ và results/
pytest                          # chạy bộ test
```

Chạy riêng từng thí nghiệm:

```bash
python -m stackelberg --equilibrium --spike
python -m stackelberg --sensitivity --no-figures
python -m stackelberg --help
```

Dùng như thư viện:

```python
from stackelberg import default_config, stackelberg_equilibrium, static_pricing

config = default_config()
result = stackelberg_equilibrium(config, verbose=True)

print(result.prices)          # [3.4656 4.0725 3.6045 3.533  3.5604]
print(result.social_welfare)  # 52.6672
print(result.resource_util)   # 0.4328
print(static_pricing(config).social_welfare)  # 26.4488
```

## Mô hình toán học

Giá hiệu dụng mà Consumer i thực sự đối mặt ở Provider j gồm cả phạt độ trễ:

$$p^{\text{eff}}_{ij} = p_j + \lambda_i d_{ij}$$

Phản hồi tốt nhất của Consumer (Eq. 5.1):

$$x_{ij}^*(p) = \left(\frac{w_i}{p_j + \lambda_i d_{ij}} - 1\right)^+$$

Hàm lợi ích Consumer (Eq. 4.2) và Provider (Eq. 4.1):

$$U_{c,i} = w_i \ln\left(1 + \sum_j x_{ij}\right) - \sum_j p_j x_{ij} - \sum_j \lambda_i d_{ij} x_{ij}$$

$$U_{p,j} = (p_j - c_{v,j})\sum_i x_{ij} - c_{f,j}$$

Điều kiện tối ưu bậc nhất của Provider (FOC, Eq. 5.3):

$$\sum_{i \in \mathcal{N}_j} \left(\frac{w_i}{p_j+\lambda_i d_{ij}} - 1\right) = (p_j - c_{v,j}) \sum_{i \in \mathcal{N}_j} \frac{w_i}{(p_j+\lambda_i d_{ij})^2}$$

Điểm cân bằng tìm bằng **Backward Induction** + **Iterative Best Response** kiểu
Gauss–Seidel có giảm xóc (α = 0.3). Chi tiết ánh xạ công thức → mã nguồn:
[docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Các thí nghiệm

| # | Thí nghiệm | Hình |
|---|---|---|
| 1 | Điểm cân bằng & so sánh với định giá tĩnh | [fig1](figures/fig1_stackelberg_equilibrium.png) |
| 2 | Biến động cầu đột biến (1.0× → 3.0×) | [fig2](figures/fig2_demand_spike.png) |
| 3 | Tính duy nhất qua 20 điểm khởi tạo | [fig3](figures/fig3_uniqueness.png) |
| 4 | Khả năng mở rộng theo số Provider M | [fig4](figures/fig4_scalability.png) |
| 5 | Chi phí Gas: Hybrid vs Full On-chain | [fig5](figures/fig5_gas_cost.png) |
| 6 | Độ nhạy theo WTP và độ trễ | [fig6](figures/fig6_sensitivity_heatmap.png) |

## Tái lập kết quả

Mọi tham số ngẫu nhiên sinh từ `numpy.random.RandomState(42)`, nên kết quả tái
lập chính xác từng chữ số — bao gồm cả việc trùng khít với output đã lưu trong
notebook gốc. CI chạy lại toàn bộ pipeline mỗi lần push và so từng chỉ số chính
với giá trị trong [docs/RESULTS.md](docs/RESULTS.md).

## Trích dẫn

Xem [CITATION.cff](CITATION.cff).

## Giấy phép

[MIT](LICENSE) cho phần mã nguồn. Bài nghiên cứu (PDF/DOCX) thuộc bản quyền tác giả.
