# Codemap: RDC-MOEA cho Probabilistic Strong Barrier Coverage

Bài toán: chọn sensor bật/tắt và bán kính để phủ kín hàng rào `[0, 1000]`, tối thiểu đồng thời số sensor hoạt động (f1) và tổng năng lượng (f2). Thuật toán chỉ tiến hoá vector nhị phân; decoder `RadiusFormalize` sinh bán kính.

**Luôn chạy lệnh từ thư mục gốc của project.** Mọi script Python dùng đường dẫn tương đối (`./dataset`, `./results/...`).

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `algorithms/` | Thuật toán chính của paper |
| `scripts/` | Script chạy hàng loạt, sinh dataset |
| `metrics/` | Tạo reference front, tính HV / IGD / Spread / runtime. `eval_pilot.py`: so một phiên bản mới với `results/pilot_baselines/` |
| `plotting/` | Vẽ Pareto front, hội tụ, mô hình cảm biến |
| `dataset/` | `uniform/`: 50 instance đồng đều `<N>_<id>.txt`, N = 100–300, id = 0–9. `gmm/`: 30 instance không đồng đều `gmm_<N>_<id>.txt`, N = 100, 200, 300. Khi chạy chỉ truyền tên, ví dụ `100_0` hoặc `gmm_100_0`; `algorithms/dataset_path.py` tự chọn thư mục. `batches/`: ba tập con cố định `tune`, `pilot`, `holdout` để chạy thử, xem `batches/readme.md` |
| `results/` | Kết quả thô theo từng cấu hình (khoảng 63 GB) |
| `results/summary/` | Bảng CSV tổng hợp |
| `figures/` | Ảnh xuất ra |
| `docs/` | Paper full, tóm tắt, yêu cầu revision, slide, LaTeX phần thực nghiệm |
| `other_paper/` | Code và dữ liệu của **paper khác** (3 mục tiêu), không dùng cho paper này |
| `archive/` | Bản NSPSO thử nghiệm cũ, file nháp |
| `logs/` | Log các lần chạy |

## Luồng xử lý

```text
dataset/*/*.txt
   │  scripts/run_*.sh → algorithms/*.py
   ▼
results/result*/{f,pareto,r}/<thuật toán>/
   │  metrics/gen_approx_pareto.py      (gộp front của mọi thuật toán)
   ▼
results/result*/pareto/approx/
   ├─ metrics/*.py  → results/summary/*.csv, figures/hv_*.png
   └─ plotting/*.py → figures/*.png
```

## Thuật toán (`algorithms/`)

| File | Tên trong paper | Ghi chú |
|---|---|---|
| `nsga_exp.py` | RDC-NSGA-II (đề xuất chính) | Có `--max-gen`, `--run-start`, `--run-end` |
| `moead_exp.py` | RDC-MOEA/D | Cùng decoder, khác backbone |
| `nspso_exp.py` | RDC-NSPSO | Cùng decoder, khác backbone |
| `common_decoder.py` | Common-Radius NSGA-II (ablation) | Một bán kính chung nhỏ nhất, tìm nhị phân |
| `mixed-var-nsga.py` | Direct Mixed-Variable NSGA-II (baseline revision) | Không dùng decoder; mô tả ở `mixed-var-nsga.md` |
| `ps-moead-prob.py` | PS-MOEA/D-Prob (baseline revision) | PS-MOEA/D (Zhang et al., 2017) chuyển sang mô hình probabilistic; mô tả ở `ps-moead-prob.md` |
| `radius_decoder.py` | RadiusFormalize | Decoder dùng chung cho ba thuật toán RDC, điều kiện phủ `pair_ok` và checker `coverage_violation` |
| `gpu_utils.py` | – | Chọn CuPy hoặc NumPy; phải nằm cùng thư mục với các file trên |

Hàm ứng với paper (decoder nằm trong `radius_decoder.py`, phần còn lại trong `nsga_exp.py`):

| Paper | Hàm |
|---|---|
| Alg. 1, vòng tiến hoá | `main` |
| Alg. 2, OutermostSensor | `RadiusDecoder._outermost` |
| Alg. 3, InteriorSensorPair | `RadiusDecoder._next_sensor`, `pair_ok` |
| Alg. 4, RadiusFormalize | `RadiusDecoder.decode` |
| Alg. 5–6, crossover / mutation | `crossover` (block = 2), `mutation` (10 lần lật bit) |
| Công thức (10), năng lượng | `calc_energy_consumption` |
| Selection | `non_dominated_rank`, `calc_crowding_distance` |

## Script chạy (`scripts/`)

| File | Việc |
|---|---|
| `run_datasets.sh` | MOEA/D, NSGA-II, NSPSO cho một cấu hình. Biến: `DATASETS`, `GAMMA`, `BETA`, `K`, `GPU_IDS`, `MAX_JOBS_PER_GPU` |
| `run_parameter_sweeps.sh` | Quét gamma, beta, k (gọi `run_datasets.sh`) |
| `run_k_sweeps.sh` | Chỉ quét k, mặc định instance `*_0` |
| `run_weak_decoder.sh` | Chạy ablation Common-Radius |
| `run_rmn_datasets.sh` | Bản cũ, chạy tuần tự MOEA/D và NSGA-II |
| `create_result_folder.sh` | Tạo sẵn thư mục kết quả |
| `generateCoordinate.py` | Sinh dataset ngẫu nhiên. **Chạy là ghi đè `dataset/uniform/300_*.txt`** |
| `generate_gmm.py` | Sinh `dataset/gmm/gmm_*.txt` (Gaussian mixture, seed cố định, không ghi đè file đã có) |

## Kết quả (`results/`)

Tên thư mục: `result_<gamma>_<beta>_<k>`. Riêng `result/` là cấu hình mặc định (0.5, 1.0, 2.0).

| Trong mỗi thư mục | Nội dung |
|---|---|
| `f/<algo>/<algo>_<N>_<id>_<run>.csv` | f1 f2 của mọi thế hệ (32 dòng/thế hệ); dòng đầu là giá trị lớn nhất (z_nad) |
| `pareto/<algo>/...csv` | f1, f2 của quần thể cuối |
| `r/<algo>/...txt` | Vector bán kính của quần thể cuối |
| `pareto/approx/` | `<N>_<id>.csv`: reference front chung; `<algo>_<N>_<id>.csv`: front gộp theo thuật toán |
| `<algo>_time.csv` | pop_size, max_gen, dataset, run, giây |

Hai thư mục k = 1.5 cũ: `..._before_fix_20260617_173710` (trước khi sửa lỗi) và `..._partial_...` (rỗng).

## Bảng/hình trong paper lấy từ đâu

| Trong paper | Script | Kết quả |
|---|---|---|
| Table 3 (HV) | `metrics/calc_hv_stat.py` | `hv_summary_by_dataset.csv` |
| Table 4 (IGD) | `metrics/calc_igd_stat.py` | Bản CSV **cũ** trong commit `4756ed3`, xem lưu ý 3 |
| Fig. 5 | `metrics/calc_igd.py` | hiện lên màn hình |
| Table 5 (HV ablation) | `metrics/calc_hv_ablation_shared.py` | `hv_ablation_shared_summary.csv` |
| Table 6 (IGD ablation) | `metrics/calc_igd_stat.py` | `igd_summary_by_dataset.csv` |
| Fig. 13 (độ nhạy k) | `metrics/calc_k_sensitivity_tables.py` | `k_sensitivity_*_summary.csv`, xem lưu ý 1 |

Theo chức năng script (chưa đối chiếu từng ảnh với paper):

| Hình | Script |
|---|---|
| Mô hình cảm biến | `plotting/plot_sensor_new.py` (mới), `plot_sensor.py` (cũ) |
| Fig. 4, Pareto 3 thuật toán | `plotting/plot_3_pareto_front.py` |
| Fig. 6, hội tụ quần thể | `plotting/plot_pareto_front.py` |
| Fig. 7, HV theo thế hệ | `metrics/calc_hv_all.py`; `calc_hv.py` (chỉ N = 250); `calc_hv_all_shared.py` (chuẩn hoá chung) |
| Fig. 8, Spread Delta | `metrics/spread_delta_all.py`; `calc_spread_delta.py` (một thuật toán) |
| Fig. 9, vùng phủ | `plotting/plotSensor_new.py`; `plot_barrier_exp.py` (bán kính gõ cứng) |
| Fig. 10, NSGA-II và Common-Radius | `plotting/plot_2_pareto_front.py` |

File khác trong `metrics/`: `cal_hv_stat_shared.py` (HV cuối, chuẩn hoá chung), `calc_igd_sub.py` (IGD từng instance), `calc_time.py` (runtime), `gen_2_approx_pareto.py` (front gộp từng thuật toán). So sánh chi tiết nhóm HV: `docs/README_calc_hv.txt`.

## Lưu ý khi làm revision

1. **IGD k = 1.5 trong Fig. 13 là số cũ.** Các giá trị 0.9–68.6 tái lập đúng từ thư mục `before_fix`. Với dữ liệu đã sửa, IGD của RDC-NSGA-II là 0.054–0.076, thấp nhất trong 3 thuật toán ở mọi N. Cần thay cột k = 1.5 và sửa đoạn nhận xét.
2. **HV Table 3 và Table 5 khác thang do cách tính.** Table 3 chia cho z_nad riêng của từng file, reference point (1, 1). Table 5 chuẩn hoá theo front chung, reference point (1.1, 1.1).
3. **IGD Table 4 và Table 6 dùng hai reference front khác nhau.** RDC-NSGA-II ở N = 100 là 0.0444 và 0.0486. CSV hiện tại khớp Table 6 và có thêm Common-Radius.
4. **Fig. 13 chỉ dùng instance `*_0`** (10 run mỗi N), nên cột k = 2.0 không trùng Table 3–4.
5. **Kết quả đang lưu trong `results/` do decoder cũ tạo ra** (Taylor bậc 3, không kiểm tra điểm cắt, không giới hạn R). `radius_decoder.py` đã dùng exp(−βt) đúng như paper, nên phải chạy lại để có kết quả của decoder mới.
6. **Alg. 2 trong paper khác code hiện tại.** Paper duyệt r đến ⌈x⌉; code đã đổi thành ⌈x/(k−1)⌉.
7. **Decoder trả 0 cho hai trường hợp khác nhau** (không cần thêm bán kính và không tìm được), và không kiểm tra giới hạn R_U max = 500. Đây là mục 1 trong yêu cầu bổ sung.
8. **Chạy lại cấu hình mặc định sẽ ghi vào `results/result_0.5_1.0_2.0/`,** không phải `results/result/`. Riêng `common_decoder.py` luôn ghi vào `results/result/`, kể cả khi đổi gamma, beta, k.
9. **Run đã có đủ file sẽ bị bỏ qua.** Muốn chạy lại phải chuyển kết quả cũ đi chỗ khác.
10. Các file trong `archive/nspso_variants/` ghi cùng tên file với NSPSO chính; `nspso_exp2.py` và `nspso_exp3.py` ghi thẳng vào `results/result/`.

Gợi ý chỗ đặt code mới: baseline vào `algorithms/`, kiểm định thống kê vào `metrics/`, mỗi bộ dataset mới vào một thư mục riêng trong `dataset/`.

## Lệnh thường dùng

```bash
python3 algorithms/nsga_exp.py 100_0 --max-gen 100 --run-end 1      # chạy thử, ghi vào results/result_0.5_1.0_2.0
GAMMA=0.7 DATASETS="100_0 300_0" scripts/run_datasets.sh
python3 metrics/gen_approx_pareto.py                                # ghi đè reference front trong results/result
RESULT_ROOT=./results/result_0.7_1.0_2.0 python3 metrics/calc_hv_stat.py   # ghi đè results/summary/hv_summary_by_dataset.csv
python3 plotting/plotSensor_new.py --algorithm nsga --dataset 100_1 --run 4 --no-show
```
