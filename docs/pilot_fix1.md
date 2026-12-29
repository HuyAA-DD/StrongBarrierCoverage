# Pilot RDC-MOEA trên nhánh fix1

Ngày 29/12/2026 · Commit `03718d38` · 18 lượt hoàn tất · 5.760.576 lượt đánh giá.

**RDC-MOEA/D đạt HV cao nhất trên cả hai instance uniform. RDC-NSGA-II đạt Spread Δ thấp nhất trên cả bốn instance và cải thiện cả ba chỉ số so với Common-Radius.** Khi giới hạn số cảm biến bật, Direct NSGA-II tìm được các phương án mà ba RDC bỏ sót trên `300_0`. Chưa có căn cứ chọn một phương pháp thắng chung.

Mỗi tổ hợp thuật toán và instance chỉ có **một run**. Hai instance uniform dùng sáu phương pháp, hai instance Gaussian mixture (GMM) dùng ba phương pháp theo mục 5 của yêu cầu bổ sung. Chưa chạy N = 200 cho GMM. Đây là pilot kiểm tra khả thi, chi phí và vùng đánh đổi, chưa đủ mẫu để ước lượng độ lệch chuẩn hay kiểm định Wilcoxon.

## Kết quả cần chú ý

1. **Tính khả thi.** 570/576 cá thể ban đầu đạt theo bộ đánh giá của thuật toán. Sáu cá thể vi phạm đều ở Direct, một trên `100_0` và năm trên `gmm_100_0`. Từ thế hệ 1, cả 18 lịch sử đều ghi đủ 32 cá thể khả thi sau chọn lọc ở mỗi thế hệ. Kiểm tra độc lập 576 dòng cuối xác nhận 576/576 đạt, tương ứng 18/18 run có nghiệm khả thi. Không suy rộng tỷ lệ này sang bộ thí nghiệm đầy đủ.
2. **Cần lọc front.** Trong từng run, loại tổng cộng 168 dòng trùng cặp mục tiêu, sau đó loại 78 điểm bị trội, còn 330 điểm ND. Riêng Direct trên `gmm_100_0` có 32 cặp khác nhau nhưng chỉ 7 cặp không bị trội. Dùng nguyên tệp `pareto/` sẽ làm thay đổi cách tính IGD và Spread.
3. **Uniform.** Trên `100_0`, MOEA/D hơn RDC-NSGA-II 0,0322 HV nhưng IGD cao hơn 0,0014. Trên `300_0`, MOEA/D dẫn cả HV và IGD. Mức chênh HV so với RDC-NSGA-II tăng lên 0,1781. Khi đổi cận chuẩn hóa từ P* sang toàn bộ các front riêng đã lọc, MOEA/D vẫn dẫn HV trên cả hai instance.
4. **Lựa chọn theo ngân sách cảm biến.** Với tối đa 20 cảm biến, trên `100_0` PS-MOEA/D-Prob đạt năng lượng thấp nhất 6.639,7 so với 7.296,0 của RDC-NSGA-II. Trên `300_0` chỉ Direct đáp ứng mức này, với năng lượng thấp nhất 10.777,7. Khi bỏ giới hạn 20 cảm biến, PS đạt năng lượng thấp nhất 1.415,3 trên `300_0` và đóng góp 28/56 điểm P*, nhưng HV thấp nhất do chỉ tìm được vùng 61–91 cảm biến. Mốc 20 là minh họa hậu kiểm.
5. **GMM.** Trên `gmm_100_0`, cả 25 điểm P* đều của RDC-NSGA-II nên IGD bằng 0. P* là tập tham chiếu thực nghiệm, chưa biết biên tối ưu thật. Trên `gmm_300_0`, Direct dẫn HV với 3–18 cảm biến, RDC-NSGA-II dẫn IGD và Δ với 28–89 cảm biến. Hai front đóng góp lần lượt 14 và 28 điểm. Không có điểm nào của Common thuộc P* ở cả bốn instance. So sánh riêng cùng ba phương pháp vẫn cho RDC-NSGA-II hơn Common trên cả ba chỉ số ở cả bốn instance.
6. **Hội tụ và thời gian.** Trên `300_0`, từ thế hệ 5.000 đến 10.000, HV của RDC-NSGA-II tăng từ 0,7550 lên 0,7563, trong khi PS tăng từ 0,4513 lên 0,5031. Chưa nên rút ngắn ngân sách cho tất cả thuật toán. Common nhanh nhất trong bốn trường hợp. NSPSO mất 155,4 và 299,1 giây, lâu nhất trong hai so sánh uniform, không đóng góp điểm nào vào P*.

## Bảng kết quả

HV càng lớn càng tốt. IGD và Δ càng nhỏ càng tốt. f1 là khoảng số cảm biến trên front riêng từng run. ND là số cặp mục tiêu khả thi, khác nhau và không bị trội trong run đó. Thời gian tính bằng giây thực.

### `100_0`

| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | f1 | f2 thấp nhất | ND | Điểm thuộc P* | Giây |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RDC-NSGA-II | 1.0603 | **0.0427** | **0.6483** | 6–44 | 3982.9 | 25 | 9/32 | 70.3 |
| RDC-MOEA/D | **1.0925** | 0.0441 | 0.6663 | 4–39 | 4297.0 | 14 | 3/32 | 46.2 |
| RDC-NSPSO | 1.0024 | 0.0596 | 0.6491 | 8–44 | 4373.8 | 31 | 0/32 | 155.4 |
| Common-Radius | 0.9284 | 0.1789 | 0.9987 | 7–20 | 10250.0 | 10 | 0/32 | 28.2 |
| Direct NSGA-II | 0.9637 | 0.2345 | 0.9280 | 2–14 | 18015.7 | 13 | 2/32 | 41.6 |
| PS-MOEA/D-Prob | 1.0401 | 0.1030 | 0.7588 | 7–27 | 5044.6 | 19 | 18/32 | 33.2 |

### `300_0`

| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | f1 | f2 thấp nhất | ND | Điểm thuộc P* | Giây |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RDC-NSGA-II | 0.7563 | 0.1519 | **0.7417** | 40–111 | 1467.8 | 29 | 12/56 | 160.4 |
| RDC-MOEA/D | **0.9344** | **0.1406** | 0.9639 | 22–112 | 1421.1 | 13 | 4/56 | 148.2 |
| RDC-NSPSO | 0.7414 | 0.1591 | 0.8433 | 39–118 | 1795.0 | 32 | 0/56 | 299.1 |
| Common-Radius | 0.6860 | 0.3184 | 0.9795 | 30–44 | 6380.0 | 11 | 0/56 | 41.2 |
| Direct NSGA-II | 0.6943 | 0.5275 | 0.9258 | 8–19 | 10777.7 | 12 | 12/56 | 60.5 |
| PS-MOEA/D-Prob | 0.5031 | 0.2449 | 0.8056 | 61–91 | 1415.3 | 28 | 28/56 | 143.2 |

### `gmm_100_0`

| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | f1 | f2 thấp nhất | ND | Điểm thuộc P* | Giây |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RDC-NSGA-II | **1.0453** | **0.0000** | **0.4653** | 4–34 | 5631.5 | 25 | 25/25 | 64.1 |
| Common-Radius | 0.7488 | 0.2780 | 1.0826 | 4–14 | 14182.0 | 10 | 0/25 | 28.0 |
| Direct NSGA-II | 0.4917 | 0.5578 | 0.9490 | 4–10 | 25546.9 | 7 | 0/25 | 40.7 |

### `gmm_300_0`

| Phương pháp | HV ↑ | IGD ↓ | Δ ↓ | f1 | f2 thấp nhất | ND | Điểm thuộc P* | Giây |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RDC-NSGA-II | 0.8793 | **0.0998** | **0.7026** | 28–89 | 2233.3 | 28 | 28/42 | 136.8 |
| Common-Radius | 0.8044 | 0.2413 | 0.9393 | 30–39 | 7059.0 | 9 | 0/42 | 40.2 |
| Direct NSGA-II | **1.0253** | 0.2889 | 1.0199 | 3–18 | 12250.9 | 14 | 14/42 | 56.9 |

![Front và hội tụ trên uniform](../results/pilot/pilot.png)

![Front và hội tụ trên GMM](../results/pilot/pilot_gmm.png)

Đường nét đứt nối các điểm P* để dễ đọc, không biểu thị nghiệm nội suy. [Tọa độ front](../results/pilot/fronts.csv) giữ nguyên các giá trị mục tiêu.

## Quyết định trước đợt chạy chính

- Giữ cấu hình 320.032 lượt, kiểm tra đầu ra và khóa thư mục theo phiên bản. Khắc phục các mục còn mở trong [báo cáo rà soát](codex_issuse_found.md), đặc biệt chọn leader và cache NSPSO, xác nhận công thức phân rã MOEA/D. Lần thử này không kích hoạt trường hợp leader vi phạm vì các cá thể NSPSO được đánh giá đều khả thi.
- Kiểm tra lại vùng ít cảm biến trên nhiều seed ở N = 300. Nếu thử thay đổi khởi tạo, báo cáo thành biến thể riêng. Chưa đủ bằng chứng quy nguyên nhân cho decoder hoặc cách khởi tạo.
- PS-MOEA/D-Prob dùng Cover-Shrink, là đối chứng chuyên biệt. Cần xử lý riêng yêu cầu đối chứng thứ hai tối ưu trực tiếp biến hỗn hợp. Khi thay đổi tập đối thủ, xây dựng lại P* rồi tính lại các chỉ số cho mọi phương pháp.
- Sau khi chốt mã, dùng 10 instance × 10 run mỗi N để thống kê theo kế hoạch. Không gộp pilot với dữ liệu lịch sử trước khi sửa decoder.

## Cách đọc và tái lập

- Nhánh `fix1`, commit `03718d38`. Chạy CPU với 32 cá thể, 10.000 thế hệ hoặc ngân sách tương đương, γ = 0,5, β = 1, k = 2, L = 1.000 và R tối đa 500. Lượt 0, seed gốc 42. Ba RDC và Common dùng trực tiếp 42. Direct và PS suy seed từ seed gốc, instance và run bằng CRC32. [Bảng từng run](../results/pilot/runs.csv) lưu seed thực tế.
- Với bốn script chưa có bộ đếm, wrapper đếm từng lần gọi `evaluate`, kể cả truy vấn cache. Hai baseline dùng bộ đếm sẵn có. Đo thời gian thực từ lúc bắt đầu tải mô-đun thuật toán tới khi ghi xong kết quả. Các tiến trình chạy đồng thời, mức tải thay đổi theo thời điểm. Thời gian chỉ dùng để ước lượng vận hành.
- Ghép f1, f2 với bán kính của từng dòng cuối. Kiểm tra độc lập số R dương, miền bán kính, năng lượng theo (10) với sai số tuyệt đối 10⁻⁶ và độ phủ với dung sai 10⁻⁹. Chia hàng rào tại các biên chắc chắn và biên cắt, xét giới hạn hai phía và cực tiểu nội khoảng của tổng các hàm mũ. [Dữ liệu từng nghiệm](../results/pilot/solutions.csv) lưu u hiệu dụng suy từ R > 0, không khôi phục được gene trước giải mã. Đã đối chiếu u gốc của Direct. Lịch sử chỉ có cặp mục tiêu nên kiểm tra phủ độc lập giới hạn ở quần thể cuối.
- Lọc trùng và lấy tập không bị trội của mỗi run (ND). Trong từng instance, tạo P* từ hợp không bị trội của các tập này. Dùng min–max của P* cho cả ba chỉ số. HV lấy điểm `[1.1, 1.1]`, nên có thể vượt 1. Điểm ngoài hộp không góp vào HV. Đã kiểm tra chéo pygmo với diện tích hình chữ nhật theo trục f1. IGD tính từ P* đến từng front. Spread Δ dùng hai điểm biên P* và khoảng cách liên tiếp khi sắp theo f1. Cột số điểm thuộc P* tính theo từng thuật toán, một điểm có thể thuộc nhiều thuật toán.
- P* thay đổi theo instance và tập đối thủ. Để so sánh cùng bộ phương pháp trên uniform và GMM, [bảng ba phương pháp](../results/pilot/three_methods.csv) tính lại với RDC-NSGA-II, Common và Direct. Chỉ so thứ hạng trong từng instance. [Đường hội tụ](../results/pilot/convergence.csv) dùng cận cuối cố định, tại thế hệ 1, 10, 50 và mỗi 100 thế hệ. PS ghi sau nhóm thao tác nên các mốc giữa chỉ gần đúng.
- Kết quả gốc, nhật ký và tham số ở `results/pilot/result_03718d38_seed42/` trong workspace, bị Git bỏ qua. [Mã chạy uniform](../results/pilot/run_fix1.py), [mã chạy GMM](../results/pilot/run_gmm.py) và [mã phân tích](../results/pilot/analyze_fix1.py) chạy từ gốc dự án theo thứ tự đó trên bản sao mới. Khi đã có kết quả gốc, chỉ cần chạy lại bước phân tích. Các script chạy từ chối ghi đè thư mục hoặc log đã có.
