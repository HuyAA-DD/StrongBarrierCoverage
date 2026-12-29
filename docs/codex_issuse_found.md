# Rà soát nghiên cứu RDC-MOEA và xếp hạng vấn đề

## Kiểm tra lại thư mục algorithms trên nhánh fix1

Ngày 29/12/2026 · Commit `03718d38` · Phạm vi gồm sáu thuật toán và decoder chung. **Tỷ lệ vi phạm 48,91% ở báo cáo cũ chỉ mô tả dữ liệu lịch sử.** Chưa chạy lại toàn bộ thực nghiệm trên nhánh này.

**Kết quả kiểm tra.** Ba RDC gọi [RadiusDecoder](../algorithms/radius_decoder.py#L124), dùng hàm mũ, xét các biên cắt, phân biệt bán kính 0 với thất bại và đếm R > 0. Decoder giới hạn bán kính từ lúc tìm kiếm. Khi một bước thất bại, nó kiểm tra lại tổng cường độ với bán kính đã giới hạn. CV có thể bằng 0 nếu các cảm biến khác bù đủ độ phủ. Đây là cách xử lý hợp lý cho nghiệm cuối.

- **Đã sửa ngân sách và k mặc định của MOEA/D.** [Vòng lặp mới](../algorithms/moead_exp.py#L211) đánh giá một con cho mỗi bài toán con. Đếm trực tiếp số lần gọi `evaluate` ở `100_0` cho 3.232 lượt sau 100 thế hệ, đúng 32 + 32 × 100. Suy ra 320.032 lượt cho 10.000 thế hệ. Cả sáu thuật toán mặc định k = 2. Khi không chỉ định instance, MOEA/D vẫn chọn `250_0`, năm script khác chọn `300_0`.
- **Đã thêm dữ liệu GMM.** 50 tệp uniform giữ nguyên nội dung so với `584e54b7`. Sinh lại 30 tệp GMM trong thư mục tạm bằng [generate_gmm.py](../scripts/generate_gmm.py) cho kết quả giống hệt. Cả 80 instance có đúng N tọa độ nguyên phân biệt, tăng dần trong [1, 999].
- Đã chạy hai lượt trên CPU cho mỗi tổ hợp sáu thuật toán và hai instance `100_0`, `gmm_300_0`, với run 0, seed gốc 42, 100 thế hệ, tham số cảm biến mặc định và thư mục đầu ra riêng. Các tệp `r/`, `f/`, `pareto/` lặp lại giống nhau. Cả 384 dòng cuối của một lượt khớp f1, f2, miền bán kính và độ phủ theo kiểm tra độc lập. Có 143 dòng bị trội trong chính run của chúng trước khi loại trùng. Đây là kiểm tra ngắn, chưa đánh giá hiệu năng.
- Kết quả kiểm thử decoder từ lần rà soát `584e54b7` vẫn áp dụng vì mã decoder không thay đổi trong ba commit tiếp theo. Tạo 6.000 bộ tọa độ nguyên khác nhau trong từng bộ, lấy mẫu bằng `random.Random(4)`. Số cảm biến bật thuộc {1, 2, 5, 20, 100, 300}, k thuộc {1,5 / 2 / 2,5 / 3}, β thuộc {0,5 / 1 / 1,5 / 2} và γ thuộc {0,3 / 0,5 / 0,7 / 0,9}. Với mỗi bộ, kiểm tra độc lập tất cả khoảng giữa các biên cảm nhận, hai giới hạn một phía và cực tiểu bên trong. Không có sai khác về phân loại khả thi với RDC và PS-MOEA/D-Prob ở dung sai 10⁻⁹. Hai phương pháp lần lượt trả 1.354 và 1.220 cấu hình thiếu phủ, đều có CV dương.

### Các vấn đề còn lại theo mức ưu tiên

| Mức | Vấn đề và bằng chứng | Hướng xử lý |
|---|---|---|
| P0 | Cả sáu script bỏ qua run dựa trên sự tồn tại của tệp. Đã tái hiện `Skip 100_0 0` với MOEA/D khi đổi từ 100 thế hệ, seed 42 lên 10.000 thế hệ, seed 43 trong cùng thư mục. [run_datasets.sh](../scripts/run_datasets.sh#L71) chưa truyền seed và thư mục kết quả riêng. | Tách dữ liệu cũ, pilot và chạy chính thức. Chỉ bỏ qua nếu cấu hình, seed, phiên bản mã và trạng thái hoàn tất đều khớp. |
| P1 | Các script thuật toán đã đọc GMM nhưng [calc_time.py](../metrics/calc_time.py#L16) nhóm theo phần trước dấu gạch dưới đầu tiên nên gộp mọi N vào nhãn `gmm`. [gen_approx_pareto.py](../metrics/gen_approx_pareto.py#L33) tìm tên dạng `<algo>_<N>_<id>_*.csv`, bỏ sót GMM. | Tách theo phân bố, N và ID. Đưa các phương pháp cần so sánh ở mục 5 vào quy trình tính chỉ số riêng cho GMM. |
| P1 | [NSPSO](../algorithms/nspso_exp.py#L237) giữ nhiều lớp trong kho. [choose_leader](../algorithms/nspso_exp.py#L295) chỉ so crowding giữa các lớp. Với kho gồm một nghiệm khả thi và một nghiệm CV = 0,1, cả hai có crowding vô cực. Với seed 42, nghiệm vi phạm được chọn 471/1.000 lần. Xếp hạng và pBest đã xét CV đúng. | Chọn leader từ lớp khả thi không bị trội tốt nhất. Nếu chưa có nghiệm khả thi, ưu tiên CV thấp nhất. |
| P1 | Cả sáu script xuất mọi cá thể khả thi vào `pareto/`. Số dòng bị trội trên 32 dòng ở `100_0` và `gmm_300_0` lần lượt là NSGA-II 0/1, MOEA/D 16/12, NSPSO 12/21, Common-Radius 0/0, Direct 25/28, PS-MOEA/D-Prob 14/14. | Tách quần thể cuối và front khả thi không bị trội. Loại trùng theo mục tiêu khi tính chỉ số và lưu ánh xạ đến nghiệm gốc. |
| P1 | [calc_fitness](../algorithms/moead_exp.py#L152) tính `((f-z)/z_nad - z)/lambda` cho từng mục tiêu. Phần trừ z ngoài phép chia là hằng số khi so cùng bài toán con. Thang đo thực là `z_nad`, khác `z_nad-z`. | Xác nhận công thức phân rã muốn dùng. Nếu chuẩn hóa min–max, dùng `(f-z)/max(z_nad-z, eps)` và ghi rõ cách dùng trọng số. |
| P1 | Chưa đủ thống kê khả thi và vector kích hoạt theo mục 1, 6. Bốn script cũ có tùy chọn seed nhưng không ghi seed từng run. RDC có thể giữ bit 1 ở R = 0. [Direct](../algorithms/mixed-var-nsga.py#L55) đếm bit bật kể cả khi R = 0. | Định nghĩa riêng gene và trạng thái hiệu dụng, thống nhất f1 khi R = 0. Lưu u hiệu dụng, R, CV, seed, số đánh giá và thống kê từ thế hệ 0. |
| P1 | [NSPSO](../algorithms/nspso_exp.py#L82) giữ cache toàn cục xuyên các run. Với N = 300, mỗi khóa tuple chiếm 2.440 byte trên máy thử. Nếu 3,2 triệu khóa khác nhau, riêng tuple có thể chiếm khoảng 7,8 GB. Đây là ước tính, chưa đo đỉnh bộ nhớ. | Xóa cache giữa các run, giới hạn dung lượng hoặc dùng khóa dạng bytes. Đo lại runtime và bộ nhớ cho N = 300. |
| P1 | [PS-MOEA/D-Prob](../algorithms/ps-moead-prob.py#L103) độc lập với RadiusFormalize nhưng vẫn gán R bằng Cover-Shrink. Mục 2 yêu cầu phương án thay weighted-sum tối ưu trực tiếp biến hỗn hợp. | Ghi rõ đây là đối chứng chuyên biệt. Nếu giữ nguyên mục 2, cần thêm weighted-sum phù hợp hoặc constrained MOEA trực tiếp. |
| P2 | [PS-MOEA/D-Prob](../algorithms/ps-moead-prob.py#L266) ghi lịch sử sau một nhóm thao tác. Khi đặt `--log-every 1`, 60/100 mốc lệch ngân sách danh nghĩa, mốc đầu là 66 thay vì 64 lượt. | Dùng số đánh giá thật cho trục hội tụ hoặc ghi đúng tại mỗi mốc. |
| P2 | [RDC](../algorithms/radius_decoder.py#L127) ép tọa độ thành số nguyên và giả định tăng dần. PS-MOEA/D cũng giả định đầu vào đã sắp xếp. Ba RDC còn thiếu kiểm tra β > 0, 0 < γ ≤ 1 và trần R dương. | Kiểm tra đầu vào chung, nhất là khi sinh dữ liệu phân cụm có tọa độ thực. |

**Giới hạn cần viết rõ trong bài.** [Common-Radius](../algorithms/common_decoder.py#L116) tìm bán kính nhỏ nhất theo điều kiện cặp và biên. Với x = [251, 252, 750] ở cấu hình mặc định, mã trả 251 nhưng R = 250 đã cho cường độ thấp nhất 0,503215 nhờ cộng dồn. Tương tự, với x = [1, 999], RDC gán [1, 500] và báo CV ≈ 0,49435, dù [500, 500] khả thi. CV đánh giá cấu hình bán kính được tạo ra. Nó không chứng minh không tồn tại cách gán khác cho cùng tập cảm biến.

---

## Báo cáo gốc trước khi sửa decoder

Ngày 28/12/2026 · Mã nguồn `58c9e840` · Đối chiếu [yêu cầu bổ sung thực nghiệm](RDC_MOEA_Yeu_cau_bo_sung_thuc_nghiem.md) với bản thảo, mã và dữ liệu có trong workspace.

**Khuyến nghị tạm dừng chạy hàng loạt và tạm rút kết luận RDC-NSGA-II tốt nhất.** Trong 64.000 dòng kết quả cuối ở cấu hình mặc định, 31.304 dòng (48,91%) vi phạm độ phủ hoặc giới hạn bán kính. Có 49/50 tập tham chiếu chứa điểm vi phạm. Khi áp dụng cách tính HV của Bảng 5 lên cùng dữ liệu của Bảng 3, thứ hạng giữa RDC-NSGA-II và RDC-MOEA/D đảo chiều ở cả năm kích thước. Chưa đủ cơ sở để chọn thuật toán thắng.

**Cần chạy lại cả ba biến thể RDC và Common-Radius ở cấu hình mặc định.** Lỗi đã tác động đến chọn lọc trong quá trình tối ưu. Lọc kết quả cuối không khôi phục được những cá thể đã bị loại. Giữ dữ liệu cũ để đối chiếu và tạo thư mục riêng cho đợt chạy mới. Báo cáo này chỉ kiểm tra và đề xuất cách xử lý, chưa sửa thuật toán hay thay kết quả nghiên cứu.

## 1. Xếp hạng theo ảnh hưởng tới kết luận

P0 chặn việc sử dụng kết quả hiện tại. P1 là yêu cầu bắt buộc còn thiếu hoặc sai, cần hoàn thành trước khi nộp lại. P2 ảnh hưởng khả năng tái lập và diễn giải. P3 là phần mở rộng được khuyến khích.

| Hạng | Mức | Phát hiện | Mục yêu cầu | Quyết định cần thực hiện |
|---:|:---:|---|:---:|---|
| 1 | P0 | Decoder để lọt khe hở, sai dấu công thức điểm cực tiểu, chọn lọc bỏ qua vi phạm | 1 | Sửa và kiểm tra từ khởi tạo tới đầu ra |
| 2 | P0 | Bán kính vượt 500 và thiếu dữ liệu xác nhận trạng thái bật/tắt | 1, 6 | Dùng cùng ràng buộc và lưu cả hai vector |
| 3 | P0 | Chuẩn hóa HV làm đảo thứ hạng, tập tham chiếu IGD và Spread chứa điểm vi phạm | 3 | Xây dựng lại front và tính lại toàn bộ chỉ số |
| 4 | P0 | MOEA/D đánh giá gần gấp đôi số ứng viên | 2, 6 | Chốt ngân sách theo số lần đánh giá |
| 5 | P0 | Mã vẽ thay đổi riêng hai mục tiêu của MOEA/D, có dấu hiệu tương ứng ở Hình 4 | 3, 6 | Dựng lại hình từ số liệu gốc đã xác minh |
| 6 | P1 | Phân tích độ nhạy dùng kết quả cũ và thiếu lần chạy | 3 | Thay số liệu, công bố đúng cỡ mẫu |
| 7 | P1 | Chưa đủ hai đối chứng độc lập với decoder | 2 | Hoàn thiện pilot và 500 lần chạy cho mỗi đối chứng |
| 8 | P1 | Thiếu lịch sử khả thi, seed và bản ghi từng lần chạy đáng tin cậy | 1, 6 | Chuẩn hóa đầu ra trước pilot |
| 9 | P1 | Thiếu kiểm định ghép cặp, hiệu chỉnh Holm và kích thước hiệu ứng | 4 | Kiểm định sau khi tính lại chỉ số |
| 10 | P2 | Mô tả phép lấy mẫu, toán tử và miền bán kính lệch mã | 1, 6 | Đồng bộ mô hình, mã giả và cấu hình thực tế |
| 11 | P3 | Chưa kiểm chứng trên phân bố cảm biến không đều | 5 | Thực hiện sau các phần bắt buộc |

## 2. Tóm tắt tài liệu trong `docs/`

| Tài liệu | Nội dung và ý nghĩa đối với bản sửa |
|---|---|
| [Bản thảo JNSM, 39 trang](JNSM_A_Radius_Decoder_assisted_Constrained_Multi_Objective_Evolutionary_Algorithm_for_Probabilistic_Strong_Barrier_Coverage_in_WSN.pdf) | Tối thiểu hóa số cảm biến bật và tổng năng lượng với điều kiện mọi điểm trên hàng rào đạt ngưỡng phát hiện. Ba thuật toán tiến hóa trạng thái bật/tắt và dùng chung RadiusFormalize. Common-Radius kiểm tra lợi ích của việc gán bán kính riêng. Bài kết luận RDC-NSGA-II tốt nhất và ổn định khi thay đổi tham số. Các phát hiện P0 ảnh hưởng trực tiếp đến các kết luận này. |
| [Tóm tắt nghiên cứu](RDC_MOEA_Paper_Summary.md) | Hệ thống hóa mô hình, công thức năng lượng, thuật toán và Bảng 3–6. Mục 6 nêu nghi vấn về kiểm tra phủ, bán kính nguyên, chuẩn hóa và đối chứng. Phần dưới phân biệt vấn đề đã đo được với rủi ro trong mã. |
| [Yêu cầu bổ sung](RDC_MOEA_Yeu_cau_bo_sung_thuc_nghiem.md) | Ưu tiên tính khả thi và quy trình đánh giá, sau đó mới chạy thêm hai đối chứng, tính lại chỉ số và kiểm định. Phân bố không đều là tùy chọn. Giữ phạm vi hàng rào 1D. |
| [Bản LaTeX phần thực nghiệm](numerical_results_revised.tex) | Dự kiến dùng cận chuẩn hóa chung, chọn hình theo HV gần trung vị và báo cáo 100 lần chạy mỗi N. Bảng chính và phần độ nhạy vẫn chứa số liệu từ nhiều quy trình khác nhau. |
| [Hướng dẫn HV](README_calc_hv.txt) | Phân biệt các script dùng cực đại từng lần chạy với các script dùng cận chung theo instance. Cần ghi cả nguồn lấy cận và điểm tham chiếu vì các script có chữ `shared` vẫn khác nhau. |
| [Slide Tomtat, 55 trang](Tomtat.pptx) | Trình bày mô hình cảm biến, các cơ chế tìm kiếm và ba chỉ số. Slide 18, 23–24 và 54 cần cập nhật phần bảo đảm khả thi, tính tối thiểu của bán kính và kết luận xếp hạng. |
| [Bài weighted-sum ICCIES](%5B24%5D.%20Iccies_%20MOO_strong_barier-6-19.pdf) | Cũng tối ưu số cảm biến và năng lượng. Mục 4.1 mã hóa nhị phân, mục 4.4 có Radius Formalization. Bản gốc không đáp ứng tiêu chí đối chứng độc lập với decoder. |

Tệp `~$Tomtat.pptx` là tệp khóa Office. Các đường dẫn mã và dữ liệu dưới đây tính từ thư mục gốc dự án. Số bảng, hình và phương trình theo PDF JNSM.

## 3. Bằng chứng kiểm tra tính khả thi

### Phạm vi và cách đếm

Đã ghép từng dòng `results/result/r/<algo>/*.txt` với dòng tương ứng trong `pareto/<algo>/*.csv` và tọa độ `dataset/<N>_<id>.txt`. Xét N bằng 100, 150, 200, 250, 300, mỗi N có 10 instance, các run 0–9, 32 dòng cuối mỗi run. Tổng cộng 2.000 run của bốn thuật toán. Không tính 50 tệp NSPSO mang run ID 15. Giữ dòng trùng khi đo chất lượng quần thể cuối.

- Dùng `coverage_violation` trong [mixed-var-nsga.py](../algorithms/mixed-var-nsga.py#L41) với γ = 0,5, β = 1, k = 2 và L = 1.000. Đánh dấu thiếu phủ khi cường độ thấp nhất, kể cả giới hạn một phía, nhỏ hơn γ − 10⁻⁹. Kiểm tra riêng miền bán kính [0, 500].
- Kiểm tra chéo độc lập trên từng khoảng mở giữa hai số nguyên liên tiếp vì tọa độ, bán kính và các biên ở cấu hình này đều nguyên. Ngoài vùng chắc chắn, tổng cường độ trên khoảng có dạng `p·exp(−t) + q·exp(t−1)`, với 0 < t < 1. Xét hai giới hạn và cực tiểu bên trong nếu có. Hai cách cho cùng số dòng vi phạm ở cả bốn thuật toán.
- Tính lại năng lượng theo (10) từ bán kính, cả 64.000 dòng khớp với sai số tuyệt đối ≤ 10⁻⁶. Thiếu vector kích hoạt gốc nên chỉ xác nhận được độ phủ và miền bán kính theo dữ liệu lưu. Một cảm biến bật có bán kính 0 chỉ đóng góp tại đúng vị trí của nó, không lấp được khoảng hở.

| Thuật toán | Dòng thiếu phủ | Dòng vượt 500 | Tỷ lệ dòng vi phạm | Run có vi phạm | Run còn ≥ 1 dòng đạt hai kiểm tra |
|---|---:|---:|---:|---:|---:|
| RDC-NSGA-II | 8.648 | 0 | 54,05% | 495/500 | 470/500 (94%) |
| RDC-MOEA/D | 8.079 | 1 | 50,50% | 479/500 | 456/500 (91,2%) |
| RDC-NSPSO | 14.562 | 0 | 91,01% | 500/500 | 226/500 (45,2%) |
| Common-Radius NSGA-II | 0 | 14 | 0,09% | 7/500 | 500/500 (100%) |

Mỗi hàng có 16.000 dòng. Hai loại vi phạm không chồng lặp ở cấu hình mặc định. Cột cuối chỉ phản ánh quần thể **cuối**. Lịch sử hiện có không cho biết run từng tìm được nghiệm khả thi rồi đánh mất hay chưa từng tìm được.

| N | Dòng thiếu phủ RDC-NSGA-II | RDC-MOEA/D | RDC-NSPSO | Run không còn dòng đạt, theo thứ tự ba cột |
|---:|---:|---:|---:|---:|
| 100 | 604 | 305 | 2.070 | 1 / 0 / 0 |
| 150 | 1.175 | 1.041 | 2.931 | 0 / 0 / 9 |
| 200 | 1.680 | 1.699 | 3.161 | 0 / 2 / 65 |
| 250 | 2.375 | 2.360 | 3.200 | 6 / 17 / 100 |
| 300 | 2.814 | 2.674 | 3.200 | 23 / 25 / 100 |

Mỗi ô đếm dòng có mẫu số 3.200, mỗi số đếm run có mẫu số 100. Ở N = 250 và 300, **RDC-NSPSO không còn front khả thi trong bất kỳ run nào**. Tính IGD hoặc Spread như thể mỗi run đều có front hợp lệ sẽ gây hiểu nhầm.

### Hạng 1 · P0 · Điều kiện phủ và quá trình chọn lọc

**Phản ví dụ trên dữ liệu thật.** Dòng 2 của `results/result/r/nsga/nsga_100_0_0.txt` có các cặp (tọa độ, bán kính) là (853, 13), (868, 1) và (886, 15) quanh điểm 870. Tại 870, tổng cường độ bằng 0,754075. Tại 870,01, cảm biến ở 868 đã hết tầm, tổng còn `exp(−4,01) + exp(−0,99) ≈ 0,389710 < 0,5`. Lưới chỉ kiểm tra tọa độ nguyên có thể bỏ sót khe hở này.

**Hai lỗi riêng trong lập luận ở trang 14–16.** Theo (28), giải `a(x) = b(x)` cho kết quả

$$
x^* = \frac{x_l+x_r+(k-1)(R_{U,l}-R_{U,r})}{2}.
$$

Công thức (25), (34), Thuật toán 3 và ba bản mã dùng dấu trừ trước hiệu bán kính. Với cặp (868, 1) và (886, 15), mã xét 884 thay vì 870. Ngay cả khi sửa dấu, bất đẳng thức AM–GM chỉ áp dụng khi cả hai đóng góp thuộc vùng suy giảm. Phản ví dụ tại 870,01 vẫn tồn tại. Cần xét các biên vùng chắc chắn, biên cắt tại kR, giới hạn hai phía, hai đầu hàng rào và cực tiểu trên từng khoảng của tổng đóng góp.

**Đối chiếu mã** trong [NSGA-II](../algorithms/nsga_exp.py#L93), [MOEA/D](../algorithms/moead_exp.py#L118) và [NSPSO](../algorithms/nspso_exp.py#L64) cho thấy thêm ba vấn đề.

- Hàm kiểm tra dùng Taylor bậc ba thay cho hàm mũ. Với βt = 2, đa thức cho −1/3 trong khi exp(−2) ≈ 0,1353. Hàm tính năng lượng vẫn dùng hàm mũ. Thuật toán 2 trong PDF duyệt đến ⌈x⌉, mã duyệt đến ⌈x/(k−1)⌉. Mã lấy `x_certain` ở biên chắc chắn, khác điểm xa nhất còn đạt γ trong (24).
- `radius_formalize_sensor` dùng 0 cho cả trường hợp đã phủ và nhánh tìm thất bại. Hàm gọi bỏ qua cả hai như nhau. Đây là lỗi thiết kế giao diện, chưa có bằng chứng nhánh thất bại gây ra mọi khe hở. NSGA-II và MOEA/D loại vector rỗng lúc khởi tạo nhưng con toàn 0 có thể làm truy cập `index[0]` lỗi. NSPSO đã chặn trường hợp này khi đột biến.
- `evaluate` của ba biến thể RDC không truyền mức vi phạm (CV) vào xếp hạng, thay thế theo trọng số, cập nhật pBest hay kho nghiệm. Vì vậy nghiệm thiếu phủ vẫn có thể được giữ nhờ năng lượng thấp. Common-Radius có phạt thất bại, nhưng chỉ kiểm tra biên và nửa khoảng cách lớn nhất bằng mô hình xấp xỉ.

**Thử riêng bước khởi tạo.** Gọi `nsga_exp.init_population(32)` trên CPU một lần cho từng instance, đặt `random.seed(100*N + id)` trước mỗi lần và kiểm tra lại bán kính. Số cá thể đạt trên 320 ở từng N tăng dần là **38, 2, 0, 0, 0**. Đây là phép thử mới trên mã hiện tại. Không thể suy ra tỷ lệ khởi tạo của các run lịch sử từ phép thử này.

**Cách xử lý.** Dùng chung hàm giải mã cho ba RDC, trả riêng trạng thái đã phủ, gán thành công và thất bại. Kiểm tra độc lập mọi cá thể từ thế hệ 0 và sau biến đổi. Ưu tiên nghiệm khả thi, sau đó so CV giữa nghiệm vi phạm, áp dụng tiêu chí riêng của từng thuật toán giữa các nghiệm khả thi. Kiểm thử cả ca toàn bộ quần thể ban đầu vi phạm, vector rỗng, một cảm biến, hai bán kính khác nhau, điểm ngay sau biên cắt và k < 2.

### Hạng 2 · P0 · Miền bán kính và vector kích hoạt

Ba bản RDC không chặn 500. [Common-Radius](../algorithms/common_decoder.py#L20) mặc định cho phép 1.000 và [script chạy](../scripts/run_weak_decoder.sh#L55) không truyền `--max-radius`. Ví dụ trong `results/result/r/`, dòng 1 của `moead/moead_100_4_5.txt` có R = 573, dòng 3–4 của `weak_decoder/weak_decoder_100_5_4.txt` có R = 832. Các dòng này dùng một cảm biến, có thể làm thay đổi cực trị của front.

Theo (17d), `u_i = 1, R_i = 0` vẫn hợp lệ. Số dòng có `f1 > số bán kính dương` là 12.570 ở NSGA-II, 12.117 ở MOEA/D và 16.000 ở NSPSO. Đây là bằng chứng **không thể phục hồi u bằng R > 0**, chưa đủ để kết luận f1 bị tính sai. Cần lưu u cùng R hiệu dụng, xác nhận từng bit, `sum(u) = f1`, `0 ≤ R_i ≤ 500u_i` và tính lại f2. Nếu cần bán kính vượt trần, phải sửa nghiệm hoặc ghi vi phạm và kiểm tra lại toàn hàng rào.

## 4. Độ tin cậy của so sánh và hình vẽ

### Hạng 3 · P0 · Cùng kết quả thô, cách tính HV làm đảo thứ hạng

[Bảng 3](../metrics/calc_hv_stat.py#L34) chia từng mục tiêu cho cực đại của lịch sử **riêng từng run** rồi tính HV tại (1, 1). Một run từng có năng lượng rất cao sẽ làm năng lượng chuẩn hóa cuối nhỏ đi. [Bảng 5](../metrics/calc_hv_ablation_shared.py#L42) dùng cực tiểu và cực đại trên front chung của từng instance với điểm tham chiếu `[1.1, 1.1]`. HV có thể vượt 1 vì hình chữ nhật từ gốc đến điểm này có diện tích 1,21.

Đã tính lại trên cùng các dòng cuối, giữ nguyên dữ liệu chưa lọc để cô lập ảnh hưởng của quy trình. Hai cột cuối mở rộng cách tính Bảng 5 cho cả MOEA/D.

| N | Bảng 3, RDC-NSGA-II | Bảng 3, MOEA/D | Cận chung, RDC-NSGA-II | Cận chung, MOEA/D |
|---:|---:|---:|---:|---:|
| 100 | **0,718266** | 0,703326 | 1,017560 | **1,031845** |
| 150 | **0,657400** | 0,633701 | 1,006544 | **1,020707** |
| 200 | **0,619541** | 0,590802 | 1,048936 | **1,058527** |
| 250 | **0,572403** | 0,538362 | 1,022300 | **1,034457** |
| 300 | **0,538206** | 0,521512 | 0,998635 | **1,003060** |

[cal_hv_stat_shared.py](../metrics/cal_hv_stat_shared.py) dùng cận trên toàn bộ điểm cuối và `[1, 1]`. Cách thứ ba này cũng cho MOEA/D cao hơn ở cả năm N. **Các số trên cho thấy xếp hạng phụ thuộc vào cách tính HV.** Chúng chưa chứng minh MOEA/D tốt hơn sau khi sửa lỗi.

**IGD và Spread.** Dựng lại hợp không bị trội của ba RDC tái lập IGD Bảng 4. Thêm Common-Radius tái lập Bảng 6 ở cả năm N. Ví dụ RDC-NSGA-II tại N = 100 chuyển từ 0,044439 sang 0,048574. Khi ghép theo instance, f1 và f2 làm tròn 6 chữ số, 1.449/2.614 điểm (55,43%) trong `results/result/pareto/approx/<N>_<id>.csv` chỉ khớp với dòng vi phạm. Có 49/50 instance bị ảnh hưởng, riêng `300_0` có 56/68 điểm như vậy.

**Tệp mang tên Pareto vẫn có điểm bị trội.** So sánh hai mục tiêu trong từng run trước khi lọc khả thi cho thấy 4.471 dòng bị trội ở NSPSO, 7 ở MOEA/D và 2 ở NSGA-II. [Kho NSPSO](../algorithms/nspso_exp.py#L302) nhận nhiều lớp xếp hạng. [IGD](../metrics/calc_igd_stat.py#L41) và [Spread](../metrics/spread_delta_all.py#L28) bỏ trùng nhưng chưa lọc các lớp này. [Direct](../algorithms/mixed-var-nsga.py#L354) cũng ghi mọi cá thể khả thi. Điểm bị trội có thể làm thay đổi khoảng cách và độ đều.

**Quy trình đề xuất cho mục 3**

1. Chốt danh sách thuật toán, instance, run và cấu hình. Với từng run, kiểm tra `u, R, f1, f2, CV`, giữ nghiệm khả thi, loại điểm mục tiêu trùng rồi lọc không bị trội. Giữ riêng quần thể cuối nguyên bản.
2. Theo từng instance và cấu hình, lấy hợp các front hợp lệ của mọi phương pháp và run đã đăng ký, loại trùng và lọc không bị trội thành P*. Dùng cùng P*, cùng cận min–max và cùng điểm HV cho tất cả bảng/hình liên quan. Có thể dùng `[1.1, 1.1]` như bản LaTeX. Ghi tỷ lệ điểm ngoài miền HV, kiểm tra trường hợp cận trùng và lưu phiên bản P*.
3. Tính IGD từ P* đến front từng run, Spread theo thứ tự f1 với hai đầu mút P*, HV theo quy ước đã chốt. Dùng cùng cận cố định cho đường hội tụ. Front trống có HV = 0, IGD và Spread không xác định. Ghi rõ run thất bại, số mẫu hợp lệ, quy tắc front quá ít điểm và cách xử lý cặp thiếu trước kiểm định. Không tự bỏ run lỗi để lấy trung bình.
4. Tính lại Bảng 3–6, Hình 4–13 có sử dụng kết quả bị ảnh hưởng, các bảng LaTeX, slide và mọi nhận xét định lượng. Không dùng cận của cấu hình này để diễn giải mức năng lượng vật lý của cấu hình khác.

### Hạng 4 · P0 · Cùng số thế hệ nhưng khác ngân sách

PDF mục 6.1.3 và LaTeX dòng 53–58 nêu cùng ngân sách. Theo vòng lặp hiện tại, nếu tính mỗi ứng viên đưa vào đánh giá một lần, kể cả khi có bộ nhớ đệm, chi phí là

| Mã | Số đánh giá theo cấu hình 32 cá thể, 10.000 thế hệ |
|---|---:|
| [RDC-NSGA-II](../algorithms/nsga_exp.py#L339), [Common-Radius](../algorithms/common_decoder.py#L331), [Direct](../algorithms/mixed-var-nsga.py#L304), [NSPSO](../algorithms/nspso_exp.py#L459) | 32 + 32 × 10.000 = 320.032 |
| [MOEA/D](../algorithms/moead_exp.py#L292), hai con cho mỗi bài toán con | 32 + 64 × 10.000 = 640.032 |

Đây là phép đếm từ mã, chưa có bộ đếm lịch sử để xác nhận từng run. Đề xuất giữ 320.032 lượt, tạo một con cho mỗi bài toán con MOEA/D nếu giữ 10.000 thế hệ. Ghi riêng số yêu cầu đánh giá và số thực tính sau cache. Nếu dùng weighted-sum, cộng cả khởi tạo và mọi bộ trọng số trong cùng ngân sách. So sánh hội tụ theo số đánh giá tích lũy.

### Hạng 5 · P0 · Hình Pareto không phản ánh đúng tọa độ gốc

[plot_3_pareto_front.py](../plotting/plot_3_pareto_front.py#L9) bật `illustration_mode = True`. Dòng 73–77 cộng 1 vào f1 và nhân 1,08 vào f2 **riêng MOEA/D**. Cả hai mục tiêu đều cần giảm, nên đường này bị dịch theo hướng bất lợi. Cảnh báo trên hình đã bị chú thích ở dòng 99 và 125–134. Script chỉ thay đổi bản sao để vẽ, CSV gốc vẫn nguyên.

Đối chiếu Hình 4(a), trang 24, instance `100_8`. Điểm MOEA/D ít cảm biến nhất từ 10 run và `pareto/approx/moead_100_8.csv` là (5, 32.773). Trên hình đọc được khoảng (6, 35.400), phù hợp với phép biến đổi cho (6, 35.395). Hình 4(c) cũng cho khoảng (19, 12.940) thay vì (18, 11.981) của `200_7`. Đây là đối chiếu theo trục ảnh, chưa xác định được phiên bản script chính xác từng dùng để xuất PDF.

Cần bỏ biến đổi khỏi đường dẫn xuất hình nghiên cứu, dựng lại từ front đã kiểm tra và đối chiếu từng tọa độ với CSV. Lưu ID đã chọn và cách chọn. LaTeX dòng 72–80 dự kiến chọn theo HV gần trung vị, trong khi script đang cố định `200_6`.

## 5. Các phần còn thiếu trong bản sửa

### Hạng 6 · P1 · Hình 13 dùng kết quả cũ, các nhóm độ nhạy khác cỡ mẫu

Đã tái lập trường hợp k = 1,5 tại `300_0` bằng cách lấy hợp không bị trội của 10 run × 3 thuật toán như [calc_k_sensitivity_tables.py](../metrics/calc_k_sensitivity_tables.py). Cả hai hàng dưới đều dùng dữ liệu chưa lọc để truy nguyên số liệu.

| Nguồn | Số điểm P* | IGD MOEA/D | IGD RDC-NSGA-II | IGD NSPSO |
|---|---:|---:|---:|---:|
| `result_0.5_1.0_1.5_before_fix_20260617_173710` | 1 | 3,900000 | 10,900000 | 68,612752 |
| `result_0.5_1.0_1.5` | 76 | 0,088383 | 0,076495 | 0,279622 |

P* cũ chỉ có (4, 5,577092). Cả hai khoảng chuẩn hóa bằng 0, script thay mẫu số bằng 1 nên khoảng cách giữ thang đo gốc. Toàn bộ 4.800 dòng cũ ở năm N đều thiếu phủ. Thay đổi cận tìm bán kính biên và `x_certain` có thể xem trong diff `c26fe646..4756ed3c` của `nsga_exp.py`. Bản chạy lại vẫn có **2.502/4.800** dòng vi phạm độ phủ hoặc trần bán kính. Chưa thể thay trực tiếp số cũ bằng CSV mới. Cần sửa cả HV, IGD và nhận xét MOEA/D tốt hơn khi k = 1,5.

| Nhóm cấu hình ngoài mặc định | Run hiện có theo thứ tự NSGA-II / MOEA/D / NSPSO, mỗi cấu hình | Chênh lệch so với mô tả |
|---|---|---|
| γ = 0,3 hoặc 0,7 | 500 / 500 / 500 | Đủ số tệp, vẫn phải kiểm tra quy trình và ngân sách |
| γ = 0,9 | 490 / 490 / 58 | Thiếu `300_0`, số lần chạy NSPSO không đều |
| β = 0,5 hoặc 1,5 hoặc 2 | 490 / 490 / 49 | Thiếu `300_0`, NSPSO chỉ có run 0 cho 49 instance |
| k = 1,5 hoặc 2,5 hoặc 3 | 50 / 50 / 50 | Chỉ có instance ID 0 ở từng N |

Kiểm tra thêm các dòng cuối hiện có cho thấy β = 0,5 có 22.538/32.928 dòng vi phạm độ phủ hoặc trần bán kính. Với k = 2,5 và 3, số tương ứng là 851/4.800 và 562/4.800. Với γ = 0,3, cả 48.000 dòng qua hai kiểm tra trên. Kết quả này chưa xác nhận ngân sách hay diễn biến chọn lọc của các run.

[scripts/run_k_sweeps.sh](../scripts/run_k_sweeps.sh#L9) và `SUBDATASET = 0` khiến cả cột k = 2 chỉ dùng 10 run/N. Ví dụ HV của RDC-NSGA-II tại N = 100 là 0,719334 so với 0,718266 trên 100 run/N. Cần dùng cùng tập instance cho mọi cột trong một phép so sánh, hoặc ghi rõ đây là phân tích giới hạn trên một instance mỗi N. Các nhóm thiếu tệp chưa đủ bằng chứng cho tuyên bố 100 run/N. Ưu tiên chạy lại các nhóm được giữ trong bài sau khi sửa decoder. Yêu cầu không đòi hỏi quét độ nhạy cho hai đối chứng mới.

### Hạng 7 · P1 · Hai đối chứng không dùng RadiusFormalize chưa hoàn tất

- **Direct Mixed-Variable NSGA-II đã có mã** với lai ghép theo khối, SBX, đột biến đa thức, kiểm tra phủ liên tục và chọn theo CV. [Ghi chú pilot](../algorithms/mixed-var-nsga.md) có N = 100, 200, 300 nhưng chỉ 1–2 run đối chứng mỗi instance so với 10 run RDC cũ. Tại `300_0`, pilot báo f1 từ 10–20 so với 38–128 của RDC. Đây là dấu hiệu cần khảo sát vùng ít cảm biến. Chưa thấy bộ 500 run Direct trong `results/` hoặc tích hợp Direct vào các script chỉ số. Cần công bố khác biệt đột biến bit và cách chọn tham số.
- **Đối chứng thứ hai chưa thấy triển khai.** Bản ICCIES dùng chính cơ chế gán bán kính, 1.000 thế hệ và 50 run/instance. Sao chép nguyên bản không đáp ứng mục 2. Có thể giữ weighted-sum nhưng tiến hóa trực tiếp (u, R), ghi rõ là bản điều chỉnh, hoặc chọn constrained MOEA trực tiếp trên biến hỗn hợp và giải thích lý do. Common-Radius là thí nghiệm loại bỏ thành phần riêng, không thay thế đối chứng thứ hai.
- Chạy pilot cả hai tại N = 100 và 300 sau khi thống nhất checker. Kiểm tra khả thi, thời gian, số đánh giá, miền f1–f2 và front rỗng trước khi chạy 5 N × 10 instance × 10 run = 500 run/phương pháp. Giữ cùng dữ liệu, ràng buộc, mục tiêu và ngân sách cho sáu phương pháp.

### Hạng 8 · P1 · Dữ liệu chưa đủ để tái lập từng run

- RDC và Common-Radius chỉ lưu lịch sử mục tiêu, bán kính cuối, cặp mục tiêu cuối và thời gian. Thiếu u, seed, CV, số đánh giá và tỷ lệ khả thi từng thế hệ. Direct có sẵn phần lớn trường này, lịch sử mặc định cách 100 thế hệ. Cần lưu cả thế hệ 0, lần đầu đạt, tỷ lệ khả thi của con và quần thể, trạng thái cuối và tỷ lệ run từng đạt.
- [gen_approx_pareto.py](../metrics/gen_approx_pareto.py#L33) và [gen_2_approx_pareto.py](../metrics/gen_2_approx_pareto.py#L30) lấy mọi tệp khớp mẫu. Thêm run 15 của NSPSO làm thay đổi **27/50** front gộp riêng NSPSO so với chỉ run 0–9. Đối chiếu cho thấy front chung bốn thuật toán hiện không đổi khi thêm run này. Phải chọn run theo danh sách cố định.
- [calc_time.py](../metrics/calc_time.py#L13) lấy trung bình mọi dòng. Khi lọc 32 cá thể, 10.000 thế hệ và run 0–9, số dòng thời gian / số khóa (instance, run) khác nhau là 510/500 cho NSGA-II, 507/500 cho MOEA/D, 508/499 cho NSPSO và 825/500 cho Common-Radius. File MOEA/D còn có thử nghiệm 100 và 1.000 thế hệ. Direct dừng đồng hồ trước ghi file, các mã cũ tính cả một phần ghi file. Cần thống nhất thời điểm đo, lưu CPU/GPU thực dùng, mức chạy song song và một bản ghi duy nhất cho mỗi run.
- Ba RDC mặc định ghi `results/result_0.5_1.0_2.0/`, còn dữ liệu mặc định đang được đọc từ `results/result/`. Common-Radius luôn ghi vào thư mục sau. Kiểm tra tồn tại tệp để bỏ qua run không phân biệt bản mã, seed hoặc ngân sách. Nên khóa theo ID thí nghiệm, cấu hình và phiên bản mã, xác nhận đủ dòng trước khi công nhận hoàn tất.
- Bàn giao cùng dữ liệu gốc một bảng theo run gồm thuật toán, N, instance ID, run ID, seed, cấu hình, runtime, số đánh giá, CV, thống kê khả thi, HV, IGD và Spread. Lưu front từng run, vector tương ứng, đường hội tụ, P*, cận chuẩn hóa, bảng trung bình ± độ lệch chuẩn và kết quả kiểm định. Một số thư mục kết quả bị `.gitignore` loại trừ, cần lưu trữ riêng có danh mục kiểm tra.

### Hạng 9 · P1 · Chưa có kiểm định theo yêu cầu reviewer

Chưa thấy mã hoặc bảng kết quả Wilcoxon, Holm và tương quan rank-biserial cho các so sánh bắt buộc. Trung bình tốt hơn chưa chứng minh khác biệt có ý nghĩa thống kê.

Với mỗi N và chỉ số, lấy trung bình 10 run **trên từng instance**, ghép theo ID để có 10 cặp, tránh coi 100 run là 100 instance độc lập. So RDC-NSGA-II với năm đối thủ bằng Wilcoxon signed-rank hai phía, α = 0,05. Đề xuất áp dụng Holm trong nhóm năm đối thủ cho từng cặp (N, chỉ số), ghi rõ phạm vi hiệu chỉnh. Tổng cộng 75 phép so sánh dự kiến cho HV, IGD và Spread. Báo cáo số cặp hợp lệ, cách xử lý chênh lệch bằng 0 và đồng hạng, p gốc, p hiệu chỉnh, matched-pairs rank-biserial correlation và thắng / chưa có khác biệt có ý nghĩa / thua. Quy ước dấu dương có lợi cho RDC bằng cách đảo chiều chênh lệch với IGD và Spread. Nếu không có front để tính, báo thiếu dữ liệu và tỷ lệ thất bại.

### Hạng 10 · P2 · Mô tả thuật toán và mẫu thực nghiệm

- [generateCoordinate.py](../scripts/generateCoordinate.py) lấy tọa độ nguyên phân biệt từ 1 đến 999 rồi sắp xếp. Cả 50 instance phù hợp với đặc điểm này. PDF (41) mô tả phân bố đều liên tục. Script hiện chỉ sinh N = 300, thiếu seed và có thể ghi đè dữ liệu. Giữ nguyên 50 instance và mô tả đúng cách lấy mẫu.
- RDC và Common-Radius tìm bán kính nguyên, Direct dùng số thực. Nêu rõ độ phân giải và giới hạn tìm kiếm khi diễn giải hiệu quả của decoder. Chưa có chứng minh tối ưu toàn cục cho mỗi vector kích hoạt.
- [Đột biến](../algorithms/nsga_exp.py#L56) chọn 10 lần có hoàn lại, nên một bit có thể bị đảo rồi đảo lại. Slide 22 và mô tả trang 19 cần phân biệt 10 lần lật với 10 vị trí khác nhau. Mã ghép cặp bằng xáo trộn ngẫu nhiên, lần xếp hạng đầu diễn ra sau khi gộp con, khác bước 6 của Thuật toán 1.

### Hạng 11 · P3 · Phân bố không đều

Chưa thấy bộ instance phân cụm hay kết quả tương ứng. Nếu còn nguồn lực, tạo bộ riêng theo Gaussian mixture hoặc phân cụm cho N = 100, 200, 300, lưu seed và cùng ID cho RDC-NSGA-II, Common-Radius và Direct. Giữ tham số, số run và ngân sách, báo cáo ba chỉ số, tính khả thi và runtime. Trước đó chỉ nên giới hạn kết luận về mật độ theo bộ dữ liệu đã thử.

## 6. Thứ tự xử lý và điều kiện hoàn tất

1. **Sửa và kiểm thử tính khả thi.** Giữ phản ví dụ `100_0` và hai trường hợp vượt 500 làm kiểm thử hồi quy. Bất kỳ nghiệm nào đưa vào front công bố đều phải qua checker độc lập, có đủ u, R và mục tiêu khớp.
2. **Chốt quy trình trước pilot.** Chọn đối chứng thứ hai, cố định seed, ngân sách, cách đo runtime, xử lý run thất bại, cách lập P* và nhóm kiểm định. Giữ 50 instance gốc, tách kết quả mới khỏi dữ liệu lịch sử.
3. **Pilot rồi chạy lại.** Xác nhận đầu ra ở N = 100 và 300 trước. Nếu giữ đủ bốn phương pháp cũ và hai phương pháp mới, phần mặc định có 3.000 run, trong đó 1.000 run cho hai đối chứng mới. Rà soát riêng từng nhóm độ nhạy muốn giữ. Chỉ tái sử dụng run nếu chứng minh được tính khả thi và tương thích quy trình.
4. **Tính lại và công bố.** Tạo P* sau khi đủ đối chứng, tính chỉ số từng run, ghép cặp theo instance, kiểm định và dựng hình trực tiếp từ CSV. Đồng bộ bản thảo, LaTeX, slide và tóm tắt. Chỉ kết luận theo kết quả đã kiểm chứng.

## Phụ lục · Tái hiện hai số liệu chính

Chạy đoạn Python dưới đây từ thư mục gốc với dữ liệu hiện tại. Đoạn mã chỉ đọc, đếm dòng vi phạm và số run còn ít nhất một dòng đạt hai kiểm tra ở mục 3. Thứ tự kết quả tương ứng với bảng đầu của mục 3.

```python
import json
import runpy
from pathlib import Path

check = runpy.run_path("algorithms/mixed-var-nsga.py")["coverage_violation"]
root = Path("results/result/r")
datasets = sorted(Path("dataset/uniform").glob("*.txt"))
assert len(datasets) == 50
for algo in ("nsga", "moead", "nspso", "weak_decoder"):
    bad_rows = runs_with_valid = 0
    for ds in datasets:
        xs = list(map(int, ds.read_text().split()))
        for run in range(10):
            path = root / algo / f"{algo}_{ds.stem}_{run}.txt"
            rows = path.read_text().splitlines()
            assert len(rows) == 32
            valid = 0
            for row in rows:
                r = json.loads(row)
                assert len(r) == len(xs)
                _, low = check(xs, r, 2.0, 1.0, 0.5)
                valid += int(low >= 0.5 - 1e-9 and min(r) >= 0 and max(r) <= 500)
            bad_rows += len(rows) - valid
            runs_with_valid += int(valid > 0)
    print(algo, bad_rows, runs_with_valid)
```
