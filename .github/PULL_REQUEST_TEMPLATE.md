## Nội dung thay đổi

<!-- Mô tả ngắn gọn: thay đổi gì và VÌ SAO cần thay đổi. -->

Liên quan tới issue: #

## Loại thay đổi

- [ ] Sửa lỗi mã nguồn
- [ ] Sửa vấn đề trong mô hình toán học
- [ ] Thí nghiệm hoặc tính năng mới
- [ ] Cải thiện tài liệu
- [ ] Cải thiện hạ tầng (CI, đóng gói, test)

## Ảnh hưởng tới kết quả nghiên cứu

- [ ] **Không** làm đổi con số nào trong `docs/RESULTS.md`
- [ ] **Có** làm đổi kết quả số — đã hoàn thành cả ba việc dưới đây:
  - [ ] Cập nhật `docs/RESULTS.md`
  - [ ] Cập nhật ngưỡng trong job `reproduce` của `.github/workflows/ci.yml`
  - [ ] Giải thích trong commit message vì sao con số đổi, kèm giá trị trước/sau

<!-- Nếu kết quả đổi, ghi rõ ở đây: chỉ số nào, từ bao nhiêu thành bao nhiêu. -->

## Kiểm tra trước khi gửi

- [ ] `pytest` xanh
- [ ] `ruff check src tests` sạch
- [ ] `ruff format --check src tests` sạch
- [ ] Coverage không giảm dưới 95% (`pytest --cov=stackelberg`)
- [ ] Đã thêm test cho thay đổi (test hồi quy nếu là sửa lỗi)
- [ ] Docstring giải thích *vì sao*, không chỉ *cái gì*
- [ ] Đã cập nhật `CHANGELOG.md`
- [ ] Đã cập nhật tài liệu liên quan trong `docs/`

## Ghi chú cho người review

<!-- Chỗ nào cần chú ý kỹ, đánh đổi nào đã chấp nhận, phần nào còn chưa chắc. -->
