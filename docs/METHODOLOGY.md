# Phương pháp: từ mô hình toán học tới mã nguồn

Tài liệu này ánh xạ từng công thức trong bài nghiên cứu sang hàm cụ thể trong
`src/stackelberg/`, để người đọc kiểm chứng được mã nguồn đúng với mô hình.

## 1. Cấu trúc trò chơi

Trò chơi Stackelberg hai tầng, nhiều Leader – nhiều Follower:

- **Tầng 1 (Leaders):** M Providers, mỗi Provider j chọn giá `p_j` để tối đa hoá
  lợi nhuận, biết trước cách Consumer sẽ phản ứng.
- **Tầng 2 (Followers):** N Consumers, mỗi Consumer i quan sát vector giá `p` rồi
  chọn lượng tài nguyên `x_ij` thuê từ từng Provider.

Khái niệm nghiệm: **Stackelberg equilibrium** — tại tầng Leader là một cân bằng
Nash giữa các Provider, với điều kiện tầng Follower đã ở best response.

## 2. Ánh xạ công thức → mã nguồn

| Công thức | Ý nghĩa | Hàm |
|---|---|---|
| Eq. 4.1 | `U_p,j = (p_j − c_v,j)·Σ_i x_ij − c_f,j` | [`provider_utility`](../src/stackelberg/model.py) |
| Eq. 4.2 | `U_c,i = w_i·ln(1 + Σ_j x_ij) − Σ_j p_j·x_ij − Σ_j λ_i·d_ij·x_ij` | [`consumer_utility`](../src/stackelberg/model.py) |
| Eq. 5.1 | `x_ij* = max(0, w_i/(p_j + λ_i·d_ij) − 1)` | [`consumer_best_response`](../src/stackelberg/model.py) |
| Eq. 5.3 | FOC của Provider | [`provider_foc_residual`](../src/stackelberg/equilibrium.py) |
| — | SW = Σ U_c,i + Σ U_p,j | [`social_welfare`](../src/stackelberg/model.py) |
| Ch. 3.2 | Chi phí Gas hybrid vs full on-chain | [`gas.py`](../src/stackelberg/gas.py) |

> Về mâu thuẫn giữa Eq. 4.2 và Eq. 5.1, xem [LIMITATIONS.md](LIMITATIONS.md) mục 2.

## 3. Giá hiệu dụng

Điểm cốt lõi của mô hình: Consumer không so sánh giá thuần mà so sánh **giá hiệu dụng**

```
p_eff,ij = p_j + λ_i·d_ij
```

Một Provider ở xa (d_ij lớn) phải hạ giá mới cạnh tranh được với Provider ở gần.
Đây là cách mô hình hoá lợi thế địa lý của các nút biên trong hạ tầng phi tập trung.

## 4. Thuật toán

`stackelberg_equilibrium` dùng **Backward Induction** kết hợp **Iterative Best
Response** kiểu Gauss–Seidel:

```
khởi tạo p⁽⁰⁾ = c_v + 2.0
lặp t = 0, 1, 2, ...:
    # Tầng 1: từng Provider cập nhật lần lượt, thấy ngay giá mới của Provider trước
    với mỗi j:
        p̂_j   ← argmax_{p_j} (p_j − c_v,j)·min(Σ_i x_ij*(p), R_max,j)
        p_j⁽ᵗ⁺¹⁾ ← (1 − α)·p_j⁽ᵗ⁾ + α·p̂_j            # giảm xóc (damping)
    # Tầng 2
    x⁽ᵗ⁺¹⁾ ← best response của Consumers, rồi áp ràng buộc R_max
    dừng khi ‖p⁽ᵗ⁺¹⁾ − p⁽ᵗ⁾‖ < ε
```

Tham số mặc định: `α = 0.3`, `ε = 1e-6`, `max_iter = 500`. Cấu hình cơ sở hội tụ
sau **38 vòng lặp**.

### Vì sao cần damping

Không có damping, best response đồng thời của các Provider dễ dao động: j hạ giá
→ i hạ theo → j hạ tiếp. Hệ số α = 0.3 biến phép lặp thành ánh xạ co, đổi lấy
việc hội tụ chậm hơn nhưng ổn định. Tính duy nhất của nghiệm được kiểm chứng thực
nghiệm bằng 20 điểm khởi tạo ngẫu nhiên (CV của p\* < 0.001%).

### Bài toán của Leader

Giải bằng cách tối ưu trực tiếp `U_p,j(p_j)` thay vì giải FOC dạng đóng (Eq. 5.3),
vì tối ưu trực tiếp còn xử lý được ràng buộc `R_max,j` — điều mà FOC không mô tả.
`provider_foc_residual` được giữ lại để kiểm chứng: với các Provider có nghiệm nội
(chưa chạm R_max), sai số FOC tại nghiệm số < 0.05.

Khoảng tìm kiếm bị chặn trên bởi **choke price** `max_i(w_i − λ_i·d_ij)`; lý do và
lỗi mà nó khắc phục nằm ở [LIMITATIONS.md](LIMITATIONS.md) mục 6.

## 5. Ràng buộc tài nguyên

Khi tổng cầu tại Provider j vượt `R_max,j`, toàn bộ cột j được chia tỉ lệ
(`apply_capacity_constraint`): mọi Consumer bị cắt cùng một phần trăm. Đây là cơ
chế rationing đơn giản nhất; các cơ chế khác (ưu tiên theo giá đặt, đấu giá) sẽ
cho phân bổ khác và là hướng mở rộng.

## 6. Tái lập số liệu

Toàn bộ tham số ngẫu nhiên sinh từ `numpy.random.RandomState(42)` — chủ ý dùng RNG
kiểu cũ thay vì `default_rng` để trùng khít dãy số của notebook. Chạy lại:

```bash
python -m stackelberg --all
```

Kết quả số ghi ra `results/*.csv`, hình ra `figures/*.png`.
