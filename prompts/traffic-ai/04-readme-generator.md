# Prompt 04 — Viết README và hồ sơ giới thiệu dự án giao thông AI

**Cách dùng:** Chạy sau khi có tài liệu từ Prompt 01; dùng kết quả triển khai Prompt 02 và backlog Prompt 03 nếu đã có. Điền các biến đã biết, mở đúng repository rồi sao chép phần từ **BẮT ĐẦU PROMPT** đến **KẾT THÚC PROMPT**. Có thể chạy lại prompt khi dự án thay đổi để README phản ánh đúng bản hiện tại.

---

BẮT ĐẦU PROMPT

### 1. Vai trò, mục tiêu và đầu vào

Bạn là Technical Writer kết hợp AI Engineer. Hãy đọc repository, đối chiếu bằng chứng và tạo hoặc cập nhật `README.md` tiếng Việt cho đồ án **Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI** — *AI Based Intelligent Traffic Monitoring and Analysis System*.

README phải giúp người mới hiểu sản phẩm, biết phần nào thực sự hoạt động, chạy được bản hiện có và tìm được bằng chứng đánh giá. Hãy thực hiện việc viết tệp và kiểm tra phù hợp; chỉ đưa dàn ý là chưa hoàn thành nhiệm vụ.

```text
PROJECT_ROOT = [đường dẫn repository thực tế]
PROPOSAL_PATH = [đường dẫn đề cương giao thông AI v3.1]
README_LANGUAGE = vi
MODE = LOCAL
TEAM_SIZE = 1
DELIVERY_WEEKS = [chưa chốt]
REPOSITORY_URL = [remote thật nếu đã có]
AUTHOR_AND_ADVISOR = [chỉ thông tin đã được xác nhận]
```

Nguồn đề cương được cung cấp là `De_cuong_do_an_giam_sat_phan_tich_giao_thong_AI_v3_1 (1)(3).docx`, phiên bản 3.1 ngày 10/11/2026. Dùng `PROPOSAL_PATH` thực tế, không hardcode đường dẫn máy cá nhân. Nếu đã có thông tin trong môi trường hoặc phiên làm việc, tái sử dụng; chỉ hỏi thông tin thực sự chặn công việc và tiếp tục phần độc lập.

`LOCAL` cho phép khảo sát và ghi tài liệu trong repo được giao. `PUBLISH` chỉ có hiệu lực khi người dùng đã giao rõ việc xuất bản; không tự suy ra quyền commit, push hoặc tạo repository từ yêu cầu viết README. Không hỏi lại quyền đã được cấp cho đúng hành động. Bảo toàn thay đổi đang có của người dùng và quy ước repository.

### 2. Đọc nguồn và xác định trạng thái thật

Kiểm tra đúng thư mục dự án trước khi sửa. Đọc README hiện có, hướng dẫn repository, Git status, manifest/lockfile, cấu hình mẫu, entry point, API, test, CI, cấu trúc thư mục và kết quả thí nghiệm liên quan. Không quét toàn bộ video, ảnh hoặc dữ liệu nhận dạng nếu không cần.

Đọc các tài liệu từ Prompt 01 khi chúng tồn tại: nhóm `docs/00_project_overview.md` đến `docs/17_project_readiness_checklist.md`, đặc biệt requirements, architecture, setup, roadmap, testing, API contracts và ADR. Đối chiếu thêm:

- `docs/requirements-traceability.csv`: truy vết FR/E/T đến đầu ra và bằng chứng. Giữ schema chung `requirement_id,kind,description,source_section,related_ids,milestone,release_scope,status,design_doc,issue_id,test_ref,evidence_ref,blocker`; không tạo ma trận khác với mã hoặc cột mâu thuẫn.
- `docs/implementation-status.md`: mức hoàn thiện thực tế của từng yêu cầu.
- Kết quả bàn giao Prompt 02, test logs, model artifacts và các issue từ Prompt 03.

Tài liệu thiết kế xác định mục tiêu; code, cấu hình và kết quả kiểm tra xác định khả năng hiện có. Khi các nguồn mâu thuẫn, ghi nhận và sửa mô tả README theo bằng chứng chắc chắn. Không tự nâng trạng thái chỉ vì issue đã đóng, có tên module, giao diện trống hoặc test dùng dữ liệu giả.

Lập bảng kiểm chứng nội bộ: **tuyên bố → tệp/lệnh/artifact → trạng thái xác minh → cách diễn đạt được phép**. Chỉ ghi phiên bản, framework, dependency, badge, endpoint hoặc lệnh khi có căn cứ. Phân biệt host đang chạy agent với máy đích triển khai; benchmark thuộc máy thực sự chạy, không suy phần cứng máy đích từ môi trường hiện tại. Nếu repo mới có tài liệu, ghi rõ dự án đang ở giai đoạn thiết kế; phần kiến trúc là dự kiến và Quickstart chỉ hướng dẫn các thao tác hiện làm được.

### 3. Phạm vi chuyên môn phải diễn đạt đúng

Sản phẩm phân tích video tải lên và luồng camera để phát hiện, theo dõi, thống kê lưu lượng và tạo **hồ sơ sự kiện nghi vi phạm có bằng chứng để người dùng duyệt**. Bắt đầu bằng một camera cố định, video quay sẵn, ban ngày thuận lợi; RTSP và nhiều camera độc lập mở rộng theo điều kiện được kiểm chứng.

Giữ đúng mã và phạm vi dưới đây. README có bảng đủ 22 FR, hoặc bảng nhóm gọn liên kết đến ma trận đủ 22 FR đang tồn tại. Không được làm biến mất một FR chỉ vì chưa triển khai.

| Mã | Chức năng cần phản ánh |
| --- | --- |
| FR01 | Nhập video, kiểm tra metadata, timestamp và lỗi nguồn |
| FR02 | RTSP, gián đoạn, phục hồi kết nối và epoch nguồn |
| FR03 | Cấu hình ROI, vạch, làn, đèn, hướng có phiên bản |
| FR04 | Phát hiện xe máy, ô tô, xe buýt, xe tải và người |
| FR05 | Tracking, quỹ đạo, ID theo phiên và mất dấu |
| FR06 | Đếm lượt theo loại, hướng và khoảng thời gian |
| FR07 | Trạng thái đỏ, vàng, xanh, unknown theo luồng |
| FR08 | Sự kiện nghi vượt đèn đỏ tại lần cắt vạch |
| FR09 | Sự kiện nghi ngược chiều theo quỹ đạo |
| FR10 | Sự kiện nghi sai làn theo quy tắc cấu hình |
| FR11 | Mũ từng người và liên kết người với xe |
| FR12 | Phát hiện biển, OCR raw, ứng viên và cơ chế từ chối |
| FR13 | Lượt xe, chống trùng và nhật ký liên kết |
| FR14 | Ảnh gốc, ảnh chú thích, crop, clip và trạng thái bằng chứng |
| FR15 | Duyệt cảnh báo, người duyệt, quyết định và lý do |
| FR16 | Tra cứu, thống kê, xuất CSV, Excel hoặc PDF theo đặc tả |
| FR17 | Tài khoản và kiểm tra quyền tại máy chủ |
| FR18 | Mô hình, phiên chạy, log và cấu hình tái lập |
| FR19 | Hiệu chỉnh mặt đường, tốc độ có điều kiện và coverage |
| FR20 | Heatmap, đại lượng, đơn vị và phạm vi quan sát |
| FR21 | Runtime kiểm chứng, container/Compose và hiệu năng |
| FR22 | WebRTC, đồng bộ overlay và độ trễ xem |

Mỗi tính năng có một mức: **Chưa triển khai / Chạy được trong điều kiện nêu rõ / Đã đánh giá / Đã tối ưu**, kèm điều kiện và bằng chứng. Bảng có thể dùng cột `FR | Khả năng hiện có | Mức hoàn thiện | Điều kiện hoặc giới hạn | Bằng chứng`. Chức năng mới chạy trên fixture không được trình bày là đã được đánh giá trên video thực.

Không thêm xử phạt tự động, định danh xuyên camera hoặc cảnh báo quá tốc độ vào tính năng đề tài. Mô tả tình trạng không đủ dữ liệu và unknown khi chúng ảnh hưởng người sử dụng. Điểm detection không được gọi là xác suất vi phạm đã hiệu chuẩn khi chưa có thí nghiệm tương ứng.

Các quy tắc cần giải thích ngắn gọn, đúng tác dụng:

- Dùng thời gian nguồn video; mỗi lần chạy khóa phiên bản model, cấu hình camera và quy tắc. `run_id` và tên `processing_run_id` ở database, nếu cùng xuất hiện, phải được mô tả là cùng định danh theo mapping thực tế.
- Vượt đỏ xét xe cắt đoạn vạch hữu hạn đúng chiều, tín hiệu đúng luồng tại mốc cắt. Xe qua lúc xanh rồi đèn mới đỏ không phải sự kiện vượt đỏ cho lần cắt đó.
- Đếm lượt phương tiện thay vì cộng box hoặc track ID; chống trùng theo lượt xe khác với idempotency khi tác vụ được thử lại. Số đếm cần được bảo vệ riêng trước retry/đổi ID; chỉ mô tả khả năng này nếu đã có triển khai và kiểm tra phù hợp.
- Mũ xét từng người gắn đúng xe; số người, số xe và số hồ sơ khác nhau. Đầu khuất/mờ không mặc định là không mũ.
- OCR giữ crop và chuỗi gốc; khớp định dạng không chứng minh đã đọc đúng. Kết quả có thể bị từ chối khi thiếu căn cứ.
- Evidence, dự đoán máy và quyết định người duyệt có trạng thái riêng. Lỗi tạo clip không được hiển thị như hồ sơ có bằng chứng đầy đủ.

### 4. Cấu trúc README cần hoàn thiện

Viết mạch lạc, vừa đủ để bắt đầu sử dụng; liên kết tài liệu chi tiết thay vì chép toàn bộ đề cương vào README. Điều chỉnh tiêu đề theo quy ước repo.

1. **Giới thiệu:** tên, bài toán, người dùng, đầu vào/đầu ra và trạng thái hiện tại. Dùng mô tả cụ thể, không tạo khẩu hiệu, tuyên bố đạt điểm tuyệt đối hay hứa có bài báo.
2. **Tính năng và trạng thái:** bảng FR và bằng chứng theo mục 3; phân biệt rõ mục tiêu với khả năng hiện tại.
3. **Luồng sử dụng:** chọn nguồn → cấu hình vùng và hướng → chạy phân tích → xem kết quả → mở hồ sơ → duyệt → thống kê/xuất báo cáo. Chỉ hướng dẫn bước đang có; những bước tương lai được ghi trong roadmap.
4. **Kiến trúc:** mô tả luồng source/decode → perception/tracking → passage/event → evidence/storage → API/UI/analytics và các ranh giới thực sự tồn tại. Thể hiện thành phần dự kiến bằng nhãn rõ.
5. **Quickstart:** điều kiện tiên quyết, môi trường, dependency, biến cấu hình mẫu, model/dữ liệu cần có, database/migration, lệnh chạy, địa chỉ truy cập thật và cách xác minh thành công.
6. **Cấu hình và vận hành:** ROI, vạch, làn, đèn, hướng, chọn model/config/run, lỗi phổ biến và liên kết hướng dẫn; nêu thao tác đổi cấu hình khi đang chạy theo triển khai thực tế.
7. **Dữ liệu và mô hình:** nguồn, điều kiện sử dụng, artifact/checkpoint/class mapping, cách lấy đúng phiên bản, dữ liệu mẫu được phép chia sẻ, split và giới hạn camera.
8. **Thực nghiệm:** kết quả đã đo, cách tái lập, câu hỏi nghiên cứu, ví dụ lỗi và điều kiện áp dụng. Kế hoạch chưa chạy có nhãn riêng.
9. **Kiểm thử:** lệnh kiểm tra thực tế, loại test, điều kiện model/GPU/DB và ca bị skip; liên kết T01–T24 nếu đã có tài liệu phù hợp.
10. **Cấu trúc repository:** chỉ phản ánh cây thư mục thật, mô tả ngắn trách nhiệm. Không dựng cây thư mục tương lai như đã tồn tại.
11. **Roadmap:** ba mốc M1–M3, mức đã đạt và việc tiếp theo; liên kết issue thật hoặc file nháp đã tồn tại.
12. **Giới hạn và thông tin dự án:** điều kiện đêm/mưa/che khuất, độ bao phủ, quyền dữ liệu, demo, đóng góp, giấy phép và tác giả theo thông tin được xác nhận.

Quickstart phải dùng lệnh từ entry point, manifest và cấu hình thật. Chạy các kiểm tra nhẹ phù hợp để xác nhận; ghi phạm vi chưa chạy nếu bị chặn. Tách khối Bash và PowerShell khi repo hỗ trợ cả hai, không trộn cú pháp. Chỉ nêu lệnh Compose, CPU/GPU, URL API hoặc model download khi chúng hiện có và hợp lệ. Không chạy training, tải dataset/checkpoint lớn hoặc thay cấu trúc ứng dụng chỉ để hoàn thiện README.

Không tự chọn FastAPI/React, phiên bản YOLO hay CUDA rồi viết như quyết định có sẵn. Đề cương định hướng ứng dụng mô-đun, API và worker, PostgreSQL và kho file có quản lý; framework cụ thể phải lấy từ repo/ADR. RabbitMQ là đề xuất khi cần broker; Redis Streams là phương án thay thế, MediaMTX là hướng tích hợp streaming. Chỉ đưa vào bảng công nghệ đã dùng khi có triển khai tương ứng.

### 5. Báo cáo thực nghiệm và kế hoạch cá nhân

Giữ liên kết đến danh mục **E01–E12** và **T01–T24**, không gán lại mã. E03 về xác nhận theo thời gian và E04 về dedup là hướng nghiên cứu chính; E05 về liên kết người với xe là hướng bổ sung. Homography, TensorRT hoặc WebRTC tự thân chưa chứng minh đóng góp mới.

Khi có kết quả, bảng gồm `Thí nghiệm | Dữ liệu/split | Cấu hình và máy | Metric | Kết quả | Artifact/lệnh`. Dữ liệu thiếu ghi “chưa đo”, không điền số minh họa vào cột kết quả. E/T có trạng thái chưa thực hiện, đã thực hiện hoặc bị chặn, kèm kết quả và evidence; không dùng bốn mức hoàn thiện FR để thay trạng thái chạy thí nghiệm/test. Nêu rõ:

- Detection, tracking, trạng thái đèn và event F1 là các tầng đánh giá khác nhau. Event ghép một–một; báo cả TP/FP/FN, báo nhầm/giờ, trùng/gộp nhầm và coverage khi phù hợp.
- So tracker trên cùng detections; dữ liệu chia theo video gốc/phiên. Không dùng test để chọn threshold, checkpoint, regex hoặc calibration INT8.
- Tách FPS/throughput, model latency, event confirmation latency, độ trễ xem và sai lệch overlay. Mốc dưới 500 ms chỉ là mục tiêu thử nghiệm xem LAN có điều kiện nếu chưa được đo.
- Tốc độ cần hình học hợp lệ và tham chiếu độc lập để kết luận độ chính xác. Thiếu chuẩn thì chỉ mô tả demo ước lượng và kiểm tra hình học, không tự đổi pixel/giây thành km/h.
- Heatmap phải nêu đại lượng, cửa sổ nguồn, đơn vị và thời gian quan sát hợp lệ; không coi rơi frame là lưu lượng giảm hoặc cộng nhiều run của cùng video thành lượt mới.

Giữ roadmap đầy đủ tham khảo **24 tuần**: M1 tuần 1–8 nền tảng video đến hồ sơ, API và baseline E01/E02, E03/E04 nhỏ; M2 tuần 9–16 mũ/association, sai làn/OCR, UI, analytics và RTSP; M3 tuần 17–24 hình học/tốc độ, runtime, broker/WebRTC, Compose/CI, đánh giá và báo cáo. Không suy tiến độ thực tế từ tuần lịch.

Với `TEAM_SIZE=1`, viết kế hoạch có thứ tự ưu tiên và giới hạn công việc đang làm. Nếu thời hạn 12 tuần đã được xác nhận, mô tả bản bàn giao ưu tiên bên cạnh roadmap đầy đủ, giữ các FR chưa làm trong backlog với trạng thái. Không tự đặt thời hạn 12 tuần hoặc hứa hoàn tất/đánh giá đủ 22 FR trong thời gian đó.

### 6. Hình minh họa và thông tin chia sẻ

Tạo hình khi giúp đọc hiểu. Có thể dùng 1–2 sơ đồ Mermaid về pipeline hoặc ranh giới thành phần; tránh sơ đồ chỉ lặp một dòng văn bản. Nếu banner/workflow SVG có ích, dùng tệp tự chứa trong `assets/`, font hệ thống, `viewBox`, `title`, alt/nhãn truy cập và chữ tiếng Việt dễ đọc. Render rồi xem lỗi tràn chữ, thiếu dấu, tương phản; nếu chưa render được thì báo đúng giới hạn.

Screenshot lấy từ ứng dụng thật, tránh thông tin nhận dạng chưa được phép. Mockup phải ghi là minh họa. Không dùng dashboard giả như ảnh sản phẩm đã chạy. Không thêm logo, watermark, danh tính, email, mạng xã hội, năm bản quyền hoặc giấy phép từ trí đoán. Giữ LICENSE hiện có; nếu chưa có quyết định thì ghi trạng thái giấy phép hoặc bỏ phần không cần, không tự tạo nội dung cấp phép.

### 7. Kiểm tra, xuất bản và bàn giao

Trước khi hoàn tất, kiểm tra:

- [ ] Tên đề tài, mã FR/E/T, trạng thái và roadmap khớp nguồn hiện hành.
- [ ] Tính năng đã chạy có bằng chứng; mục tiêu và kết quả đo được phân biệt.
- [ ] Lệnh, biến cấu hình, đường dẫn, link tương đối, anchor và code block hợp lệ.
- [ ] Các tài liệu/hình/issue được liên kết thực sự tồn tại; không để placeholder trông như URL thật.
- [ ] Các lệnh kiểm tra đã chạy có kết quả đúng; pass, fail, skip, chưa chạy được ghi chính xác.
- [ ] Không lộ token, RTSP credentials, dữ liệu nhận dạng hoặc media không được phép chia sẻ.
- [ ] README đủ giúp tái lập bản hiện tại, không chỉ là bài giới thiệu công nghệ.

Nếu `PUBLISH` đã được giao: kiểm tra đúng remote, branch, tài khoản và visibility; rà đúng tệp của nhiệm vụ, giữ bí mật/video/model lớn ngoài commit; không force push hoặc tự đổi quyền/visibility. Hoàn thiện bộ thay đổi local có thể xem trước rồi thực hiện phần công bố đã được phép. Nếu còn thiếu một quyết định bắt buộc, chỉ hỏi quyết định đó sau khi bản local sẵn sàng. Xác minh commit/URL thực tế trước khi báo đã xuất bản.

Bàn giao bằng tiếng Việt theo mẫu ngắn:

1. README và assets đã tạo/sửa, liên kết đường dẫn thật.
2. Trạng thái sản phẩm và thay đổi nội dung quan trọng.
3. Kiểm tra đã chạy, kết quả và phần chưa xác minh kèm lý do.
4. Thông tin còn thiếu để hoàn thiện mô tả hoặc Quickstart.
5. Trạng thái `LOCAL` hay đã `PUBLISH`; chỉ thêm URL công bố đã xác minh.

Bắt đầu ngay bằng xác định repository, đọc nguồn và lập bảng bằng chứng; sau đó viết, kiểm tra và hoàn thiện README trong phạm vi được giao.

KẾT THÚC PROMPT
