# Related work cho RDC-MOEA: mixed binary-continuous và heuristic cho probabilistic barrier coverage

Ngày tìm kiếm: 25/12/2026. Trích dẫn BibTeX: [references.bib](references.bib).

Báo cáo trả lời yêu cầu của reviewer: so sánh với phương pháp tối ưu trực tiếp *"mixed binary-continuous space without decoders, or recent specialized heuristics for probabilistic barrier coverage"*.

## 1. Kết luận chính

1. **Phải trích dẫn PS-MOEA/D [1]. Bài này rất gần với bài của nhóm và hiện chưa có trong danh mục tham khảo.** Nó tối ưu đồng thời trạng thái kích hoạt và bán kính trên barrier 1D dài 1000. Hai trong ba mục tiêu của nó là số sensor và tổng năng lượng. Khác biệt chính: dùng mô hình disk, không phải probabilistic.
2. **Không tìm thấy bài nào có đủ cả bốn yếu tố:** probabilistic sensing có cộng dồn, barrier, bán kính điều chỉnh được, và Pareto front số sensor–năng lượng. Khoảng trống nghiên cứu vẫn còn, nhưng cần phát biểu hẹp hơn hiện tại (mục 5).
3. **Baseline đề xuất:** (a) Direct Mixed-Variable NSGA-II theo [7], (b) PS-MOEA/D [1] chuyển sang mô hình probabilistic, (c) nếu còn thời gian, greedy theo điểm yếu nhất kiểu GSMS/JSQE [3, 4].
4. **Repo đã có sẵn một phần baseline (b).** `other_paper/MOEAD.py` và `other_paper/NSGA.py` cài đặt đúng ba mục tiêu và thủ tục Cover-Shrink của [1].

## 2. Bảng tổng hợp

Mức đọc: **F** = đã đọc các phần liên quan trong toàn văn; **A** = chỉ đọc abstract; **S** = chỉ có metadata và đoạn trích từ kết quả tìm kiếm, cần đọc lại trước khi trích dẫn nội dung.

### Nhóm A. Gần nhất về bài toán

| # | Bài | Sensing | Biến quyết định | Mục tiêu | Mức đọc |
|---|---|---|---|---|---|
| 1 | Zhang et al., PS-MOEA/D, *IEEE Trans. Cybernetics* 47(11), 2017 | Disk | Kích hoạt + bán kính | Năng lượng, số sensor, bán kính lớn nhất | F |
| 2 | Fan et al., MCLC, *ACM TOSN* 11(1), 2014 | Disk | Bán kính (0 = tắt) | Tổng năng lượng | F (phần mở đầu) |
| 3 | Xu et al., GSMS, *IEEE Access* 7, 2019 | Probabilistic | Kích hoạt | Ít sensor nhất, đảm bảo chất lượng | A |
| 4 | Shao et al., JSQE, *Sensors* 22(11), 2022 | Probabilistic (Elfes) | Kích hoạt | Chất lượng điểm yếu nhất, số sensor | F |
| 5 | Dong et al., BSAS, *IEEE Access* 8, 2020 | Probabilistic | Lịch + bán kính | Chất lượng đoạn yếu nhất | A |
| 6 | Xu et al., BCRAS, *J. Internet Technology* 26(4), 2025 | Probabilistic | Lịch + bán kính rời rạc | Chất lượng giám sát | F |

### Nhóm B. Tối ưu trực tiếp không gian mixed binary-continuous

| # | Bài | Cách biểu diễn và toán tử | Xử lý ràng buộc | Mức đọc |
|---|---|---|---|---|
| 7 | Duro et al., *EJOR* 307(1), 2023 | NSGA-II mixed-integer; toán tử riêng cho biến liên tục và rời rạc | Constrained domination | F |
| 8 | Trivedi et al., *IEEE Trans. Ind. Informatics* 11(6), 2015 | MOEA/D: GA cho biến nhị phân, DE cho biến liên tục | Feasibility rules + repair cho ràng buộc cân bằng tải | F |
| 9 | Tian et al., SparseEA, *IEEE TEVC* 24(2), 2020 | Hai lớp: `mask` nhị phân × `dec` thực; SBX + polynomial mutation cho `dec` | Bài không tập trung vào ràng buộc | F |
| 10 | Ali et al., *IEEE Access* 12, 2024 | Toán tử lai nhị phân + số thực, bidirectional coevolution | Ràng buộc mạng điện (MINLP) | A |
| 11 | Shir & Emmerich, *IEEE TEVC* 29(3), 2025 | MOEA với mutation/crossover mixed-integer, so với CPLEX | Chỉ box constraints | A |
| 12 | Dong et al., FCWNEA, *Information Sciences* 659, 2024 | Mạng trọng số fully connected cho mixed-variable MOP | Chưa xác minh | S |
| 13 | Hamano et al., *ACM TELO* 4(2), 2024 | CMA-ES có chặn dưới xác suất biên cho biến nguyên | Chưa xác minh | A |
| 14 | Tušar et al., bbob-biobj-mixint, *GECCO* 2019 | Bộ benchmark mixed-integer hai mục tiêu | Không áp dụng | A |

### Nhóm C. Bối cảnh

| # | Bài | Lý do trích dẫn | Mức đọc |
|---|---|---|---|
| 15 | Zhang et al., BaCo, *IEEE ICC* 2016 | Strong barrier, probabilistic, ít sensor nhất, có decision fusion | F (phần mô hình) |
| 16 | Si et al., *IEEE Sensors J.* 20(10), 2020 | Lấp khoảng trống barrier bằng sensor di động, probabilistic | A |
| 17 | Fan et al., *IEEE Sensors J.* 17(3), 2017 | Heuristic phân tán dựng barrier từ trái sang phải, probabilistic có hướng | A |
| 18 | Chang et al., *IEEE Sensors J.* 22(4), 2022 | Kết hợp sensor (nodes alliance) dưới nước | A |
| 19 | Harizan et al., preprint Research Square, 11/2026 | NSGA-II cho barrier scheduling | F |
| 20 | Jia et al., *Comput. Math. Appl.* 57(11–12), 2009 | NSGA-II có bán kính điều chỉnh, area coverage | S |
| 21 | Zhang et al., *EMO* 2015 | Bản hội nghị trước của [1], có so sánh với weighted-sum | S |
| 22 | Boualem et al., *Peer-to-Peer Netw. Appl.* 17, 2024 | Strong k-barrier, phát hiện xâm nhập theo xác suất | S |

## 3. Phân tích các bài quan trọng nhất

### [1] PS-MOEA/D: đối thủ trực tiếp

| | PS-MOEA/D | RDC-MOEA |
|---|---|---|
| Barrier | Đoạn thẳng, L = 1000 | Đoạn thẳng, L = 1000 |
| Sensing | Disk, cần ít nhất một sensor phủ | Suy giảm mũ, cộng dồn nhiều sensor |
| Năng lượng | ρ·r^κ, với κ = 2 | Tích phân theo mô hình suy giảm |
| Gán bán kính | Cover-Shrink, O(N) | RadiusFormalize |
| Backbone | MOEA/D + local search + phân bổ tài nguyên | NSGA-II, MOEA/D, NSPSO |
| Baseline | MOEA/D-GRA, NSGA-II, SPEA2, IBEA | RDC-MOEA/D, RDC-NSPSO, Common-Radius |
| Phân bố sensor | Uniform và Gaussian, 100–900 sensor | Uniform, 100–300 sensor |

**Lưu ý:** tuy mã hoá là cặp (μᵢ, rᵢ), crossover và mutation chỉ tác động lên trạng thái kích hoạt; bán kính do Cover-Shrink tính ra. Về bản chất, đây cũng là một decoder/repair. Vì vậy:

- [1] đáp ứng vế *specialized* của reviewer, **không** đáp ứng vế *without decoders*. Vế đó cần baseline (a).
- Không nên viết rằng ý tưởng "tiến hoá trạng thái, suy ra bán kính" là hoàn toàn mới. Điểm mới là decoder cho **cường độ cộng dồn** (valley point) và framework dùng chung cho nhiều backbone.

Thực nghiệm Gaussian của [1] cũng là tiền lệ cho phần nonuniform deployment trong kế hoạch revision.

### [2] MCLC: cơ sở lý thuyết

Bài chứng minh bài toán liên tục là NP-hard, và đưa ra thuật toán chính xác đa thức cho trường hợp **tập bán kính hữu hạn**. RadiusFormalize tìm bán kính nguyên, nên reviewer có thể hỏi vì sao cần EA. Nên trả lời trước: MCLC là một mục tiêu và dùng disk; bài của nhóm có hai mục tiêu và phủ cộng dồn.

### [3]–[6] Heuristic cho probabilistic barrier

GSMS và JSQE có chung ý tưởng: tìm điểm có xác suất phát hiện thấp nhất, rồi bật sensor đóng góp nhiều nhất cho điểm đó. BSAS và BCRAS thêm bán kính điều chỉnh được, nhưng cho sensor dùng năng lượng mặt trời và theo lịch thời gian.

BCRAS dùng mô hình suy giảm cùng họ với bài của nhóm: bằng 1 ở vùng chắc chắn, giảm theo hàm mũ ở vùng không chắc chắn, bằng 0 ở ngoài. Đây là trích dẫn mới (2025) tốt để biện minh cho sensing model.

Bốn bài này tối đa hoá chất lượng hoặc tối thiểu hoá số sensor, không bài nào trả về Pareto front số sensor–năng lượng.

### [7]–[9] Tối ưu trực tiếp

- **[7]** là mẫu phù hợp nhất cho Direct Mixed-Variable NSGA-II: toán tử tách riêng theo loại biến, ràng buộc xử lý bằng constrained domination.
- **[8]** là lựa chọn nếu muốn baseline trực tiếp dùng MOEA/D. Bài toán unit commitment có cấu trúc tương tự: bật/tắt tổ máy cộng công suất liên tục, tương ứng bật/tắt sensor cộng bán kính. Lưu ý bài vẫn có một bước repair.
- **[9]** có cấu trúc `mask × dec` khớp với u × R. Tuy vậy SparseEA hướng đến nghiệm thưa, và cần bổ sung xử lý ràng buộc.

## 4. Đề xuất baseline

### (a) Direct Mixed-Variable NSGA-II: bắt buộc

- **Chromosome:** u ∈ {0,1}^N và R ∈ [0, 500]^N.
- **Toán tử:** crossover và bit-flip như RDC-NSGA-II cho u; SBX và polynomial mutation cho R.
- **Ràng buộc:** CV = tích phân của max(0, γ − I(x)) trên barrier; dùng constrained domination.
- **Rủi ro:** khởi tạo ngẫu nhiên trên [0, 500] có thể cho nghiệm khả thi nhưng tốn rất nhiều năng lượng. Nên báo cáo tỷ lệ khả thi và mô tả rõ cách khởi tạo, để reviewer không cho rằng baseline bị làm yếu.

### (b) PS-MOEA/D chuyển sang probabilistic: rất nên có

Với bán kính disk rᵢ do Cover-Shrink trả về, có hai cách đổi sang R_U (suy luận từ công thức của bài, chưa chạy thử):

- **An toàn:** R_U = r/(k−1). Mọi điểm có I(x) ≥ 1 ≥ γ, nên luôn khả thi nếu R_U ≤ 500.
- **Chặt hơn:** (k−1)·R_U = r − ln(1/γ)/β. Tại biên, I = γ; cần R_U ≥ ln(1/γ)/β. Với tham số mặc định, phần giảm là 0.693.

Nên dùng cách chặt hơn để so sánh công bằng. Bỏ mục tiêu thứ ba (bán kính lớn nhất) và tính năng lượng theo công thức (10) của bài.

Code có sẵn trong `other_paper/` **chưa phải bản tái hiện đầy đủ của [1]**:

- Chưa có local search và phân bổ tài nguyên tính toán.
- Hàm fitness là tổng có trọng số, không phải Tchebycheff.
- Đang cố định N = 150 và một file dataset.
- Bước shrink lấy `max`, trong khi Algorithm 3 của [1] in `min`. Phần giải thích bằng lời trong [1] lại khớp với `max`, và `max` mới giữ được độ phủ.

### (c) Greedy theo điểm yếu nhất: nên có nếu còn thời gian

Dựa trên [3, 4]: với một bán kính chung R, lặp lại việc bật sensor đóng góp nhiều nhất cho điểm có I(x) thấp nhất, đến khi mọi điểm đạt γ. Quét R để thu được một front. Cách này rẻ, tất định, và đáp ứng vế *recent specialized heuristics*. Cần ghi rõ đây là bản phỏng theo, vì mô hình gốc khác.

### So với kế hoạch revision hiện tại

Kế hoạch chọn weighted-sum (ICCIES 2025) hoặc một constrained MOEA làm baseline thứ hai. Tôi đề xuất ưu tiên PS-MOEA/D: đây là bài của nhóm tác giả khác, đăng ở tạp chí mạnh và gần bài toán hơn. Weighted-sum là công trình của chính nhóm, nên chỉ so với nó khó thuyết phục reviewer.

## 5. Ảnh hưởng đến cách viết bài

**Câu cần sửa.** Related Works hiện nói các nghiên cứu trước chủ yếu tối ưu một mục tiêu hoặc dùng weighted-sum. [1] và [21] là phản ví dụ. Đoạn thay thế gợi ý:

> Multi-objective barrier coverage with adjustable sensing ranges was studied by Zhang et al. [1], who jointly minimized total power, the number of active sensors, and the maximum sensing range using a problem-specific MOEA/D with a cover-shrink repair procedure. Their formulation, however, relies on the deterministic disk model, in which each barrier point must be covered by a single sensor. Under probabilistic sensing, bottleneck-oriented heuristics such as GSMS [3] and JSQE [4] schedule sensors according to their cooperative detection probability, and BSAS [5] and BCRAS [6] further adjust sensing radii for solar-powered networks. These methods optimize surveillance quality or the number of active sensors and do not approximate the Pareto front between active-sensor count and energy consumption.

> Mixed binary-continuous problems can also be searched directly, by applying type-specific variation operators within NSGA-II [7], by hybridizing GA and DE within MOEA/D [8], or by two-layer mask-and-value encodings [9]. Such approaches leave coverage feasibility to generic constraint handling, whereas RDC-MOEA constructs the radii from the activation pattern. We compare against a direct mixed-variable NSGA-II to quantify this difference.

**Câu hỏi khó có thể gặp: mô hình probabilistic khác disk bao nhiêu ở tham số mặc định?** Với β = 1, γ = 0.5, phần phủ thêm của một sensor chỉ là ln 2 ≈ 0.69 đơn vị. Khoảng cách tối đa giữa vùng chắc chắn của hai sensor là 2·ln 4 ≈ 2.77 khi cộng dồn, so với 1.39 khi không cộng dồn. Barrier dài 1000, nên lợi ích của cộng dồn có thể nhỏ khi khoảng cách giữa các sensor lớn. Nên chuẩn bị:

- Nhấn mạnh kết quả với β = 0.5 và γ = 0.3, nơi vùng suy giảm có tác dụng lớn hơn.
- Dùng baseline (b) để đo trực tiếp lợi ích của decoder cộng dồn so với Cover-Shrink.

## 6. Thứ tự nên đọc

1. **[1]** toàn văn, nhất là Section III và Algorithm 3.
2. **[7]** Phụ lục về NSGA-II và phần toán tử, trước khi viết baseline (a).
3. **[4]** rồi **[6]**, cho baseline (c) và phần sensing model.
4. **[2]** phần thuật toán chính xác cho trường hợp rời rạc.
5. **[8]** hoặc **[9]** nếu muốn thêm baseline trực tiếp thứ hai.

## 7. Phạm vi và giới hạn

- Tìm qua web, Crossref và OpenAlex; chưa tìm trực tiếp trong Scopus, Web of Science hay IEEE Xplore. "Không tìm thấy" không có nghĩa là không tồn tại.
- Không mở được toàn văn của [3], [5], [12] và [20]. Các bài mức **S** cần đọc lại trước khi trích dẫn nội dung.
- [19] là preprint chưa bình duyệt, đăng sau preprint của nhóm (09/10/2026). Bài dùng sensing nhị phân, bán kính cố định, chromosome chỉ gồm trạng thái kích hoạt. Có thể nhắc như công trình đồng thời, không cần làm baseline.
- Số trang của [1] chưa xác minh được, cần lấy từ IEEE Xplore.
