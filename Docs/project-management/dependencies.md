# Đồ thị Phụ thuộc và Đường găng Dự án (Dependencies & Critical Path)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Cập nhật:** 13/11/2026  
> **Nhân lực:** 1 người (TEAM_SIZE = 1) $\rightarrow$ Thực thi tuần tự theo đường găng.

---

## 1. Sơ đồ Đồ thị Phụ thuộc (Dependency Graph)

```mermaid
flowchart TD
    AIT001["AIT-001\nContracts & Time Base"] --> AIT002["AIT-002\nYOLO Detector Adapter"]
    AIT001 --> AIT004["AIT-004\nFinite Line Crossing & Counter"]
    AIT002 --> AIT003["AIT-003\nByteTrack Adapter"]
    AIT003 --> AIT004
    AIT003 --> AIT005["AIT-005\nRed Light Engine (E03)"]
    AIT004 --> AIT005
    AIT003 --> AIT006["AIT-006\nWrong Way Engine (E03)"]
    AIT005 --> AIT007["AIT-007\nPassage Dedup (E04)"]
    AIT006 --> AIT007
    AIT007 --> AIT008["AIT-008\nEvidence Builder & Clip"]
    AIT001 --> AIT009["AIT-009\nBackend API & Review Flow"]
    AIT004 --> AIT009
    AIT008 --> AIT009
    
    AIT009 --> AIT010["AIT-010\nSecurity & RBAC"]
    AIT003 --> AIT011["AIT-011\nHelmet & Association"]
    AIT003 --> AIT012["AIT-012\nPlate Detection & OCR"]
    AIT004 --> AIT013["AIT-013\nLane Violation Engine"]
    AIT001 --> AIT014["AIT-014\nRTSP Streaming Ingest"]
    AIT003 --> AIT015["AIT-015\nHomography & Speed"]
    AIT009 --> AIT016["AIT-016\nHeatmap & Analytics"]
    AIT002 --> AIT017["AIT-017\nTensorRT & Quantization"]
    AIT009 --> AIT018["AIT-018\nDocker Compose & WebRTC"]
    AIT014 --> AIT018
    AIT017 --> AIT018
```

---

## 2. Kiểm tra Vòng lặp Phụ thuộc (Cycle Check)
- **Kết quả phân tích thuật toán:** Đồ thị là một đồ thị có hướng không chu trình (Directed Acyclic Graph - DAG).
- **Vòng lặp (Cycles):** `0 cycles detected`. Không có bất kỳ phụ thuộc vòng tròn nào giữa các issue.

---

## 3. Đường găng Kỹ thuật (Critical Path for TEAM_SIZE = 1)

Đường găng quyết định tiến độ của toàn bộ hệ thống từ con số 0 đến phiên bản demo đầu tiên (M1):

$$\text{AIT-001} \rightarrow \text{AIT-002} \rightarrow \text{AIT-003} \rightarrow \text{AIT-004} \rightarrow \text{AIT-005} \rightarrow \text{AIT-007} \rightarrow \text{AIT-008} \rightarrow \text{AIT-009}$$

- **Tổng ước lượng đường găng M1:** $1.0 + 1.5 + 1.5 + 1.0 + 2.0 + 1.0 + 1.5 + 2.0 = 11.5\text{ ngày công}$.
- **Thứ tự thực thi khuyến nghị:**
  1. `AIT-001` (Contracts & Time Base) $\rightarrow$ Đã hoàn thành trong codebase.
  2. `AIT-002` (YOLO Detector Adapter) $\rightarrow$ Đã hoàn thành trong codebase.
  3. `AIT-003` (ByteTrack Tracking Adapter) $\rightarrow$ Đã hoàn thành trong codebase.
  4. `AIT-004` (LineCrossing & PassageCounter) $\rightarrow$ Đã hoàn thành trong codebase.
  5. `AIT-005` & `AIT-006` (Event Engines) $\rightarrow$ Đã hoàn thành trong codebase.
  6. `AIT-007` & `AIT-008` (Dedup & Evidence Builder) $\rightarrow$ Đã hoàn thành trong codebase.
  7. `AIT-009` (Backend API & Review Workflow) $\rightarrow$ Đã hoàn thành trong codebase.

