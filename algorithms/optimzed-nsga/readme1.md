# RDC-NSGA-II cải tiến để tăng HV

Code: [optimized_nsga1.py](optimized_nsga1.py). Bài toán, mã hoá nhị phân, decoder từ trái sang phải và constrained domination giữ như [nsga_exp.py](../nsga_exp.py). Ngân sách vẫn là 32 × (10.000 + 1) = 320.032 lần đánh giá mỗi run.

## 1. Vì sao HV của bản gốc thấp

| Nguyên nhân | Dấu hiệu trong pilot | Kỹ thuật xử lý |
|---|---|---|
| Khởi tạo Bernoulli(0,5) chỉ sinh nghiệm quanh N/2 sensor, tìm kiếm không xuống tới vùng ít sensor | Ở N = 300, front bắt đầu từ khoảng 35 sensor (bộ đồng đều) | `init`, `ops` |
| Lật 10 bit một lần làm số sensor bật tăng mạnh khi nghiệm thưa, và phá cấu trúc cục bộ | Năng lượng gần như không giảm sau khoảng 2.500 thế hệ ở N = 300 | `ops` |
| Quần thể chứa nghiệm trùng; crowding distance không trực tiếp hướng tới HV | Front cuối chỉ có 25–29 nghiệm khác nhau trên 32 | `hv` |
| Bán kính bị làm tròn lên số nguyên | Tốn thêm năng lượng, rõ nhất khi N lớn | `real` |

## 2. Bốn kỹ thuật

Mỗi kỹ thuật bật/tắt riêng bằng `--tech`.

**`init` – khởi tạo nhiều mật độ.** Cá thể thứ i bật mỗi sensor với xác suất p_i, cách đều theo thang log từ `min_active`/N (mặc định 3 sensor) đến 0,5. Quần thể đầu nhờ vậy trải dọc cả front.

**`ops` – toán tử giữ cấu trúc cục bộ.**
- *Ghép cặp:* một nửa số thế hệ ghép cha mẹ có f1 gần nhau, nửa còn lại ghép ngẫu nhiên.
- *Crossover* (xác suất 0,5): một nửa đổi một đoạn barrier liên tục, một nửa dùng block crossover gốc.
- *Đột biến:* mỗi con nhận đúng một thay đổi nhỏ, chọn đều trong năm kiểu: đổi chỗ với sensor gần đó, thêm, bớt, gộp hai thành một, tách một thành hai. Gộp và tách lấy ý tưởng từ backward/forward search của PS-MOEA/D (Zhang và cộng sự, 2017), nhưng chọn vị trí ngẫu nhiên và không tốn thêm lần đánh giá.

**`hv` – chọn lọc theo hypervolume.** Bỏ nghiệm trùng (f1, f2). Khi front cuối phải cắt bớt, lần lượt loại nghiệm đóng góp hypervolume ít nhất, thay cho crowding distance; luôn giữ hai đầu front. Đây là tiêu chí của SMS-EMOA (Beume và cộng sự, 2007), áp dụng trong khung (μ + μ) của NSGA-II.

**`real` – bán kính thực.** Vẫn gán tham lam từ trái sang phải, nhưng tính thẳng R thực nhỏ nhất. Với h = x₂ − x₁ − (k−1)R₁, τ = ln(1/γ)/β, G = 2·ln(2/γ)/β:

```
R2 = 0                                                  nếu h <= min(τ, R1)
R2 = min( h/(k-1), max( (h - min(G, R1+τ))/(k-1),
                        (h - min(τ, R1))/k ) )          ngược lại
```

`real` đổi decoder chứ không đổi thuật toán tìm kiếm, nên để tắt theo mặc định. Nếu dùng, nên áp dụng cho mọi thuật toán RDC và Common-Radius để so sánh công bằng.

## 3. Cách chạy

Chạy từ thư mục gốc của project:

```
python3 algorithms/optimzed-nsga/optimized_nsga1.py 300_0                          # init,ops,hv
python3 algorithms/optimzed-nsga/optimized_nsga1.py gmm_300_0 --tech init,ops,hv,real
python3 algorithms/optimzed-nsga/optimized_nsga1.py 300_0 --tech init              # một kỹ thuật
python3 algorithms/optimzed-nsga/optimized_nsga1.py 300_0 --tech none              # đối chứng
```

| `--tech` | Tên trong `results/` |
|---|---|
| `none` | `nsga_base` |
| `init,ops,hv` | `nsga_opt` |
| `init,ops,hv,real` | `nsga_opt_real` |
| khác | `nsga_` + tên các kỹ thuật, ví dụ `nsga_init_ops` |

File kết quả `r/`, `f/`, `pareto/` cùng định dạng với `nsga_exp.py`. `none` dùng cùng toán tử với `nsga_exp.py` nhưng bộ sinh số ngẫu nhiên khác, nên kết quả từng run không trùng nhau.

## 4. Ablation

12 instance (id 0 và 1 của mỗi cỡ N, cả hai bộ dữ liệu), 1 run mỗi instance, γ = 0,5, β = 1, k = 2. HV dùng front tham chiếu và thang chung cho mười biến thể trong bảng, nên không so được với bảng ở nơi khác. IGD, Spread: thấp hơn là tốt.

| Kỹ thuật | HV đồng đều N = 100 / 200 / 300 | HV GMM N = 100 / 200 / 300 | HV TB | IGD TB | Spread TB | f1 nhỏ nhất TB |
|---|---|---|---:|---:|---:|---:|
| không (gốc) | 1,069 / 1,036 / 0,964 | 1,073 / 1,052 / 1,065 | 1,043 | 0,075 | 0,731 | 14,5 |
| init | 1,096 / 1,134 / 1,148 | 1,109 / 1,146 / 1,142 | 1,129 | 0,039 | 0,781 | 2,0 |
| ops | 1,096 / 1,127 / 1,144 | 1,110 / 1,143 / 1,139 | 1,127 | 0,023 | 0,559 | 1,8 |
| hv | 1,055 / 0,992 / 0,938 | 1,075 / 1,082 / 0,930 | 1,012 | 0,093 | 0,775 | 18,0 |
| real | 1,066 / 1,039 / 0,982 | 1,077 / 1,094 / 1,034 | 1,049 | 0,076 | 0,748 | 14,4 |
| init + ops | 1,093 / 1,130 / 1,144 | 1,111 / 1,146 / 1,137 | 1,127 | 0,023 | 0,570 | 1,9 |
| init + hv | 1,094 / 1,137 / 1,153 | 1,112 / 1,148 / 1,143 | 1,131 | 0,042 | 0,834 | 2,0 |
| ops + hv | 1,086 / 1,088 / 1,032 | 1,105 / 1,124 / 1,064 | 1,083 | 0,046 | 0,749 | 10,5 |
| **init + ops + hv** | 1,105 / 1,145 / 1,161 | 1,118 / 1,157 / 1,155 | 1,140 | 0,011 | 0,753 | 1,8 |
| **cả bốn** | 1,108 / 1,148 / 1,163 | 1,120 / 1,158 / 1,158 | 1,143 | 0,012 | 0,741 | 1,9 |

## 5. So sánh với các thuật toán khác (pilot)

30 instance không dùng trong ablation (id 2–6 của mỗi cỡ N, cả hai bộ dữ liệu), 3 run mỗi instance, 320.032 lần đánh giá mỗi run. Mọi nghiệm đều khả thi khi kiểm tra lại bằng lưới độc lập. Front tham chiếu và thang chung cho bảy thuật toán. Trong bảng này, Mixed-Variable NSGA-II và PS-MOEA/D-Prob là **bản bán kính thực**; so sánh khi tất cả dùng bán kính nguyên ở cuối mục.

| Thuật toán | HV đồng đều N = 100 / 200 / 300 | HV GMM N = 100 / 200 / 300 | IGD đồng đều | IGD GMM |
|---|---|---|---|---|
| RDC-NSGA-II gốc | 1,071 / 1,000 / 0,935 | 1,096 / 1,046 / 0,988 | 0,039 / 0,067 / 0,085 | 0,038 / 0,057 / 0,065 |
| RDC-MOEA/D | 1,057 / 1,024 / 1,006 | 1,087 / 1,061 / 1,013 | 0,061 / 0,074 / 0,077 | 0,095 / 0,073 / 0,074 |
| Common-Radius | 0,908 / 0,906 / 0,875 | 0,885 / 0,883 / 0,889 | 0,225 / 0,164 / 0,169 | 0,268 / 0,219 / 0,214 |
| Mixed-Variable NSGA-II | 0,922 / 0,968 / 1,009 | 0,910 / 0,950 / 1,017 | 0,300 / 0,282 / 0,282 | 0,320 / 0,274 / 0,283 |
| PS-MOEA/D-Prob | 0,976 / 0,851 / 0,756 | 1,070 / 0,946 / 0,790 | 0,118 / 0,133 / 0,164 | 0,162 / 0,117 / 0,142 |
| **`nsga_opt`** (init, ops, hv) | 1,111 / 1,142 / 1,160 | 1,120 / 1,139 / 1,164 | 0,011 / 0,013 / 0,013 | 0,013 / 0,013 / 0,015 |
| **`nsga_opt_real`** (cả bốn) | 1,114 / 1,145 / 1,162 | 1,122 / 1,142 / 1,166 | 0,007 / 0,011 / 0,013 | 0,009 / 0,010 / 0,015 |

- Cả hai biến thể thắng năm thuật toán còn lại ở 30/30 instance về HV và IGD. Kết luận về HV không đổi khi lấy log năng lượng, hoặc khi thang chuẩn hoá chỉ tính từ năm thuật toán cũ.
- Spread: `nsga_opt` hơn RDC-NSGA-II gốc ở 18/30 instance, chưa có ý nghĩa thống kê (Wilcoxon p = 0,16).
- Khi cùng số sensor, `nsga_opt` vẫn tốn nhiều năng lượng hơn PS-MOEA/D ở N = 200 và 300 (6–18%); với `real` còn 2–9%.
- Chưa thử: các cấu hình γ, β, k khác.

### Khi các thuật toán khác cũng dùng `init`

Cùng 30 instance × 3 run. Trung bình của sáu nhóm N; front tham chiếu chung cho mười thuật toán nên số liệu có thể lệch nhẹ so với bảng trên.

| Thuật toán | HV gốc | HV với `init` | IGD gốc | IGD với `init` |
|---|---:|---:|---:|---:|
| RDC-NSGA-II | 1,023 | 1,130 | 0,059 | 0,029 |
| RDC-MOEA/D | 1,041 | 1,114 | 0,076 | 0,106 |
| Common-Radius | 0,891 | 0,990 | 0,210 | 0,249 |
| `nsga_opt` (init, ops, hv) | | 1,139 | | 0,013 |

- `init` làm HV của cả ba thuật toán tăng, nên phải áp dụng cho mọi thuật toán khi so sánh.
- Khi cả ba cùng dùng `init`, RDC-NSGA-II thắng RDC-MOEA/D và Common-Radius ở 30/30 instance về HV và IGD.
- `ops` và `hv` tăng thêm so với chỉ `init`: `nsga_opt` thắng `nsga_init` ở 30/30 instance về HV và IGD.

### Khi mọi thuật toán dùng bán kính nguyên

Cùng 30 instance × 3 run, trung bình của sáu nhóm N, front tham chiếu chung cho chín thuật toán.

| Thuật toán | HV | IGD | Spread |
|---|---:|---:|---:|
| **`nsga_opt`** (init, ops, hv) | 1,144 | 0,010 | 0,730 |
| RDC-NSGA-II + init | 1,134 | 0,031 | 0,751 |
| RDC-MOEA/D + init | 1,117 | 0,111 | 0,848 |
| RDC-MOEA/D | 1,052 | 0,075 | 0,861 |
| RDC-NSGA-II | 1,035 | 0,057 | 0,759 |
| Common-Radius + init | 0,991 | 0,251 | 0,875 |
| Mixed-Variable NSGA-II | 0,958 | 0,303 | 0,948 |
| PS-MOEA/D-Prob | 0,925 | 0,135 | 0,861 |
| Common-Radius | 0,903 | 0,212 | 0,944 |

- `nsga_opt` thắng cả tám thuật toán ở 30/30 instance về HV và IGD.
- Khi cùng số sensor, năng lượng của `nsga_opt` so với PS-MOEA/D-Prob ở N = 100 / 200 / 300: −0,8% / +4,4% / +6,2% trên bộ đồng đều, −2,8% / +2,2% / +4,7% trên bộ GMM.
