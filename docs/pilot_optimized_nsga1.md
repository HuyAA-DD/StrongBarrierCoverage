# Pilot Optimized NSGA1 trên Uniform và GMM

29/12/2026 · Nhánh `fix1` · 6 thuật toán × 4 instance · Một lượt cho mỗi tổ hợp.

**Optimized NSGA1 có HV cao nhất và IGD thấp nhất trên cả bốn instance.** Tại N = 300, bản tối ưu dẫn cả Spread Δ. Tại N = 100, RDC-NSGA-II gốc phân bố nghiệm đều hơn theo Δ. Đây là kết quả của một seed gốc và một instance mỗi cỡ cho từng phân bố, chưa đủ để kết luận về ý nghĩa thống kê.

## So với RDC-NSGA-II gốc

| Instance | HV gốc → tối ưu | Tăng HV | Số cảm biến ít nhất | Giảm năng lượng khi cho phép tối đa 40 cảm biến |
|---|---:|---:|---:|---:|
| Uniform 100 | 1,0547 → 1,1051 | 4,78% | 6 → 2 | 8,39% |
| Uniform 300 | 0,9112 → 1,1617 | 27,49% | 40 → 2 | 8,27% |
| GMM 100 | 1,0871 → 1,1099 | 2,10% | 4 → 2 | 6,21% |
| GMM 300 | 0,9817 → 1,1634 | 18,51% | 28 → 2 | 13,26% |

- **Vùng ít cảm biến.** Ở N = 300, bản gốc không có phương án dùng tối đa 20 cảm biến trên cả hai phân bố. Với cùng giới hạn, bản tối ưu đạt năng lượng 7.068,0 trên Uniform và 6.706,5 trên GMM. Direct đạt tương ứng 10.777,7 và 12.250,9. Bản tối ưu vẫn có thể thua tại một mức cụ thể. Ví dụ trên Uniform 100 với tối đa 20 cảm biến, PS-MOEA/D-Prob đạt 6.639,7 so với 6.703,5 của Optimized. Mốc 20 và 40 là ví dụ phân tích sau khi chạy.
- **Kiểm tra khả thi.** Optimized có lần lượt 31, 28, 29 và 29 cá thể khả thi trên 32 lúc khởi tạo theo thứ tự bảng. Sau chọn lọc từ thế hệ 1, cả bốn lịch sử đều ghi đủ 32 cá thể khả thi. 128/128 dòng cuối của Optimized vượt qua kiểm tra độc lập. Mỗi run giữ 32 điểm khác nhau, không bị trội trong run đó. Xét cả sáu phương pháp, 768/768 dòng cuối qua kiểm tra, còn 463 điểm sau khi lọc từng run.
- **Độ nhạy của chỉ số.** Đổi cận HV từ P* sang cực trị của tất cả front riêng vẫn cho Optimized đứng đầu cả bốn trường hợp. IGD nhỏ một phần vì Optimized đóng góp 21–28 điểm vào P* mỗi instance. P* là tập tham chiếu thực nghiệm. PS đóng góp 28/59 điểm ở Uniform 300 và 26/52 điểm ở GMM 300 dù HV thấp hơn, nên cần giữ đối chứng này khi kiểm tra vùng năng lượng thấp.
- **Hội tụ.** HV của Optimized tăng dưới 0,0007 từ thế hệ 5.000 đến 10.000 ở cả bốn instance. Chưa nên giảm ngân sách tất cả phương pháp dựa trên tốc độ hội tụ của riêng Optimized.
- **Khuyến nghị.** Giữ `init,ops,hv` cho so sánh nhiều seed. Tại N = 100, đối chiếu thêm `init,ops` để kiểm tra ảnh hưởng của bước cắt theo HV đến Spread. Pilot này thay đổi đồng thời ba thành phần nên chưa thể quy cải thiện cho một thành phần riêng.

## Kết quả chi tiết

Bảng dùng dấu chấm thập phân. Số cảm biến là khoảng f1 trên front riêng từng run. Năng lượng thấp nhất có thể đạt tại số cảm biến khác nhau. Điểm thuộc P* là số điểm của phương pháp nằm trên front chung chia cho kích thước front chung. Thời gian gồm khởi động mô-đun và ghi kết quả.

### `100_0`

| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | Số cảm biến | Năng lượng thấp nhất | Điểm thuộc P* | Giây |
|---|---:|---:|---:|---:|---:|---:|---:|
| Optimized NSGA1 | **1.1051** | **0.0005** | 0.6682 | 2–48 | 3528.0 | 21/32 | 27.9 |
| RDC-NSGA-II | 1.0547 | 0.0477 | **0.6478** | 6–44 | 3982.9 | 0/32 | 70.3 |
| RDC-MOEA/D | 1.0783 | 0.0494 | 0.6685 | 4–39 | 4297.0 | 0/32 | 46.2 |
| Common-Radius | 0.9051 | 0.1790 | 1.0281 | 7–20 | 10250.0 | 0/32 | 28.2 |
| Direct NSGA-II | 0.8980 | 0.2560 | 0.9728 | 2–14 | 18015.7 | 0/32 | 41.6 |
| PS-MOEA/D-Prob | 1.0362 | 0.1029 | 0.7717 | 7–27 | 5044.6 | 11/32 | 33.2 |

### `300_0`

| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | Số cảm biến | Năng lượng thấp nhất | Điểm thuộc P* | Giây |
|---|---:|---:|---:|---:|---:|---:|---:|
| Optimized NSGA1 | **1.1617** | **0.0080** | **0.7117** | 2–146 | 1210.2 | 28/59 | 54.5 |
| RDC-NSGA-II | 0.9112 | 0.1040 | 0.8264 | 40–111 | 1467.8 | 3/59 | 160.4 |
| RDC-MOEA/D | 1.0373 | 0.0945 | 0.9808 | 22–112 | 1421.1 | 0/59 | 148.2 |
| Common-Radius | 0.9182 | 0.2075 | 0.9741 | 30–44 | 6380.0 | 0/59 | 41.2 |
| Direct NSGA-II | 1.0050 | 0.3040 | 0.9641 | 8–19 | 10777.7 | 0/59 | 60.5 |
| PS-MOEA/D-Prob | 0.7563 | 0.1631 | 0.8975 | 61–91 | 1415.3 | 28/59 | 143.2 |

### `gmm_100_0`

| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | Số cảm biến | Năng lượng thấp nhất | Điểm thuộc P* | Giây |
|---|---:|---:|---:|---:|---:|---:|---:|
| Optimized NSGA1 | **1.1099** | **0.0004** | 0.7298 | 2–44 | 5252.0 | 28/32 | 27.1 |
| RDC-NSGA-II | 1.0871 | 0.0389 | **0.6492** | 4–34 | 5631.5 | 1/32 | 64.1 |
| RDC-MOEA/D | 1.0841 | 0.0688 | 0.7320 | 4–26 | 6081.2 | 0/32 | 46.2 |
| Common-Radius | 0.9085 | 0.2197 | 1.0786 | 4–14 | 14182.0 | 0/32 | 28.0 |
| Direct NSGA-II | 0.7808 | 0.3698 | 0.9472 | 4–10 | 25546.9 | 0/32 | 40.7 |
| PS-MOEA/D-Prob | 1.0740 | 0.1386 | 0.8512 | 2–16 | 8334.0 | 3/32 | 19.2 |

### `gmm_300_0`

| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | Số cảm biến | Năng lượng thấp nhất | Điểm thuộc P* | Giây |
|---|---:|---:|---:|---:|---:|---:|---:|
| Optimized NSGA1 | **1.1634** | **0.0066** | **0.7784** | 2–134 | 1973.3 | 26/52 | 51.9 |
| RDC-NSGA-II | 0.9817 | 0.0908 | 0.8050 | 28–89 | 2233.3 | 0/52 | 136.8 |
| RDC-MOEA/D | 1.0609 | 0.0860 | 0.9255 | 17–92 | 2265.6 | 0/52 | 129.6 |
| Common-Radius | 0.9006 | 0.2026 | 0.9551 | 30–39 | 7059.0 | 0/52 | 40.2 |
| Direct NSGA-II | 1.0038 | 0.2553 | 1.0452 | 3–18 | 12250.9 | 0/52 | 56.9 |
| PS-MOEA/D-Prob | 0.8168 | 0.1592 | 0.8994 | 49–77 | 2038.4 | 26/52 | 126.7 |

![Pareto và hội tụ Uniform](../results/pilot_opt1/pilot.png)

![Pareto và hội tụ GMM](../results/pilot_opt1/pilot_gmm.png)

## Cấu hình và kiểm tra

- Chạy [optimized_nsga1.py](../algorithms/optimzed-nsga/optimized_nsga1.py) với `--tech init,ops,hv` như mặc định. Bản này thay đổi mật độ khởi tạo, toán tử và cách giữ nghiệm theo đóng góp HV, vẫn dùng bán kính nguyên. Không bật `real`. SHA-256 của bản chạy là `30fdc7cb6b68170b8767182b680aea08966553c416ae2a2cb5fc5155499594ae`.
- Sáu phương pháp cùng dùng bốn instance ID 0, hai cỡ N = 100 và 300, hai phân bố Uniform và GMM. Mỗi tổ hợp một run, 32 cá thể, 10.000 thế hệ hoặc ngân sách tương đương, 320.032 lượt đánh giá gồm khởi tạo. L = 1.000, γ = 0,5, β = 1, k = 2, R tối đa 500. Seed gốc 42, run 0. Optimized, Direct và PS dùng CRC32 để suy seed theo instance và run. Ba phương pháp còn lại dùng trực tiếp 42. Seed thực tế ở [runs.csv](../results/pilot_opt1/runs.csv).
- Chạy mới tám lượt gồm bốn lượt Optimized và bốn lượt GMM của MOEA/D cùng PS-MOEA/D-Prob. Dùng lại 16 lượt đối chứng có cùng cấu hình từ `results/codex pilot/result_03718d38_seed42/`, commit `03718d38`. Đã tính lại toàn bộ chỉ số từ dữ liệu gốc. NSPSO không tham gia bất kỳ tập tham chiếu hoặc so sánh nào. Các đợt chạy CPU đồng thời có mức tải khác nhau, thời gian thực chỉ để tham khảo. Không suy ra hệ số tăng tốc từ hai đợt.
- Kiểm tra từng dòng cuối về miền bán kính, số R dương, năng lượng và độ phủ. Ngoài vùng chắc chắn, chia tại các biên cắt và xét cực tiểu nội khoảng cùng giới hạn một phía của tổng hàm mũ. Dung sai phủ 10⁻⁹, năng lượng 10⁻⁶. [solutions.csv](../results/pilot_opt1/solutions.csv) lưu bán kính và trạng thái hiệu dụng suy từ R > 0.
- Loại điểm trùng và bị trội trong từng run. Lập P* bằng hợp không bị trội của sáu front trên cùng instance. Chuẩn hóa min–max theo P*, HV tại [1.1, 1.1] có thể vượt 1. Kiểm tra chéo HV bằng tổng diện tích hình chữ nhật. IGD là khoảng cách trung bình từ P* đến từng front. Δ dùng khoảng cách liên tiếp theo thứ tự f1 và hai cực trị của P*. Các giá trị tuyệt đối không so trực tiếp với pilot cũ vì P* đã thay đổi.
- [Front từng phương pháp](../results/pilot_opt1/fronts.csv) có cờ chỉ điểm thuộc P*. [Lịch sử hội tụ](../results/pilot_opt1/convergence.csv) dùng cận cuối cố định, lấy mẫu ở thế hệ 1, 10, 50 và mỗi 100 thế hệ. PS ghi theo nhóm thao tác nên mốc giữa gần đúng. Đường đứt nối P* chỉ để hướng dẫn đọc hình.
- Từ thư mục gốc, [run.py](../results/pilot_opt1/run.py) chạy tám lượt mới vào `results/pilot_opt1/result_seed42/` khi thư mục này chưa tồn tại. [analyze.py](../results/pilot_opt1/analyze.py) đọc cả hai thư mục kết quả gốc để tạo CSV và hình. [tables.py](../results/pilot_opt1/tables.py) in bảng từ CSV. Dữ liệu thô nằm trong workspace và bị Git bỏ qua.
