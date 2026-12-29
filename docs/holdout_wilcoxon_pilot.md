# Kiểm định Wilcoxon trên holdout

Pilot có **1.260 run**. Mỗi thuật toán chạy 10 lần trên mỗi instance trong tập 18 instance. Kiểm định riêng cho Uniform và GMM tại N = 100, 200 và 300. [Danh sách holdout](../dataset/batches/holdout.txt)

Mỗi run dùng 32 cá thể và 300 thế hệ để thử quy trình, tức 9.632 lượt đánh giá ứng viên theo cấu hình. Các phương pháp dùng bán kính nguyên, seed gốc 2026, k = 2, β = 1, γ = 0,5 và R tối đa 500. Optimized NSGA1 chạy với `init,ops,hv`. Hai baseline mới là Direct Mixed-Variable NSGA-II và PS-MOEA/D-Prob.

Đã kiểm tra lại 40.320 dòng bán kính và mục tiêu. Có 0 dòng vi phạm và 0 run không còn front khả thi. Chỉ tính chỉ số trên front khả thi đã loại trùng và điểm bị trội. Mỗi instance dùng chung P* từ hợp không bị trội của cả bảy phương pháp. Chuẩn hóa min–max theo P*, HV tại [1.1, 1.1], IGD và Spread Delta dùng cùng P*.

Lấy trung bình từng chỉ số qua 10 run, sau đó ghép các trung bình theo ID instance. Wilcoxon hai phía dùng phân phối chính xác qua hoán đổi dấu, hạng trung bình khi đồng hạng và bỏ chênh lệch 0 sau khi làm tròn 12 chữ số. Hiệu ứng rank-biserial nằm trong [−1, 1], với dấu dương có lợi cho thuật toán ở cột so sánh chính.

Holm áp dụng tại α = 0,05 theo từng nhóm phân bố × N × chỉ số. Nhóm RDC-NSGA-II có năm đối thủ theo yêu cầu reviewer. Nhóm Optimized NSGA1 có sáu đối thủ, gồm RDC-NSGA-II gốc. Một nhóm có ba cặp instance nên p hai phía thấp nhất là 0,25. Tăng số run trên mỗi instance giúp ước lượng trung bình tốt hơn, còn số cặp vẫn là ba.

## Số phép kiểm định theo kết luận

| Thuật toán so sánh chính | Chỉ số | Thắng | Chưa thấy khác biệt có ý nghĩa | Thua | Thiếu dữ liệu |
|---|---|---:|---:|---:|---:|
| RDC-NSGA-II | HV | 0 | 30 | 0 | 0 |
| RDC-NSGA-II | IGD | 0 | 30 | 0 | 0 |
| RDC-NSGA-II | Spread | 0 | 30 | 0 | 0 |
| Optimized NSGA1 | HV | 0 | 36 | 0 | 0 |
| Optimized NSGA1 | IGD | 0 | 36 | 0 | 0 |
| Optimized NSGA1 | Spread | 0 | 36 | 0 | 0 |

## Optimized NSGA1 so với RDC-NSGA-II gốc

Optimized có HV cao hơn và IGD thấp hơn trên cả 18 trung bình theo instance. Spread Delta thấp hơn trên cả ba instance Uniform tại N = 200 và N = 300. Bốn nhóm còn lại đều nghiêng về RDC-NSGA-II gốc. Các hướng này được ghi nhận ở ngân sách pilot 300 thế hệ.

Trong mỗi ô, thứ tự là rank-biserial / p gốc / p Holm.

| Phân bố | N | HV | IGD | Spread Delta |
|---|---:|---|---|---|
| Uniform | 100 | 1.000 / 0.250 / 1.000 | 1.000 / 0.250 / 1.000 | -1.000 / 0.250 / 1.000 |
| Uniform | 200 | 1.000 / 0.250 / 1.000 | 1.000 / 0.250 / 1.000 | 1.000 / 0.250 / 1.000 |
| Uniform | 300 | 1.000 / 0.250 / 1.000 | 1.000 / 0.250 / 1.000 | 1.000 / 0.250 / 1.000 |
| GMM | 100 | 1.000 / 0.250 / 1.000 | 1.000 / 0.250 / 1.000 | -1.000 / 0.250 / 1.000 |
| GMM | 200 | 1.000 / 0.250 / 1.000 | 1.000 / 0.250 / 1.000 | -1.000 / 0.250 / 1.000 |
| GMM | 300 | 1.000 / 0.250 / 1.000 | 1.000 / 0.250 / 1.000 | -1.000 / 0.250 / 1.000 |

## Tệp kết quả

- Toàn bộ p gốc, p Holm, W, số cặp, kích thước hiệu ứng và kết luận từng phép kiểm định. [wilcoxon_holm.csv](../results/holdout_stats/wilcoxon_holm.csv)
- Số thắng, chưa có khác biệt có ý nghĩa và thua theo đối thủ và chỉ số. [summary.csv](../results/holdout_stats/summary.csv)
- Trung bình trên từng instance và các chỉ số gốc của từng run. [instance_means.csv](../results/holdout_stats/instance_means.csv) · [run_metrics.csv](../results/holdout_stats/run_metrics.csv)
- Mã chạy và tính lại thống kê từ dữ liệu gốc. [run.py](../results/holdout_stats/run.py) · [eval_holdout.py](../metrics/eval_holdout.py)
