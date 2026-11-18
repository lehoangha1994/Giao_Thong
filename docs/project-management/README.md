# Quản lý công việc và quy tắc issue

Thư mục này là nguồn chuẩn cho cách lập kế hoạch, theo dõi và nghiệm thu công việc của đồ án. Nhân sự: 1 người (LÊ HOÀNG HÀ), nên quy trình được giữ gọn nhưng vẫn truy vết được từ yêu cầu đến bằng chứng.

## Tài liệu trong thư mục

| File | Nội dung |
|---|---|
| [issue-catalog.md](issue-catalog.md) | Danh mục 18 issue: milestone, ưu tiên, trạng thái, ước lượng, truy vết FR/E/T, phụ thuộc |
| [milestones.md](milestones.md) | Lộ trình 24 tuần M1–M3 và kế hoạch rút gọn cho một người |
| [dependencies.md](dependencies.md) | Đồ thị phụ thuộc và đường găng |
| [labels.md](labels.md) | Định nghĩa nhãn `type:`, `area:`, `priority:`, `status:` |
| [draft-to-github.json](draft-to-github.json) | Ánh xạ bản nháp AIT-NNN → số issue GitHub |

Liên quan: bản nháp issue ở [issue-drafts/](../../issue-drafts/), ma trận yêu cầu ở [requirements-traceability.csv](../requirements-traceability.csv), hiện trạng triển khai ở [implementation-status.md](../implementation-status.md).

## Luồng làm việc

```text
docs/ (yêu cầu FR/E/T) → issue-drafts/AIT-NNN → GitHub issue → nhánh + PR → test/bằng chứng → đóng issue → cập nhật implementation-status
```

1. **Tạo issue:** viết bản nháp đủ 14 mục trong `issue-drafts/`, thêm dòng vào `issue-catalog.md`, rồi tạo issue trên GitHub và ghi số vào `draft-to-github.json`.
2. **Gắn nhãn:** mỗi issue có đúng một `type:`, một `priority:`, một `status:` và ít nhất một `area:` (xem [labels.md](labels.md)). Không gắn `priority:P0` cho mọi việc.
3. **Làm việc:** một nhánh cho mỗi issue, tên `ait-NNN-mo-ta-ngan`. PR dùng [mẫu PR](../../.github/PULL_REQUEST_TEMPLATE.md), ghi `Closes #<số>` và mã `AIT-NNN`.
4. **Đóng issue:** chỉ khi đạt Definition of Done bên dưới, có bằng chứng trong mục 14 của bản nháp.

## Definition of Ready (được phép bắt đầu)

- [ ] Bản nháp đủ 14 mục; tiêu chí nghiệm thu kiểm chứng được.
- [ ] Dẫn đúng tài liệu nguồn trong `docs/` và mã FR/E/T.
- [ ] Các issue phụ thuộc đã xong hoặc có cách làm song song đã ghi rõ.
- [ ] Dữ liệu, checkpoint, phần cứng cần thiết đã có, hoặc đã ghi là blocker.
- [ ] Đã có nhãn `status:ready`.

## Definition of Done (được phép đóng)

- [ ] Toàn bộ tiêu chí nghiệm thu trong mục 8 đạt.
- [ ] Có test tự động cho logic mới; `python -m pytest -q` pass trên nhánh.
- [ ] Ghi rõ phạm vi bằng chứng: dữ liệu synthetic hay video thật. Kết quả synthetic **không** được ghi như số đo chất lượng.
- [ ] Cập nhật tài liệu liên quan trong `docs/` và dòng tương ứng trong [implementation-status.md](../implementation-status.md), [requirements-traceability.csv](../requirements-traceability.csv).
- [ ] Không commit bí mật, video, checkpoint hay dữ liệu nhận dạng.

## Khi yêu cầu thay đổi hoặc chưa rõ

- Mâu thuẫn giữa các tài liệu: ghi vào issue, chọn nguồn theo thứ tự đề cương → `docs/01_requirements.md` → các tài liệu thiết kế; quyết định lớn ghi thêm vào [ADR](../16_architecture_decision_records.md).
- Yêu cầu mơ hồ chặn việc nghiệm thu: tạo issue làm rõ, nhãn `status:blocked`.
- Không đóng hay xóa issue chỉ để danh sách trông gọn; issue hủy ghi lý do trước khi đóng.
