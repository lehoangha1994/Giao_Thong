# Bộ prompt dựng dự án

Thư mục này lưu các prompt đã dùng để sinh tài liệu, khung mã, hệ thống issue và README của đồ án. Prompt **không phải** tài liệu đặc tả dự án; tài liệu đặc tả nằm trong [docs/](../docs/).

Tác giả và chủ sở hữu dự án: **LÊ HOÀNG HÀ** ([lehoangha1994](https://github.com/lehoangha1994)).

## Hai phiên bản

| Thư mục | Mục đích | Khi nào dùng |
|---|---|---|
| [generic/](generic/) | Prompt khung dùng lại cho nhiều dự án AI, có các biến giữ chỗ như `[PROJECT_NAME]` | Bắt đầu một dự án mới, cần điền thông tin dự án trước khi chạy |
| [traffic-ai/](traffic-ai/) | Prompt đã chuyển thể riêng cho đồ án giao thông AI (đề cương v3.1, mã FR01–FR22, E01–E12, T01–T24) | Chạy lại hoặc cập nhật đầu ra của **chính dự án này** |

Khi hai bản khác nhau, bản `traffic-ai/` là chuẩn cho dự án này.

## Thứ tự chạy và đầu ra

| Bước | Prompt | Đầu ra trong repo | Tình trạng |
|:---:|---|---|---|
| 01 | Tài liệu và thiết kế: [generic](generic/01-documentation-blueprint.md) · [traffic-ai](traffic-ai/01-documentation-blueprint.md) | [docs/00…17](../docs/), [docs/requirements-traceability.csv](../docs/requirements-traceability.csv) | Đã chạy, đủ 18 tài liệu |
| 02 | Dựng khung mã: [generic](generic/02-implementation-bootstrap.md) · [traffic-ai](traffic-ai/02-implementation-bootstrap.md) | `ai/`, `processing/`, `backend/`, `configs/`, `scripts/`, `tests/`, [docs/implementation-status.md](../docs/implementation-status.md) | Đã chạy; khung M1 có test |
| 03 | Hệ thống issue GitHub: [generic](generic/03-github-issue-engineering.md) · [traffic-ai](traffic-ai/03-github-issue-engineering.md) | [issue-drafts/](../issue-drafts/), [docs/project-management/](../docs/project-management/), [.github/](../.github/) | Đã chạy; 18 issue AIT-001…AIT-018 |
| 04 | README: [generic](generic/04-readme-generator.md) · [traffic-ai](traffic-ai/04-readme-generator.md) | [README.md](../README.md), [assets/](../assets/) | Bản generic chạy 15/11/2026; README chuẩn hóa lại theo bản traffic-ai ngày 18/11/2026 |

Mỗi bước dùng đầu ra của bước trước. Khi mã nguồn thay đổi đáng kể, chạy lại bước 04 (và cập nhật `docs/implementation-status.md`) để README phản ánh đúng hiện trạng.

## Quy tắc khi sửa prompt

- Giữ tên file theo dạng `NN-ten-buoc.md`, cùng số thứ tự ở cả hai thư mục.
- Không đưa API key, đường dẫn máy cá nhân hay dữ liệu nhận dạng vào prompt.
- Thông tin tác giả, liên kết mạng xã hội chỉ ghi khi đã được xác nhận; không để link giữ chỗ trông như link thật.
