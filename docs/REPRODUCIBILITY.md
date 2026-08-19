# Tái lập kết quả

Mọi con số trong [RESULTS.md](RESULTS.md) và trong bài nghiên cứu đều tái lập được
từ mã nguồn trong repo này. Tài liệu này chỉ ra cách làm, và giới hạn của việc tái lập.

## Cách nhanh nhất

```bash
git clone https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud.git
cd stackelberg-dynamic-pricing-cloud
pip install -e ".[dev]"
python -m stackelberg --all
```

Sau ~30 giây, `results/*.csv` và `figures/*.png` được sinh lại. So sánh với bản đã
commit trong repo:

```bash
git status --short figures results   # rỗng = trùng khít
```

## Ba cách dựng môi trường

| Cách | Lệnh | Dùng khi |
|---|---|---|
| pip + venv | `python -m venv .venv && pip install -e ".[dev]"` | mặc định |
| Conda | `conda env create -f environment.yml && conda activate stackelberg` | đã dùng Conda |
| Docker | `docker build -t stackelberg . && docker run --rm -v "$PWD/out:/app/out" stackelberg` | cần môi trường cố định hoàn toàn |

Phiên bản Python: **3.10 trở lên** (xem `.python-version` cho phiên bản đang phát
triển). CI kiểm trên 3.10, 3.11 và 3.12.

## Vì sao kết quả tái lập được

**Seed cố định.** Mọi tham số ngẫu nhiên sinh từ `numpy.random.RandomState(42)`.
Chủ ý dùng RNG kiểu cũ (`RandomState`) thay vì `default_rng`: notebook gốc dùng
`np.random.seed(42)` + `np.random.uniform(...)`, và `RandomState` sinh đúng cùng dãy
số đó. `default_rng(42)` thì **không** — đây là bẫy phổ biến khi chuyển code cũ.

**Thuật toán tất định.** Không có thành phần ngẫu nhiên nào trong vòng lặp tìm điểm
cân bằng. Thí nghiệm tính duy nhất có sinh 20 điểm khởi tạo ngẫu nhiên, nhưng cũng
từ seed cố định (100).

**CI tự kiểm.** Job `reproduce` trong [.github/workflows/ci.yml](../.github/workflows/ci.yml)
chạy lại toàn bộ pipeline mỗi lần push và so từng chỉ số chính với giá trị trong
`RESULTS.md`. Nếu tài liệu lệch khỏi mã nguồn, CI đỏ:

| Chỉ số | Giá trị kỳ vọng | Sai số cho phép |
|---|---|---|
| SW động | 52.6672 | 1e-3 |
| SW tĩnh | 26.4488 | 1e-3 |
| Cải thiện SW | 99.129% | 1e-2 |
| Hiệu suất động | 43.281% | 1e-2 |
| Tiết kiệm Gas trung bình | 95.133% | 1e-2 |

## Đối chiếu với notebook gốc

Package Python được port từ `notebooks/stackelberg_simulation.ipynb` và cho **cùng
kết quả tới từng chữ số**:

| Chỉ số | Notebook | Package |
|---|---|---|
| `p*` | [3.4656, 4.0725, 3.6045, 3.5330, 3.5604] | giống hệt |
| SW động | 52.6672 | 52.6672 |
| SW tĩnh | 26.4488 | 26.4488 |
| Hiệu suất | 43.3% | 43.3% |
| Hội tụ | vòng 37 | vòng 37 |

**Một khác biệt có chủ đích:** heatmap độ nhạy ở vùng WTP thấp. Notebook có lỗi số
học khiến bộ tối ưu dừng trên vùng phẳng cầu-bằng-0; package đã sửa. Chi tiết ở
[LIMITATIONS.md](LIMITATIONS.md) mục 6. Nếu bạn chạy lại notebook, kết quả Hình 6 sẽ
khác với `figures/fig6_sensitivity_heatmap.png` — bản trong `figures/` là bản đúng.

## Giới hạn của việc tái lập

Cần nói rõ để không hiểu sai phạm vi:

1. **Không có dữ liệu thật.** Toàn bộ tham số (chi phí, WTP, độ trễ) là số sinh ngẫu
   nhiên trong khoảng hợp lý, không phải đo từ một mạng DePIN thực tế. Kết quả vì
   vậy kiểm chứng *tính chất của mô hình*, không phải dự báo hành vi thị trường thật.

2. **Chi phí Gas là ước lượng.** Số liệu gas lấy theo benchmark Ethereum, chưa deploy
   và đo thật trên testnet. Giá ETH và gas price là giả định cố định.

3. **Thời gian chạy phụ thuộc máy.** Cột `runtime_s` trong `scalability.csv` sẽ khác
   trên máy khác. Điều tái lập được là *hình dạng* quan hệ (gần tuyến tính theo M),
   không phải con số giây.

4. **Sai số dấu phẩy động.** Kết quả trùng tới ~1e-3; khác biệt nhỏ hơn mức đó giữa
   các phiên bản NumPy/SciPy là bình thường. Ngưỡng trong CI được đặt theo đó.

## Nếu kết quả không trùng

1. Kiểm phiên bản: `python -c "import numpy, scipy; print(numpy.__version__, scipy.__version__)"`
   — cần numpy ≥ 1.24, scipy ≥ 1.10
2. Kiểm seed: mặc định là 42, cờ `--seed` có thể đã đổi
3. Chạy `pytest` — nếu test đỏ thì vấn đề ở môi trường, không phải ở seed
4. Dùng Docker để loại hoàn toàn khác biệt môi trường
5. Nếu vẫn lệch, [mở issue](https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud/issues)
   kèm output của `pytest -v` và phiên bản các thư viện
