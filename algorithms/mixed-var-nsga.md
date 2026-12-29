# Direct Mixed-Variable NSGA-II

Baseline tối ưu **trực tiếp** trạng thái kích hoạt và bán kính, không dùng decoder `RadiusFormalize`. Mục đích: trả lời yêu cầu của reviewer về so sánh với phương pháp tìm kiếm *without decoders*.

**Bán kính mặc định là số nguyên** từ 1 đến 500, cùng miền với các thuật toán RDC. Khi đó không gian tìm kiếm là *mixed binary-integer*. Bản *mixed binary-continuous* chạy bằng `--radius real` và ghi kết quả dưới tên `mixed_var_nsga_real`.

Code: [mixed-var-nsga.py](mixed-var-nsga.py). Tên trong kết quả: `mixed_var_nsga`.

## 1. Bài toán

Giống hệt B-PSBC trong paper: cùng sensing model, công thức năng lượng (10), ràng buộc và dataset.

$$\min\ f_1=\sum_i u_i,\quad f_2=\sum_i u_iE(R_i)\qquad \text{s.t. } I(x)\ge\gamma\ \ \forall x\in[0,L],\quad u_i\in\{0,1\},\ R_i\in\{1,\dots,500\}$$

Với `--radius real`: $0\le R_i\le 500$, số thực.

## 2. Khác gì RDC-NSGA-II

| | RDC-NSGA-II | Direct Mixed-Variable NSGA-II |
|---|---|---|
| Chromosome | u | (u, R) |
| Bán kính | Decoder tính, số nguyên | Tiến hoá, số nguyên |
| Ràng buộc phủ | Nằm trong decoder | Constrained domination |
| Crossover cho u | Block, kích thước 2 | Giống |
| Mutation cho u | Xác suất 0.3, lật 10 bit | Xác suất 1, lật 1 bit (xem mục 5) |
| Toán tử cho R | Không có | SBX + polynomial mutation |
| Ghép cặp, chọn lọc | Xáo trộn ngẫu nhiên; rank + crowding | Giống, thêm so sánh theo vi phạm |
| Số lần đánh giá | 32 + 32 × 10.000 | Giống |

## 3. Thuật toán

```text
Khởi tạo 32 cá thể: u_i ~ Bernoulli(0.5), u ≠ 0;  R_i đều theo thang log trên [1, 500], làm tròn
Tính (f1, f2) và mức vi phạm CV
Lặp 10.000 thế hệ:
    Ghép cặp ngẫu nhiên các cá thể
    Block crossover: mỗi block 2 sensor lấy cả (u_i, R_i) từ cùng một cha mẹ
    R: SBX, sau đó polynomial mutation, rồi làm tròn về số nguyên gần nhất trong [1, 500]
    u: lật ngẫu nhiên 1 bit
    Tính (f1, f2, CV) cho 32 con
    Gộp cha mẹ và con; xếp hạng bằng constrained domination
    Giữ 32 cá thể theo rank, rồi theo crowding distance
Trả về các nghiệm khả thi của quần thể cuối
```

- **u và R đi cùng nhau khi lai.** Bán kính chỉ có nghĩa khi gắn với đúng sensor, nên tách rời sẽ làm baseline yếu đi.
- **Làm tròn không bảo đảm khả thi.** Con có R làm tròn xuống có thể hở barrier; khi đó CV > 0 và nghiệm bị xếp sau, như mọi nghiệm vi phạm khác.
- **Sensor đang tắt vẫn giữ R trong gen**, để dùng lại khi được bật. Khi tính mục tiêu và ghi kết quả, bán kính hiệu dụng là u_i·R_i.

### Constrained domination (Deb et al., 2002)

Nghiệm a trội nghiệm b nếu: (1) a khả thi, b không; hoặc (2) cả hai không khả thi và CV(a) < CV(b); hoặc (3) cả hai khả thi và a trội Pareto b.

### Mức vi phạm CV

$$CV=\frac{1}{\gamma L}\int_0^L\max(0,\ \gamma-I(x))\,dx\ \in[0,1]$$

CV được tính **chính xác, không lấy mẫu trên lưới**. I(x) chỉ đổi dạng tại các biên x_i ± (k−1)R_i và x_i ± kR_i. Giữa hai biên liên tiếp, I là tổng của một hàm mũ giảm và một hàm mũ tăng. Hàm này lồi, nên cực tiểu (valley point) và tích phân đều có công thức đóng. Các đoạn nằm trong vùng chắc chắn có I ≥ 1 nên được bỏ qua.

Hàm `coverage_violation` nhận tọa độ và bán kính bất kỳ, nên dùng được làm checker chung cho mọi thuật toán.

## 4. Tham số

| Tham số | Mặc định | Nguồn |
|---|---|---|
| Population / generations | 32 / 10.000 | Như paper |
| SBX: p_c, η_c | 0.9, 15 | Duro et al. (2023) |
| Polynomial mutation: p_m, η_m | 0.1, 20 | Duro et al. (2023) |
| Lật bit: `--pm-u`, `--n-flip` | 1.0, 1 | Pilot, mục 5 |
| Khởi tạo R: `--init-r` | `log` | Pilot, mục 5 |

**Cách trích dẫn.** Ý tưởng "mỗi loại biến một bộ toán tử, tiến hoá đồng thời" là của Li et al. (2013, MIES); Duro et al. (EJOR 307(1), 2023) áp dụng lại và dùng NSGA-II mixed-integer làm đối thủ so sánh. Bản này **theo khuôn mẫu đó, không tái hiện nguyên bản**: phần nhị phân, cách ghép cặp (không dùng binary tournament) và cách đo vi phạm được chọn cho khớp RDC-NSGA-II. Gợi ý câu viết:

> We implemented a direct mixed-variable NSGA-II with type-specific variation operators, following the simultaneous approach of Li et al. and Duro et al., and constrained domination [Deb et al.].

## 5. Pilot

Mỗi run dùng đủ 320.032 lần đánh giá, cấu hình mặc định (γ = 0.5, β = 1, k = 2). **Số liệu trong mục này lấy từ bản bán kính thực và từ decoder RDC trước khi sửa**, chỉ dùng để giải thích cách chọn tham số. So sánh hiện hành: `python3 metrics/eval_pilot.py`.

### Chọn tham số

HV trung bình 2 run trên `100_0`, chuẩn hoá theo miền của RDC-NSGA-II, reference point (1.1, 1.1). Dòng RDC là trung bình 10 run.

| Cấu hình | HV |
|---|---:|
| Lật 10 bit như RDC, η_c = 20, p_m = 1/N, khởi tạo đều | 0.075 |
| Tham số Duro, lật 10 bit, khởi tạo đều | 0.574 |
| Tham số Duro, lật 1 bit, khởi tạo đều | 0.747 |
| **Tham số Duro, lật 1 bit, khởi tạo log (mặc định)** | **0.791** |
| RDC-NSGA-II | 1.049 |

- **Không dùng mức lật 10 bit của RDC.** Decoder tính lại bán kính sau mỗi lần lật, còn ở đây thì không. Quần thể nhanh chóng chỉ còn 1–4 mẫu kích hoạt và gần như đứng yên từ thế hệ 1000.
- **Khởi tạo log** cho kết quả tốt hơn khởi tạo đều trên cả 5 instance đã thử (HV chuẩn hoá theo miền chung).

### So với RDC-NSGA-II

HV chuẩn hoá theo **miền chung** của các thuật toán trong pilot, reference point (1.1, 1.1). RDC lấy trung bình 10 run có sẵn; baseline chỉ có 1–2 run.

| Instance | HV RDC | HV baseline | f1 RDC | f1 baseline | f2 nhỏ nhất: RDC / baseline |
|---|---:|---:|---|---|---|
| 100_0 | 1.025 | 0.923 | 5–50 | 2–14 | 4.054 / 16.031 |
| 100_1 | 0.999 | 0.996 | 3–46 | 2–12 | 4.292 / 14.636 |
| 200_0 | 0.868 | **0.916** | 20–80 | 6–17 | 2.250 / 11.292 |
| 300_0 | 0.859 | **1.005** | 38–128 | 10–20 | 1.469 / 9.819 |
| 300_1 | 0.802 | **0.932** | 34–111 | 7–19 | 1.660 / 11.880 |

**Hai thuật toán tìm ra hai vùng khác nhau của Pareto front.** Baseline tìm vùng ít sensor, năng lượng cao; RDC tìm vùng nhiều sensor, năng lượng thấp. Từ N = 200, RDC không có nghiệm ít sensor, nên baseline có HV cao hơn trong pilot này. Cần xử lý trước khi chạy hàng loạt, xem mục 7.

Thời gian chạy: khoảng 25–75 giây/run trên máy này, khi chạy 3–4 tiến trình song song.

## 6. Cách chạy và kết quả

```bash
python3 algorithms/mixed-var-nsga.py 100_0 --max-gen 100 --run-end 1 --result-root /tmp/test   # chạy thử
python3 algorithms/mixed-var-nsga.py 100_0                                                     # 10 run đầy đủ
```

Cấu hình mặc định ghi vào `results/result/`; cấu hình khác ghi vào `results/result_<gamma>_<beta>_<k>/`. Run đã đủ file sẽ được bỏ qua. Seed của từng run suy ra từ `--seed`, tên dataset và số run, nên chạy lại cho cùng kết quả.

| File | Nội dung |
|---|---|
| `pareto/mixed_var_nsga/*.csv` | f1, f2 của các nghiệm khả thi cuối cùng |
| `r/…`, `u/…` `*.txt` | Vector bán kính và vector kích hoạt, cùng thứ tự dòng với `pareto/` |
| `f/…/*.csv` | f1, f2 của mọi thế hệ, cùng định dạng `nsga_exp.py`; nghiệm không khả thi ghi `inf inf` |
| `history/…/*.csv` | Mỗi 100 thế hệ: số nghiệm khả thi, CV, f1 và f2 tốt nhất |
| `mixed_var_nsga_runs.csv` | Seed, tham số, runtime, số lần đánh giá, thống kê khả thi của từng run |
| `mixed_var_nsga_time.csv` | Runtime, cùng định dạng các thuật toán khác |

## 7. Lưu ý

1. **Không dùng `metrics/calc_hv_stat.py` để so baseline này.** Script chia cho giá trị lớn nhất riêng của từng file. Quần thể đầu của baseline có năng lượng rất lớn, nên HV sẽ gần 1 một cách giả tạo. Dùng chuẩn hoá chung (`*_shared.py`).
2. **Các script trong `metrics/` chưa có `mixed_var_nsga`** trong danh sách thuật toán. Khi thêm vào phải tạo lại reference front, và IGD của mọi thuật toán sẽ thay đổi.
3. **RDC thiếu vùng ít sensor khi N lớn.** Khởi tạo Bernoulli(0.5) bắt đầu với khoảng N/2 sensor bật, có thể là một nguyên nhân (chưa kiểm chứng). Hướng thử đơn giản: khởi tạo với nhiều mật độ kích hoạt khác nhau, áp dụng cho mọi thuật toán.
4. **Nghiệm RDC đang lưu có vi phạm ràng buộc.** Kiểm tra bằng `coverage_violation` trên 3 run của mỗi instance:

   | Thuật toán | N = 100 | N = 200 | N = 300 |
   |---|---:|---:|---:|
   | RDC-NSGA-II | 16% | 57% | 90% |
   | RDC-MOEA/D | 16% | 54% | 84% |
   | Common-Radius | 0% | 0% | 0% |

   Khe hở rất hẹp (trung vị của tích phân thiếu hụt dưới 0.07 trên barrier dài 1000), nhưng I(x) tụt xuống khoảng 0.37–0.39, dưới γ = 0.5. Nguyên nhân: valley point cộng cả hai hàm mũ mà không xét sensor đã hết tầm kR_U, thường gặp khi một sensor có R_U = 1. Nên sửa decoder trước khi so sánh chính thức.
5. Nếu không có nghiệm khả thi nào, file `pareto/` rỗng và `pandas.read_csv` sẽ báo lỗi. Trong pilot với R_max = 500, mọi quần thể cuối đều khả thi 32/32.
