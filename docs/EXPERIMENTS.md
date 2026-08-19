# Thí nghiệm

Sáu thí nghiệm, mỗi cái kiểm chứng một tuyên bố của bài nghiên cứu. Kết quả số
xem [RESULTS.md](RESULTS.md); tài liệu này mô tả *thiết kế* và *cách chạy*.

Chạy tất cả:

```bash
python -m stackelberg --all
```

Chạy riêng: `--equilibrium --spike --uniqueness --scalability --gas --sensitivity`
(kết hợp được nhiều cờ). Thêm `--no-figures` nếu chỉ cần CSV, `--seed N` để đổi seed.

---

## 1. Điểm cân bằng (`--equilibrium`)

**Tuyên bố kiểm chứng:** điểm cân bằng Stackelberg tồn tại và thuật toán hội tụ tới nó.

| | |
|---|---|
| Cấu hình | M = 5, N = 12 (cấu hình cơ sở, seed 42) |
| Đầu vào | `default_config()` |
| Đo | `p*`, ma trận phân bổ `x*`, số vòng lặp, `‖Δp‖` cuối |
| Xuất | `results/equilibrium.csv`, `figures/fig1_stackelberg_equilibrium.png` |
| Thời gian | < 1 giây |

Đồng thời so sánh với baseline định giá tĩnh `p = mean(c_v) + 1.5`. Lưu ý cách đọc
con số cải thiện SW: xem [LIMITATIONS.md](LIMITATIONS.md) mục 1.

```python
from stackelberg import default_config, stackelberg_equilibrium
result = stackelberg_equilibrium(default_config(), verbose=True)
```

## 2. Biến động cầu đột biến (`--spike`)

**Tuyên bố kiểm chứng:** hệ thống giữ được hiệu suất và lợi thế SW khi cầu dao động mạnh.

| | |
|---|---|
| Biến thiên | WTP nhân hệ số 1.0×, 1.25×, 1.5×, 1.75×, 2.0×, 2.5×, 3.0× |
| Đo | giá trung bình, SW hai cơ chế, hiệu suất tài nguyên |
| Xuất | `results/demand_spike.csv`, `figures/fig2_demand_spike.png` |
| Thời gian | ~2 giây |

**Chi tiết thiết kế quan trọng:** giá tĩnh baseline được giữ **nguyên ở mức của kịch
bản gốc** khi cầu tăng. Đó chính là ý nghĩa của "tĩnh" — nhà cung cấp không kịp phản
ứng. Nếu cho baseline tự điều chỉnh theo cầu thì nó đã không còn là baseline tĩnh nữa.

Chỉ nhân `w_i` (mức sẵn sàng chi trả) mà không đổi `λ_i` hay `d_ij`: mô phỏng tình
huống cùng tập Consumer nhưng workload có giá trị cao hơn (sự kiện viral, batch
processing cuối tháng, game/dApp mới ra mắt).

## 3. Tính duy nhất (`--uniqueness`)

**Tuyên bố kiểm chứng:** điểm cân bằng là duy nhất, không phụ thuộc điểm khởi tạo.

| | |
|---|---|
| Số lần chạy | 20 |
| Điểm khởi tạo | `c_v + U(0.5, 8.0)`, seed 100 |
| Đo | trung bình, độ lệch chuẩn, hệ số biến thiên (CV) của `p*`; phân phối SW |
| Tiêu chí | CV < 1% trên mọi Provider |
| Xuất | `results/uniqueness.csv`, `figures/fig3_uniqueness.png` |
| Thời gian | ~2 giây |

Đây là kiểm chứng **thực nghiệm**, không phải chứng minh. Việc chứng minh ánh xạ
best response là co nằm trong [ROADMAP.md](../ROADMAP.md).

## 4. Khả năng mở rộng (`--scalability`)

**Tuyên bố kiểm chứng:** thuật toán chạy được ở quy mô lớn hơn.

| | |
|---|---|
| Biến thiên | M ∈ {2, 3, 5, 8, 10, 15}, N = 20 cố định |
| Đo | thời gian chạy, số vòng lặp hội tụ, Δ SW, hiệu suất |
| Xuất | `results/scalability.csv`, `figures/fig4_scalability.png` |
| Thời gian | ~1 giây |

N giữ cố định để tách riêng ảnh hưởng của M. Mỗi vòng lặp giải M bài toán tối ưu
một biến, nên kỳ vọng thời gian tăng gần tuyến tính theo M — và số vòng lặp thì
không đổi. Kết quả xác nhận cả hai.

Hai điểm cần lưu ý khi đọc bảng: với M = 2 thì Δ SW **âm**, và mức SW tuyệt đối âm
khi M lớn (vì `Σc_f` tăng theo M trong khi cầu giữ nguyên ở N = 20). Xem
[LIMITATIONS.md](LIMITATIONS.md) mục 5.

## 5. Chi phí Gas (`--gas`)

**Tuyên bố kiểm chứng:** kiến trúc hybrid tiết kiệm > 90% chi phí Gas.

| | |
|---|---|
| Kịch bản | 6 mức quy mô, (M, N) từ (3, 10) tới (20, 200) |
| Giả định | gas price 30 Gwei, ETH = $3000 |
| Đo | tổng gas và chi phí USD hai kiến trúc, tỉ lệ tiết kiệm |
| Xuất | `results/gas_cost.csv`, `figures/fig5_gas_cost.png` |
| Thời gian | tức thời (không chạy thuật toán) |

Đây là thí nghiệm **giải tích**, không mô phỏng: nó tính công thức chi phí chứ không
chạy trò chơi. Số vòng lặp hội tụ dùng làm đầu vào được lấy từ thí nghiệm 4.

Đổi giả định giá:

```python
from stackelberg import GasModel, gas_cost_table
gas_cost_table(model=GasModel(gas_price_gwei=8.0, eth_usd=4200.0))
```

Số liệu gas là ước lượng theo benchmark Ethereum, dùng để so sánh **bậc độ lớn**,
chưa phải đo thật trên testnet.

## 6. Độ nhạy (`--sensitivity`)

**Tuyên bố kiểm chứng:** giá cân bằng phản ứng đúng hướng với đặc tính Consumer.

| | |
|---|---|
| Lưới | `w_i ∈ [4, 18]` × `λ_i ∈ [0.02, 0.25]`, 10×10 = 100 kịch bản |
| Đo | giá cân bằng trung bình, SW, hiệu suất tài nguyên |
| Xuất | `results/sensitivity_price.csv`, `figures/fig6_sensitivity_heatmap.png` |
| Thời gian | ~20 giây (thí nghiệm nặng nhất) |

Trong mỗi ô lưới, **mọi** Consumer có cùng `(w_i, λ_i)`. Nhờ vậy kết quả phản ánh
riêng ảnh hưởng của hai tham số, không lẫn với tính không đồng nhất giữa các Consumer.

Lưới nhỏ hơn cho nhanh:

```python
import numpy as np
from stackelberg import default_config, sensitivity_analysis, AlgorithmConfig

sensitivity_analysis(
    default_config(),
    wi_values=np.linspace(4, 18, 4),
    lambda_values=np.linspace(0.02, 0.25, 4),
    algo=AlgorithmConfig(max_iter=150),
)
```

Heatmap ở vùng WTP thấp trong notebook gốc bị sai do lỗi số học đã sửa — xem
[LIMITATIONS.md](LIMITATIONS.md) mục 6.

---

## Thêm thí nghiệm mới

1. Viết hàm trong `src/stackelberg/experiments.py`, trả `DataFrame` hoặc dataclass
2. Viết hàm vẽ trong `plotting.py`, trả `Figure`, không gọi `plt.show()`
3. Thêm tên vào `EXPERIMENTS` trong `cli.py` và một khối `if` tương ứng
4. Viết test trong `tests/test_experiments.py` — **kiểm tính chất, không kiểm con số cụ thể**,
   trừ khi con số đó là kết quả được công bố trong [RESULTS.md](RESULTS.md)
5. Cập nhật tài liệu này và `RESULTS.md`
