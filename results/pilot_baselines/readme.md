# Kết quả đối chứng trên `dataset/batches/pilot.txt`

30 instance × 3 run (0–2), 10.000 thế hệ, 320.032 lần đánh giá, γ = 0,5, β = 1, k = 2, R_max = 500, seed gốc 2026. Chép từ các pilot ngày 29/12/2026, code ở commit `03718d38` hoặc tương đương.

| Thư mục | Thuật toán |
|---|---|
| `nsga` | RDC-NSGA-II gốc |
| `moead` | RDC-MOEA/D, bản đánh giá một con cho mỗi bài toán con |
| `weak_decoder` | Common-Radius (`common_decoder.py`) |
| `mixed_var_nsga` | Direct Mixed-Variable NSGA-II |
| `ps_moead_prob` | PS-MOEA/D-Prob |
| `nsga_opt` | `optimized_nsga1.py`, `--tech init,ops,hv` |
| `nsga_opt_real` | `optimized_nsga1.py`, `--tech init,ops,hv,real` |
| `nsga_init` | `optimized_nsga1.py`, `--tech init` |
| `moead_init` | RDC-MOEA/D, `--init multi` |
| `weak_decoder_init` | Common-Radius, `--init multi` |

So một phiên bản mới với các đối chứng này:

```
python3 metrics/eval_pilot.py --root results/<thư mục phiên bản mới>
```

- Thư mục `f/` (lịch sử hội tụ, khoảng 5 GB) chỉ có trên máy này, git bỏ qua.
- Không dùng `*_time.csv` để so thời gian chạy: các run chạy song song, với tải máy khác nhau.
- Nếu đổi decoder, ngân sách hoặc tham số cảm nhận, phải chạy lại toàn bộ đối chứng.
