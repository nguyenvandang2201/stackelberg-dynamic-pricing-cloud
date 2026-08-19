# Kiến trúc

Tài liệu này mô tả hai tầng kiến trúc: **hệ thống** được nghiên cứu (nền tảng đám
mây phi tập trung), và **mã nguồn** mô phỏng nó.

## 1. Kiến trúc hệ thống được nghiên cứu

### Ba lớp

```
┌─────────────────────────────────────────────────────────────┐
│  LỚP NGƯỜI DÙNG                                             │
│  N Consumers (dApps, workload) — Followers                  │
│  quan sát giá p → chọn lượng tài nguyên x_ij                │
└────────────────────────┬────────────────────────────────────┘
                         │ giá hiệu dụng p_j + λ_i·d_ij
┌────────────────────────┴────────────────────────────────────┐
│  LỚP CUNG ỨNG                                               │
│  M Providers (nút biên có tài nguyên nhàn rỗi) — Leaders     │
│  đặt giá p_j, bị chặn bởi năng lực R_max,j                  │
└────────────────────────┬────────────────────────────────────┘
                         │ kết quả phân bổ cần được thanh toán
┌────────────────────────┴────────────────────────────────────┐
│  LỚP THANH TOÁN (blockchain)                                │
│  Escrow + verify zk-SNARK proof                             │
└─────────────────────────────────────────────────────────────┘
```

Điểm cốt lõi của mô hình nằm ở mũi tên thứ nhất: Consumer không so sánh giá thuần
mà so sánh **giá hiệu dụng** `p_j + λ_i·d_ij`. Một Provider ở xa phải hạ giá mới
cạnh tranh được với Provider ở gần — đó là cách mô hình hoá lợi thế địa lý của các
nút biên.

### Kiến trúc lai Off-chain/On-chain

Đây là lựa chọn thiết kế then chốt (Chương 3.2), và là điều mô hình Gas trong
`gas.py` kiểm chứng:

| | Off-chain | On-chain |
|---|---|---|
| Chạy vòng lặp tìm điểm cân bằng | ✔ | |
| Sinh zk-SNARK proof cho kết quả | ✔ | |
| Verify proof | | ✔ (50,000 gas, **cố định**) |
| Khoá và giải ngân escrow | | ✔ (75,000 gas mỗi Consumer) |

Hệ quả định lượng: chi phí on-chain **độc lập hoàn toàn với số vòng lặp** của thuật
toán. Nếu chạy full on-chain, mỗi bước lặp tốn ~800,000 gas, và số vòng lặp lại
tăng theo quy mô — chi phí bùng nổ. Xem [RESULTS.md](RESULTS.md) mục 6.

Điểm cần lưu ý: cách này chuyển bài toán từ "tin vào tính toán" sang "tin vào
proof". Chi phí sinh proof off-chain (thời gian, RAM) hiện **chưa** được mô hình
hoá — xem [ROADMAP.md](../ROADMAP.md).

## 2. Kiến trúc mã nguồn

### Sơ đồ phụ thuộc

```
        config.py          (không phụ thuộc gì trong package)
           │
           ▼
        model.py           hàm lợi ích, best response, rationing
           │
           ├──────────────┬──────────────┐
           ▼              ▼              ▼
     equilibrium.py   baselines.py     gas.py   (độc lập với model)
           │              │              │
           └──────┬───────┘              │
                  ▼                      │
           experiments.py                │
                  │                      │
                  └──────┬───────────────┘
                         ▼
                    plotting.py
                         │
                         ▼
                      cli.py
```

Phụ thuộc chỉ đi một chiều, không có vòng. `gas.py` cố ý không phụ thuộc `model.py`:
nó mô hình chi phí giao dịch blockchain, một bài toán tách rời hẳn với trò chơi
định giá — chỉ nhận *số vòng lặp* làm tham số đầu vào.

### Trách nhiệm từng module

| Module | Trách nhiệm | Không làm gì |
|---|---|---|
| `config.py` | Gói tham số + validate shape | Không tính toán |
| `model.py` | Công thức thuần, không trạng thái | Không lặp, không tối ưu |
| `equilibrium.py` | Vòng lặp tìm nghiệm | Không vẽ, không in bảng |
| `baselines.py` | Cơ chế so sánh | Không biết gì về Stackelberg |
| `experiments.py` | Ghép thành kịch bản, trả DataFrame | Không vẽ hình |
| `plotting.py` | Nhận kết quả → `Figure` | Không tính toán, không `plt.show()` |
| `cli.py` | Điều phối, in bảng, ghi file | Không chứa logic mô hình |

Ranh giới đáng chú ý nhất là giữa `experiments.py` và `plotting.py`: thí nghiệm trả
`DataFrame`, hàm vẽ nhận `DataFrame`. Nhờ vậy chạy được thí nghiệm mà không cần
matplotlib (`--no-figures`), và test hình vẽ được mà không phải chạy lại thí nghiệm nặng.

### Kiểu dữ liệu xuyên suốt

| Ký hiệu | Shape | Ý nghĩa |
|---|---|---|
| `prices`, `cv`, `cf`, `r_max` | `(M,)` | Đại lượng theo Provider |
| `wi`, `lambda_i` | `(N,)` | Đại lượng theo Consumer |
| `d_ij`, `x_matrix` | `(N, M)` | Đại lượng theo cặp |

Quy ước bất biến: **chiều Consumer luôn đi trước chiều Provider**. Mọi hàm nhận
`x_matrix` đều mong `(N, M)`; `SystemConfig` kiểm tra điều này lúc khởi tạo nên sai
shape báo lỗi ngay chỗ tạo cấu hình, không phải ở giữa vòng lặp.

### Quyết định thiết kế và lý do

**Dataclass thay vì dict cho kết quả.** `EquilibriumResult` phơi ra
`social_welfare`, `resource_util`… dạng property đọc từ phần tử cuối của lịch sử.
Notebook gốc dùng `history['social_welfare'][-1]` rải rác khắp nơi; gói lại giúp
đổi cách lưu lịch sử mà không phải sửa nơi dùng.

**Best response vector hoá.** `all_consumers_response` tính cả ma trận `(N, M)` bằng
broadcasting thay vì lặp `N` lần. Hàm này bị gọi ~64 lần mỗi bước tìm giá, nhân với
M Provider, nhân với số vòng lặp — nên đây là điểm nóng thật sự của pipeline.

**`RandomState` thay vì `default_rng`.** Chủ ý dùng RNG kiểu cũ để tái lập chính xác
dãy số của notebook gốc. Đánh đổi: `RandomState` là API cũ của NumPy, nhưng ở đây
tính tái lập quan trọng hơn.

**Tối ưu trực tiếp thay vì giải FOC dạng đóng.** Xem [METHODOLOGY.md](METHODOLOGY.md)
mục 4: tối ưu trực tiếp xử lý được ràng buộc `R_max` mà FOC không mô tả.
`provider_foc_residual` giữ lại để kiểm chứng chéo hai cách.
