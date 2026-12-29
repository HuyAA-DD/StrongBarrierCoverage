# PS-MOEA/D-Prob

Baseline chuyên biệt cho barrier coverage: PS-MOEA/D của Zhang et al. (*Problem Specific MOEA/D for Barrier Coverage with Wireless Sensors*, IEEE Trans. Cybernetics 47(11), 2017), chuyển từ mô hình disk sang mô hình probabilistic của B-PSBC.

Code: [ps-moead-prob.py](ps-moead-prob.py). Tên trong kết quả: `ps_moead_prob`.

**Baseline này vẫn có bước sửa nghiệm** (Cover-Shrink tính bán kính), nên nó đáp ứng vế *specialized heuristics* của reviewer, không đáp ứng vế *without decoders*. Vế sau do [mixed-var-nsga.md](mixed-var-nsga.md) đảm nhiệm.

## 1. Khác gì bài gốc

| | PS-MOEA/D gốc | PS-MOEA/D-Prob |
|---|---|---|
| Phủ một điểm | Nằm trong ít nhất một đĩa | I(x) ≥ γ, cộng dồn tín hiệu, cắt tại kR |
| Mục tiêu | Năng lượng, số sensor, bán kính lớn nhất | Số sensor f1, năng lượng f2 |
| Năng lượng | Σ ρ·r^κ | Công thức (10) của paper |
| Cover-Shrink | Hai đĩa chạm nhau | Hai sensor vừa đủ I(x) ≥ γ (mục 3) |
| R vượt R_max | Không nêu cách xử lý | Cắt về R_max, tính CV, so sánh theo CV trước |
| Bán kính | Số thực | Số nguyên (mặc định); số thực với `--radius real` |

## 2. Thuật toán

```text
Khởi tạo 32 bài toán con; u_i ~ Bernoulli(0.5), u ≠ 0; sửa bằng Cover-Shrink
Lặp đến khi hết 320.032 lần đánh giá:
    Với mỗi bài toán con i, thực hiện với xác suất prob_i:
        Crossover một điểm (0.8) giữa x_i và x_t; con tốt hơn thay x_i và x_t nếu cải thiện
        Mutation hoán đổi (0.2): đổi chỗ một sensor bật với một sensor tắt gần nó
        Nếu x_i vừa được cải thiện:
            Forward : sensor có R lớn nhất -> hai sensor tắt hai bên; thử thay x_{i+1}
            Backward: hai sensor bật gần nhau nhất -> một sensor tắt ở giữa; thử thay x_{i-1}
    Cập nhật nadir
Trả về các nghiệm khả thi của quần thể cuối
```

Mọi nghiệm mới đều qua Cover-Shrink trước khi đánh giá. Sensor bị thu về R = 0 được tắt hẳn trong gen.

- **Bài toán con.** λ_i = (i/33, 1 − i/33); i càng lớn thì càng nhiều sensor và ít năng lượng. Nhờ vậy forward (thêm sensor) đi tới i+1, backward đi tới i−1, đúng như bài gốc.
- **So sánh nghiệm.** Theo cặp (CV, g). CV = 0 là khả thi và luôn đứng trước. g là Tchebycheff trên mục tiêu đã chuẩn hoá theo điểm lý tưởng z và nadir:

$$g(x\mid\lambda)=\max_m \frac{1}{\lambda_m}\cdot\frac{f_m(x)-z_m}{z_m^{nad}-z_m}$$

- **Phân bổ tài nguyên.** prob_i tỉ lệ với hệ số nhị thức C(32, i) như bài gốc, chia cho giá trị lớn nhất và chặn dưới bởi 0.1. Bài toán con ở giữa được chọn nhiều hơn.

## 3. Cover-Shrink cho mô hình probabilistic

Gọi c = k − 1 và D là khoảng cách giữa hai mép vùng chắc chắn của hai sensor kề nhau, D = d − c(R₁ + R₂). Đặt:

- s = ln(1/γ)/β: đuôi dài nhất mà **một** sensor còn đạt γ.
- G = 2·ln(2/γ)/β: khe lớn nhất mà **hai** sensor cộng dồn còn đạt γ ở điểm giữa.

Cặp sensor phủ kín khoảng giữa khi và chỉ khi D ≤ 0, hoặc đồng thời D ≤ G, D ≤ R₁ + s, D ≤ R₂ + s và D ≤ R₁ + R₂. Đây cũng là điều kiện `pair_ok` mà các thuật toán RDC dùng. Giải ra bán kính nhỏ nhất:

| Trường hợp | R nhỏ nhất |
|---|---|
| Phủ tới biên cách e | max((e − s)/c, e/k) |
| Cặp cách d, hai bán kính bằng nhau | min(d/(2c), max((d − G)/(2c), (d − s)/(2c + 1), d/(2k))) |
| Hàng xóm đã có R₁; đặt q = d − cR₁ | min(q/c, max((q − min(G, R₁ + s))/c, (q − min(s, R₁))/k)) |

Các bước:

1. **Cover.** Mỗi sensor lấy giá trị lớn hơn trong hai bán kính cần cho hai khoảng kề bên. Hai sensor ngoài cùng phải phủ thêm tới biên.
2. **Shrink.** Đi từ trái sang phải, bỏ qua hai sensor ngoài cùng. Mỗi sensor thu về bán kính nhỏ nhất còn giữ được cả hai bên. Nếu hai hàng xóm đã tự phủ kín, R = 0 và sensor được tắt.

**Bán kính nguyên (mặc định).** Mọi giá trị trong bảng trên được làm tròn lên. Độ phủ không giảm khi R tăng, nên đó đúng là số nguyên nhỏ nhất thoả điều kiện, giống cách decoder RDC thử R = 1, 2, 3… Bước Shrink tính theo bán kính đã làm tròn của hàng xóm. `--radius real` giữ giá trị thực và ghi kết quả dưới tên `ps_moead_prob_real`.

Nghiệm trả về luôn phủ kín, trừ khi có R vượt 500.

## 4. Chỗ bài gốc không rõ và cách hiểu ở đây

| Chỗ trong bài | Vấn đề | Cách làm |
|---|---|---|
| Alg. 3, dòng 18 | Ghi `min(...)`; khi đó một bên bị hở | Dùng `max(...)`, khớp với lời văn "shrink by min(o₁, o₂)" |
| Alg. 2, dòng 9 | Gán y₁ sau khi so sánh y₂ | Gán y₂ |
| Alg. 2, dòng 4 và lời văn | Không nhất quán về nghiệm bị thay | Con tốt hơn thử thay cả x_i và x_t |
| Alg. 4, "two nearest genes" | Hai sensor sát g gần như không chia được vùng phủ | Chọn sensor tắt gần tâm hai nửa vùng phủ của g (`--ls-target half`) |
| Alg. 1, dòng 13 | Không nói cập nhật prob thế nào | Giữ cố định theo nhị thức, sàn 0.1 (`--p-min`) |
| Mutation, "relatively small interval" | Không cho giá trị | ±5 sensor (`--window`) |
| Chuẩn hoá mục tiêu | Không nêu | Theo z và nadir của quần thể |

Vì có các lựa chọn này, nên gọi đây là bản **chuyển thể**, không phải bản tái hiện. Gợi ý câu viết:

> We adapted PS-MOEA/D [Zhang et al., 2017] to the probabilistic sensing model by replacing its disk-tangency repair with the smallest radii that satisfy $I(x)\ge\gamma$, and by using the two objectives of B-PSBC. The decomposition, variation, and local search operators follow the original algorithm.

## 5. Tham số

| Tham số | Mặc định | Nguồn |
|---|---|---|
| Crossover / mutation | 0.8 / 0.2 | Table I của bài gốc |
| Láng giềng | 5 | Table I của bài gốc |
| Số bài toán con | 32 | Bằng quần thể của RDC (bài gốc dùng 100) |
| Ngân sách | 32 × (10.000 + 1) lần đánh giá | Bằng RDC-NSGA-II |
| R_max | 500 | Paper |
| `--p-min`, `--ls-target` | 0.1, `half` | Pilot dưới đây |

Pilot chọn tham số: 2 run mỗi instance, đủ ngân sách, HV chuẩn hoá chung giữa bốn cấu hình, reference point (1.1, 1.1). Ba instance này không dùng trong bảng so sánh ở mục 6.

| Cấu hình | 100_1 | 200_1 | 300_1 | Trung bình |
|---|---:|---:|---:|---:|
| Nhị thức nguyên bản (sàn 0) | 0.320 | 0.312 | 0.198 | 0.276 |
| **Sàn 0.1, `half` (mặc định)** | **0.938** | 0.792 | 0.755 | **0.828** |
| Chia đều (sàn 1), `half` | 0.817 | **0.849** | **0.790** | 0.819 |
| Sàn 0.1, `nearest` | 0.894 | 0.797 | 0.746 | 0.812 |

- **Nhị thức nguyên bản quá yếu:** các bài toán con ở hai đầu gần như không bao giờ được chọn, quần thể cuối chỉ còn 3–6 nghiệm khác nhau.
- Ba cấu hình còn lại chênh nhau ít. Chia đều tốt hơn ở N = 200 và 300, nên thử lại nếu cần baseline mạnh nhất ở N lớn.

## 6. Pilot so sánh

3 run mỗi instance, decoder RDC đã sửa, cấu hình γ = 0.5, β = 1, k = 2. HV và IGD chuẩn hoá theo miền chung của mọi thuật toán trong bảng. Mọi nghiệm được kiểm tra lại bằng lưới độc lập: **không có vi phạm**.

HV (cao hơn là tốt hơn):

| Thuật toán | 100_0 | 200_0 | 300_0 |
|---|---:|---:|---:|
| **PS-MOEA/D-Prob** | 1.043 | 0.857 | 0.746 |
| RDC-NSGA-II | 1.141 | 0.976 | 0.906 |
| RDC-MOEA/D, cùng ngân sách | 1.116 | 1.024 | 1.031 |
| RDC-NSPSO | 1.041 | 0.893 | 0.816 |
| Common-Radius | 1.109 | 0.895 | 0.770 |
| Direct Mixed-Variable | 1.128 | 0.993 | 0.705 |

IGD (thấp hơn là tốt hơn):

| Thuật toán | 100_0 | 200_0 | 300_0 |
|---|---:|---:|---:|
| **PS-MOEA/D-Prob** | 0.076 | 0.124 | 0.165 |
| RDC-NSGA-II | 0.014 | 0.071 | 0.087 |
| RDC-MOEA/D, cùng ngân sách | 0.033 | 0.076 | 0.057 |
| RDC-NSPSO | 0.023 | 0.097 | 0.117 |
| Common-Radius | 0.127 | 0.158 | 0.211 |
| Direct Mixed-Variable | 0.251 | 0.287 | 0.464 |

**Baseline này tìm nghiệm tốt nhưng trong vùng hẹp.** 35–48% nghiệm của nó nằm trên front chung, cao nhất trong bảng ở cả ba instance. Tuy nhiên front chỉ trải trên 58–88 sensor ở `300_0`, so với 39–108 của RDC-NSGA-II, nên HV và IGD kém hơn.

Thời gian: khoảng 28, 63 và 103 giây/run ở N = 100, 200, 300, khi chạy 9 tiến trình song song.

Mỗi cỡ N chỉ có một instance và 3 run, nên các thứ hạng này mới là dấu hiệu, chưa phải kết luận thống kê.

## 7. Cách chạy và kết quả

```bash
python3 algorithms/ps-moead-prob.py 100_0 --max-gen 100 --run-end 1 --result-root /tmp/test   # chạy thử
python3 algorithms/ps-moead-prob.py 100_0                                                     # 10 run đầy đủ
```

Cấu hình mặc định ghi vào `results/result/`; cấu hình khác ghi vào `results/result_<gamma>_<beta>_<k>/`. Run đã đủ file sẽ được bỏ qua. Cùng `--seed`, dataset và số run cho cùng kết quả.

| File | Nội dung |
|---|---|
| `pareto/ps_moead_prob/*.csv` | f1, f2 của các nghiệm khả thi cuối cùng |
| `r/…/*.txt` | Vector bán kính, cùng thứ tự dòng với `pareto/` |
| `f/…/*.csv` | f1, f2 của quần thể sau mỗi 32 lần đánh giá, cùng định dạng `nsga_exp.py` |
| `history/…/*.csv` | Mỗi 100 thế hệ: số nghiệm khả thi, CV, f1 và f2 tốt nhất |
| `ps_moead_prob_runs.csv` | Seed, tham số, runtime, số lần đánh giá, số lần mỗi toán tử cải thiện nghiệm |

## 8. Lưu ý

1. **Số liệu ở mục 5 và 6 lấy từ bản bán kính thực**, trước khi chuyển sang số nguyên cho cùng miền với RDC. So sánh hiện hành: `python3 metrics/eval_pilot.py`.
2. **Số liệu RDC-MOEA/D ở mục 6 lấy từ bản cũ của `moead_exp.py`** (2 con cho mỗi bài toán con, chạy `--max-gen 5000` để cùng ngân sách). Bản hiện tại đánh giá 1 con cho mỗi bài toán con, nên 10.000 thế hệ mặc định đã đúng 320.032 lần đánh giá, không cần `--max-gen 5000` nữa.
3. **Các script trong `metrics/` chưa có `ps_moead_prob`.** Khi thêm vào phải tạo lại reference front, và IGD của mọi thuật toán sẽ thay đổi. Nên dùng các script `*_shared.py`.
