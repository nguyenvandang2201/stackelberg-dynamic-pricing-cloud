# Hướng dẫn đóng góp

Cảm ơn bạn đã quan tâm. Đây là repo nghiên cứu khoa học, nên tiêu chí đóng góp hơi
khác một project phần mềm thông thường: **tính đúng đắn và khả năng tái lập được ưu
tiên hơn tính năng mới**.

## Loại đóng góp được hoan nghênh nhất

1. **Chỉ ra lỗi trong mô hình hoặc trong lập luận.** Đây là đóng góp giá trị nhất.
   Nếu bạn thấy một công thức không nhất quán, một tuyên bố không được số liệu ủng hộ,
   hay một kết luận suy ra sai — hãy mở issue. Xem
   [docs/LIMITATIONS.md](docs/LIMITATIONS.md) để biết những gì đã được ghi nhận.
2. **Lỗi số học.** Ví dụ đã có: bộ tối ưu mắc vào vùng phẳng cầu-bằng-0 khiến heatmap
   độ nhạy sai ở vùng WTP thấp.
3. **Kiểm chứng độc lập.** Chạy lại và báo cáo nếu kết quả lệch.
4. **Cải thiện tài liệu**, đặc biệt là chỗ giải thích *vì sao* chưa rõ.
5. **Các mục trong [ROADMAP.md](ROADMAP.md).**

## Dựng môi trường

```bash
git clone https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud.git
cd stackelberg-dynamic-pricing-cloud
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

pytest                            # 92 test
ruff check src tests
python -m stackelberg --all       # chạy lại toàn bộ mô phỏng
```

## Trước khi mở Pull Request

```bash
pytest --cov=stackelberg          # coverage không được giảm dưới 95%
ruff check src tests
ruff format --check src tests
```

Nếu thay đổi ảnh hưởng tới kết quả số:

```bash
python -m stackelberg --all
git status --short figures results   # xem có gì đổi
```

Bất kỳ thay đổi nào làm lệch con số trong [docs/RESULTS.md](docs/RESULTS.md) đều phải:

1. Cập nhật `RESULTS.md`
2. Cập nhật ngưỡng trong job `reproduce` của [.github/workflows/ci.yml](.github/workflows/ci.yml)
3. **Giải thích trong commit message vì sao con số đổi** — đây là yêu cầu quan trọng
   nhất. Kết quả nghiên cứu không được lặng lẽ thay đổi.

## Quy ước code

- **Ruff** cho lint và format, `line-length = 100`. Cấu hình trong `pyproject.toml`.
- **Type hint** cho tham số và giá trị trả về của mọi hàm public.
- **Docstring giải thích *vì sao*, không chỉ *cái gì*.** Ví dụ tốt: docstring của
  `provider_optimal_price` nói rõ vì sao khoảng tìm kiếm bị chặn bởi choke price.
- **Comment tiếng Việt**, thuật ngữ chuyên môn giữ nguyên tiếng Anh (best response,
  social welfare, damping...).
- Quy ước shape bất biến: chiều Consumer `(N,)` luôn đi trước chiều Provider `(M,)`;
  ma trận cặp là `(N, M)`.

## Quy ước test

- Test **tính chất**, không test con số cụ thể — trừ khi con số đó là kết quả đã công
  bố trong `RESULTS.md`.
- Docstring của test giải thích *tính chất nào* đang được kiểm và *vì sao* nó đúng.
- Thí nghiệm nặng: thu nhỏ quy mô trong test (ít kịch bản, ít vòng lặp), hoặc đánh dấu
  `@pytest.mark.slow`.
- Khi sửa một bug, thêm test hồi quy đặt tên rõ ràng — ví dụ
  `test_low_wtp_does_not_produce_spurious_high_price`.

## Commit message

Theo [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(equilibrium): thêm ràng buộc tham gia tự nguyện

Mô tả vì sao cần thay đổi, không chỉ mô tả đã thay đổi gì. Nếu ảnh hưởng tới
kết quả số thì nêu rõ con số trước và sau.
```

Prefix dùng trong repo: `feat`, `fix`, `docs`, `test`, `build`, `ci`, `chore`.

## Báo cáo issue

Dùng [template có sẵn](https://github.com/nguyenvandang2201/stackelberg-dynamic-pricing-cloud/issues/new/choose).
Với lỗi liên quan tới kết quả số, xin kèm:

- Output của `pytest -v`
- Phiên bản Python, NumPy, SciPy
- Seed đã dùng và lệnh đã chạy

## Giấy phép

Đóng góp vào phần mã nguồn được hiểu là phát hành theo [MIT](LICENSE).
