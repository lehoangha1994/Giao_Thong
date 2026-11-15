# AIT-011 [HELMET] Nhận diện Mũ Bảo hiểm và Liên kết Người với Phương tiện

- **Type:** feature / research
- **Area:** perception
- **Priority:** P1
- **Milestone:** M2 (Tuần 9–10)
- **Traceability:** FR11; E05; T10, T11
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/05_ai_model_design.md`; `docs/07_experiment_and_evaluation.md`.

## 1. Bối cảnh và Mục tiêu (Thí nghiệm E05)
Phát hiện hành vi không đội mũ bảo hiểm của người điều khiển và người ngồi sau xe mô tô, xe gắn máy. Bắt buộc liên kết chính xác từng người với xe máy tương ứng, phân định người lái và người ngồi sau, và loại trừ người đi bộ ở gần.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] **T10:** Xe máy chở 2 người: người lái đội mũ, người sau không đội mũ $\rightarrow$ Tạo đúng 1 hồ sơ vi phạm cho người ngồi sau; không phạt nhầm người lái.
- [ ] **T11:** Người đi bộ đi ngang qua hoặc đứng sát xe máy $\rightarrow$ Không liên kết nhầm thành người ngồi trên xe máy; không báo vi phạm sai.
- [ ] Đầu người bị mờ hoặc che khuất $\rightarrow$ Đánh dấu trạng thái `unknown`, không suy đoán bừa bãi.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-002, AIT-003.
- **Blocks:** Không có.
- **Ước lượng:** 2 ngày công.

