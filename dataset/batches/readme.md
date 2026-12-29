# Các tập instance cố định (chốt ngày 29/12/2026)

Mỗi file là danh sách tên instance, mỗi dòng một tên. Cả ba tập đều gồm hai bộ dữ liệu (đồng đều và GMM) ở N = 100, 200, 300, và không trùng nhau.

| File | Id | Số instance | Số run | Dùng khi nào |
|---|---|---:|---:|---|
| `tune.txt` | 0, 1 | 12 | 1 | Thử ý tưởng, chọn tham số, ablation. Được dùng bao nhiêu lần cũng được |
| `pilot.txt` | 2–6 | 30 | 3 | So một phiên bản đã chọn với các thuật toán khác |
| `holdout.txt` | 7, 8, 9 | 18 | 3 | Kiểm tra lần cuối, sau khi đã khoá thuật toán và tham số |

## Quy tắc

1. Chọn tham số và kỹ thuật chỉ dựa trên `tune`.
2. Chỉ đưa lên `pilot` phiên bản đã chọn xong. Nếu kết quả `pilot` làm bạn sửa thuật toán, hãy quay lại `tune`.
3. Không chạy `holdout` trước khi khoá thuật toán. Nếu đã xem kết quả `holdout` rồi sửa tiếp, tập này không còn là dữ liệu mới.
4. Mọi thuật toán dùng cùng `--seed 2026`, cùng 10.000 thế hệ (320.032 lần đánh giá), γ = 0,5, β = 1, k = 2, R_max = 500.
5. HV, IGD và Spread chỉ so được khi tính cùng một front tham chiếu. Thêm thuật toán mới thì tính lại cho tất cả.

Bảng chính của paper vẫn chạy đủ 10 instance × 10 run ở mọi N, gồm cả N = 150 và 250; các tập này chỉ phục vụ phát triển.

## Cách chạy

Từ thư mục gốc của project, 10 tiến trình song song:

```
sed 's/$/ --run-end 1 --seed 2026 --result-root results\/tune_v1/' dataset/batches/tune.txt \
  | OMP_NUM_THREADS=1 xargs -P 10 -L1 python3 algorithms/optimzed-nsga/optimized_nsga1.py
```

Với `pilot`, đổi thành `--run-end 3` và `dataset/batches/pilot.txt`. Mỗi phiên bản thuật toán nên có `--result-root` riêng, vì script bỏ qua run đã có file kết quả.

## So với các đối chứng

Kết quả của các đối chứng trên `pilot` nằm sẵn trong `results/pilot_baselines/`. Sau khi chạy phiên bản mới vào, ví dụ, `results/pilot_v2`:

```
python3 metrics/eval_pilot.py --root results/pilot_v2
```

Trên `tune` chưa có sẵn đối chứng, nên truyền thư mục của từng phiên bản cần so:

```
python3 metrics/eval_pilot.py --no-baselines --batch dataset/batches/tune.txt --runs 1 --root results/tune_v1 results/tune_v2
```
