# Tổng hợp tài liệu liên quan cho bài toán B-PSBC (RDC-MOEA)

Tài liệu này tổng hợp các nghiên cứu liên quan gần nhất với bài báo **RDC-MOEA** (*A Radius-Decoder-assisted Constrained Multi-Objective Evolutionary Algorithm for Probabilistic Strong Barrier Coverage in Multimedia Wireless Sensor Networks*), ưu tiên hai hướng bổ sung đối chứng quan trọng:

1. **Tối ưu trực tiếp trong không gian *mixed binary–continuous* không dùng decoder** (*mixed-variable / sparse-constrained CMOEAs* và các MOEA đồng mã hóa kích hoạt + bán kính).
2. **Các heuristic và thuật toán chuyên biệt gần đây cho *probabilistic barrier coverage* và *adjustable sensing range barrier coverage***.

*(Các bài báo dưới đây đều nằm ngoài danh sách tham khảo `[1]–[40]` hiện có trong bản thảo JNSM.)*

---

## 1. Bối cảnh bài toán hiện tại & khoảng trống đối chứng

- **Bài toán B-PSBC:**
  - Mục tiêu 1 (số sensor hoạt động / độ thưa $L_0$): $f_1(\mathbf{u}) = \sum_{i=1}^N u_i$.
  - Mục tiêu 2 (tổng năng lượng): $f_2(\mathbf{u}, \mathbf{r}) = \sum_{i=1}^N u_i E(R_{U,i})$.
  - Ràng buộc liên tục trên hàng rào 1D $B = [0, L]$: $I(x; \mathbf{u}, \mathbf{r}) \ge \gamma,\ \forall x \in B$.
  - Ràng buộc biến hỗn hợp: $u_i \in \{0, 1\},\ 0 \le R_{U,i} \le R_U^{\max} u_i,\ i = 1, \dots, N$.
- **Khoảng trống đối chứng hiện có trong bản thảo:**
  - Các thuật toán đối chứng chính (`RDC-MOEA/D`, `RDC-NSPSO`) đều dùng chung decoder `RadiusFormalize`; phần ablation chỉ so sánh với `Common-Radius NSGA-II`.
  - Chưa có thực nghiệm so sánh với các phương pháp tối ưu trực tiếp $(\mathbf{u}, \mathbf{r})$ trong không gian hỗn hợp nhị phân–liên tục (không dùng decoder bài toán) và chưa đối chứng thực nghiệm với các heuristic/thuật toán chuyên biệt gần đây cho *probabilistic barrier coverage* (kể cả phương pháp weighted-sum của My & Thi `[31]` đã trích dẫn ở Related Works).

---

## 2. Nhóm 1: Tối ưu trực tiếp trong không gian *mixed binary–continuous* không dùng decoder

Về mặt cấu trúc toán học, B-PSBC có mặt nạ nhị phân $\mathbf{u} \in \{0,1\}^N$ điều khiển trực tiếp việc bật/tắt vector biến liên tục $\mathbf{r} \in [0, R_U^{\max}]^N$, với mục tiêu $f_1(\mathbf{u}) = \|\mathbf{u}\|_0$. Cấu trúc này khớp trực tiếp với lớp bài toán **Sparse Constrained Multi-Objective Optimization (SCMOP)** và **Mixed-Variable Constrained Multi-Objective Optimization (CMOP)**.

### 2A. Sparse & Mixed-Variable CMOEAs (không dùng problem-specific decoder)

#### 1. Shao, Tian, Zhang, & Zhang (2026) — SCMOP với Adaptive Search Space Switching
- **Tên bài:** *An Evolutionary Algorithm With Adaptive Search Space Switching and Constraint-Guided Operators for Sparse Constrained Multiobjective Optimization*
- **Tác giả:** Shuai Shao, Ye Tian, Yajie Zhang, Xingyi Zhang
- **Tạp chí:** *IEEE Transactions on Systems, Man, and Cybernetics: Systems* (2026)
- **DOI:** https://doi.org/10.1109/TSMC.2026.3704713
- **Ý tưởng chính:** Chuyên giải các bài toán đa mục tiêu vừa có nghiệm thưa (*sparse*) vừa có ràng buộc chặt (*constrained*) thông qua cơ chế chuyển đổi không gian tìm kiếm thích nghi và toán tử sinh con dẫn hướng theo ràng buộc, không phụ thuộc decoder đặc thù.
- **Liên hệ với B-PSBC:** Phù hợp nhất để trích dẫn và đối chứng ở mảng SOTA không decoder cho cấu trúc $(\mathbf{u}, \mathbf{r})$ có ràng buộc chặt.

#### 2. Tian, Zhang, Wang, & Jin (2020) — SparseEA
- **Tên bài:** *An Evolutionary Algorithm for Large-Scale Sparse Multi-Objective Optimization Problems*
- **Tác giả:** Ye Tian, Xingyi Zhang, Chao Wang, Yaochu Jin
- **Tạp chí:** *IEEE Transactions on Evolutionary Computation*, vol. 24, no. 2, pp. 380–393 (2020)
- **DOI:** https://doi.org/10.1109/TEVC.2019.2918140
- **Ý tưởng chính:** Dùng biểu diễn lai hai lớp gồm `Mask` (nhị phân) và `Dec` (liên tục), kết hợp đánh giá điểm đóng góp từng biến để khởi tạo và sinh nghiệm thưa mà không cần decoder bài toán.
- **Liên hệ với B-PSBC:** Cặp `(Mask, Dec)` ánh xạ 1–1 sang `(u, r)` của B-PSBC; khi gắn thêm nguyên tắc Constrained Dominance Principle (CDP) sẽ tạo thành baseline decoder-free rất tự nhiên.

#### 3. Zhang, Tian, & Zhang (2023; online 2021) — SparseEA2
- **Tên bài:** *Improved SparseEA for Sparse Large-Scale Multi-Objective Optimization Problems*
- **Tác giả:** Yajie Zhang, Ye Tian, Xingyi Zhang
- **Tạp chí:** *Complex & Intelligent Systems*, vol. 9, no. 2, pp. 1127–1142 (2023; first online 2021)
- **DOI:** https://doi.org/10.1007/s40747-021-00553-0
- **Ý tưởng chính:** Cải tiến SparseEA bằng cơ chế biến dị theo nhóm liên kết giữa thành phần nhị phân (`Mask`) và biến thực (`Dec`).
- **Liên hệ với B-PSBC:** Xử lý đúng sự phụ thuộc chặt giữa trạng thái bật/tắt sensor $u_i$ và bán kính $R_{U,i}$ trong tìm kiếm trực tiếp không decoder.

#### 4. Dong, Zhang, Wang, Liao, & Wang (2024) — Mixed-Variable MOEA với Weight Networks
- **Tên bài:** *An evolutionary algorithm based on fully connected weight networks for mixed-variable multi-objective optimization*
- **Tác giả:** Nanjiang Dong, Tao Zhang, Rui Wang, Xiangke Liao, Ling Wang
- **Tạp chí:** *Information Sciences* (2024)
- **DOI:** https://doi.org/10.1016/j.ins.2023.120053
- **Ý tưởng chính:** Dùng mạng trọng số kết nối đầy đủ để học tương quan giữa các biến rời rạc/nhị phân và biến liên tục trong tối ưu đa mục tiêu hỗn hợp.
- **Liên hệ với B-PSBC:** Đại diện gần đây cho nhóm thuật toán *mixed-variable MOEA* tổng quát không dùng decoder.

#### 5. Chen, Zhou, & Das (2021) — Khai thác tương quan biến trong Mixed-Integer Constrained MOEA
- **Tên bài:** *Utilizing Dependence among Variables in Evolutionary Algorithms for Mixed-Integer Programming: A Case Study on Multi-Objective Constrained Portfolio Optimization*
- **Tác giả:** Yi Chen, Aimin Zhou, Swagatam Das
- **Tạp chí:** *Swarm and Evolutionary Computation* (2021)
- **DOI:** https://doi.org/10.1016/j.swevo.2021.100928
- **Ý tưởng chính:** Mô hình hóa trực tiếp sự phụ thuộc giữa biến nhị phân chọn phần tử và biến liên tục gán trọng số dưới ràng buộc đa mục tiêu.
- **Liên hệ với B-PSBC:** Cấu trúc bài toán chọn phần tử + gán biến liên tục có ràng buộc tương đồng trực tiếp với chọn sensor + gán bán kính cảm nhận.

#### 6. Shir & Emmerich (2024) — Mathematical Programming vs. Evolutionary Computation cho Mixed-Integer MOO
- **Tên bài:** *Multi-Objective Mixed-Integer Quadratic Models: A Study on Mathematical Programming and Evolutionary Computation*
- **Tác giả:** Ofer M. Shir, Michael Emmerich
- **Tạp chí:** *IEEE Transactions on Evolutionary Computation* (2024)
- **DOI:** https://doi.org/10.1109/TEVC.2024.3374519
- **Ý tưởng chính:** Phân tích và so sánh các phương pháp tiến hóa mixed-integer với bộ giải quy hoạch toán học (*white-box solvers*) trên bài toán đa mục tiêu có biến nguyên/nhị phân và liên tục.
- **Liên hệ với B-PSBC:** Củng cố phần thảo luận học thuật về thách thức khi tiến hóa trực tiếp trong không gian mixed binary–continuous.

#### 7. Blank & Deb (2020) — `pymoo` (Chuẩn Mixed-Variable NSGA-II + CDP)
- **Tên bài:** *pymoo: Multi-Objective Optimization in Python*
- **Tác giả:** Julian Blank, Kalyanmoy Deb
- **Tạp chí:** *IEEE Access*, vol. 8, pp. 89497–89509 (2020)
- **DOI:** https://doi.org/10.1109/ACCESS.2020.2990567
- **Ý tưởng chính:** Cung cấp kiến trúc chuẩn cho tối ưu đa mục tiêu hỗn hợp (`Binary` + `Real`) với toán tử phân tách theo kiểu biến (two-point/uniform + bit-flip cho phần nhị phân; SBX + polynomial mutation cho phần liên tục) và CDP.
- **Liên hệ với B-PSBC:** Cơ sở trực tiếp và minh bạch nhất để cài đặt baseline **Mixed-Variable NSGA-II (no decoder)** đối chứng 1–1 với `RDC-NSGA-II`.

---

### 2B. Các CMOEA tổng quát không decoder (Generic Constraint-Handling Baselines)

Có thể chạy trực tiếp trên không gian $(\mathbf{u}, \mathbf{r})$ bằng cách ghép toán tử hỗn hợp nhị phân–liên tục và hàm vi phạm ràng buộc $CV(\mathbf{u}, \mathbf{r}) = \int_0^L \max(0, \gamma - I(x;\mathbf{u},\mathbf{r}))\,dx$ (hoặc rời rạc hóa trên lưới kiểm tra $B$ điểm):

#### 8. Tian, Zhang, Xiao, Zhang, & Jin (2021) — CCMO
- **Tên bài:** *A Coevolutionary Framework for Constrained Multiobjective Optimization Problems*
- **Tác giả:** Ye Tian, Tao Zhang, Jianhua Xiao, Xingyi Zhang, Yaochu Jin
- **Tạp chí:** *IEEE Transactions on Evolutionary Computation*, vol. 25, no. 1, pp. 102–116 (2021)
- **DOI:** https://doi.org/10.1109/TEVC.2020.3004012
- **Ý tưởng chính:** Đồng tiến hóa 2 quần thể song song (quần thể chính xét ràng buộc, quần thể phụ bỏ qua ràng buộc) và chia sẻ cá thể con giúp vượt qua vùng bất khả thi rộng.

#### 9. Tian, Yao, Zhang, & Jin (2022) — CMOEA-MS
- **Tên bài:** *Balancing Objective Optimization and Constraint Satisfaction in Constrained Evolutionary Multiobjective Optimization*
- **Tác giả:** Ye Tian, Yaren Yao, Xingyi Zhang, Yaochu Jin
- **Tạp chí:** *IEEE Transactions on Cybernetics*, vol. 52, no. 9, pp. 9559–9572 (2022)
- **DOI:** https://doi.org/10.1109/TCYB.2020.3021138
- **Ý tưởng chính:** Tự động cân bằng ưu tiên giữa tối ưu mục tiêu và thỏa mãn ràng buộc theo hai giai đoạn dựa trên tỷ lệ nghiệm khả thi trong quần thể.

#### 10. Li, Chen, Fu, & Yao (2019) — C-TAEA
- **Tên bài:** *Two-Archive Evolutionary Algorithm for Constrained Multiobjective Optimization*
- **Tác giả:** Ke Li, Renzhi Chen, Guangtao Fu, Xin Yao
- **Tạp chí:** *IEEE Transactions on Evolutionary Computation*, vol. 23, no. 2, pp. 303–315 (2019)
- **DOI:** https://doi.org/10.1109/TEVC.2018.2855411
- **Ý tưởng chính:** Duy trì đồng thời Convergence Archive (CA, ưu tiên khả thi & hội tụ) và Diversity Archive (DA, bỏ ràng buộc để mở rộng đa dạng), rất hiệu quả khi biên khả thi bị đứt đoạn.

#### 11. Fan et al. (2019) — PPS
- **Tên bài:** *Push and Pull Search for Solving Constrained Multi-objective Optimization Problems*
- **Tác giả:** Zhun Fan, Wenji Li, Xinye Cai, Hui Li, Caimin Wei, Qingfu Zhang, Kalyanmoy Deb, Erik Goodman
- **Tạp chí:** *Swarm and Evolutionary Computation*, vol. 44, pp. 665–679 (2019)
- **DOI:** https://doi.org/10.1016/j.swevo.2018.08.017
- **Ý tưởng chính:** Tách quá trình tìm kiếm thành pha *Push* (bỏ qua ràng buộc để tiệm cận Pareto không ràng buộc) và pha *Pull* (kéo quần thể về vùng khả thi bằng phương pháp $\varepsilon$-constraint cải tiến).

---

### 2C. Mã hóa trực tiếp activation + adjustable sensing radius trong WSN

#### 12. Jia, Chen, Chang, Wen, & Song (2009) — Adjustable-Radius WSN Coverage với NSGA-II
- **Tên bài:** *Multi-objective optimization for coverage control in wireless sensor network with adjustable sensing radius*
- **Tác giả:** Jie Jia, Jian Chen, Guiran Chang, Yingyou Wen, Jingping Song
- **Tạp chí:** *Computers & Mathematics with Applications*, vol. 57, no. 11–12, pp. 1767–1775 (2009)
- **DOI:** https://doi.org/10.1016/j.camwa.2008.10.037
- **Ý tưởng chính:** Công trình kinh điển sử dụng NSGA-II để tối ưu đồng thời số nút hoạt động, năng lượng và độ phủ bằng cách mã hóa trực tiếp trạng thái kích hoạt cùng bán kính cảm nhận điều chỉnh trong nhiễm sắc thể.

---

## 3. Nhóm 2: Các heuristic & thuật toán chuyên biệt cho *Probabilistic Barrier Coverage* và *Adjustable Sensing Range*

### 3A. Các nghiên cứu gần đây (2020–2025)

#### 13. Xu, Li, Chang, Kuo, & Roy (2025) — Probabilistic Barrier Coverage với Adjustable-Range Sensors
- **Tên bài:** *Dynamic Weather-Adaptive Enhanced Barrier Coverage with Adjustable-Range Sensors for WRSNs*
- **Tác giả:** Pei Xu, You-Xi Li, Chih-Yung Chang, Chin-Hwa Kuo, Diptendu Sinha Roy
- **Tạp chí:** *Journal of Internet Technology*, vol. 26, no. 4 (2025)
- **DOI:** https://doi.org/10.70003/160792642025072604011
- **Ý tưởng chính:** Kết hợp mô hình cảm nhận xác suất (*Probabilistic Sensing Model*), cảm biến có bán kính điều chỉnh được (*adjustable sensing range*) và heuristic lập lịch/điều chỉnh bán kính dựa trên xác suất phát hiện hợp tác tại các điểm thắt cổ chai (*bottleneck points*) để tiết kiệm năng lượng.
- **Liên hệ với B-PSBC:** Một trong những heuristic chuyên biệt mới nhất (2025) kết hợp đồng thời cả 3 yếu tố: *barrier coverage*, *probabilistic sensing*, và *adjustable sensing range*.

#### 14. Binh, Thien, Luong, & Ngoc (2024) — $k$-Strong Barrier Coverage dưới Probabilistic Sensing Model
- **Tên bài:** *An Efficient Approach to the $k$-Strong Barrier Coverage Problem Under the Probabilistic Sensing Model in Wireless Multimedia Sensor Networks*
- **Tác giả:** Nguyen Thi My Binh, Nguyen Van Thien, Ho Viet Duc Luong, Dang The Ngoc
- **Xuất bản:** *Ad Hoc Networks* (LNICST, Springer, Cham) (2024)
- **DOI:** https://doi.org/10.1007/978-3-031-55993-8_13
- **Ý tưởng chính:** Đề xuất phương pháp giải trực tiếp bài toán $k$-strong barrier coverage dưới mô hình cảm nhận xác suất trong WMSNs.
- **Liên hệ với B-PSBC:** Cực kỳ sát đề tài nhưng chưa thấy liệt kê trong tài liệu tham khảo của bản JNSM hiện tại (bản hiện tại mới dẫn bài deterministic `[9]`).

#### 15. Si, Ma, Tao, Fu, & Shu (2020) — Energy-Efficient Probabilistic Barrier Coverage
- **Tên bài:** *Energy-Efficient Barrier Coverage With Probabilistic Sensors in Wireless Sensor Networks*
- **Tác giả:** Pengju Si, Junlei Ma, Fazhan Tao, Zhumu Fu, Lei Shu
- **Tạp chí:** *IEEE Sensors Journal*, vol. 20, no. 10, pp. 5624–5633 (2020)
- **DOI:** https://doi.org/10.1109/JSEN.2020.2970435
- **Ý tưởng chính:** Xét bài toán barrier coverage dưới mô hình cảm nhận xác suất suy giảm theo khoảng cách; xác định các *safe cells* / lỗ hổng hàng rào và dùng thuật toán ghép cặp Kuhn–Munkres để vá hàng rào với chi phí năng lượng nhỏ nhất.
- **Liên hệ với B-PSBC:** Là tài liệu chuẩn về thuật toán chuyên biệt cho *probabilistic barrier coverage* trong giai đoạn gần đây.

#### 16. Dong, Shang, Chang, & Roy (2020) — Adaptive Sensing Range cho Barrier Coverage
- **Tên bài:** *Barrier Coverage Mechanism Using Adaptive Sensing Range for Renewable WSNs*
- **Tác giả:** Zaixiu Dong, Cuijuan Shang, Chih-Yung Chang, Diptendu Sinha Roy
- **Tạp chí:** *IEEE Access*, vol. 8, pp. 86095–86111 (2020)
- **DOI:** https://doi.org/10.1109/ACCESS.2020.2992867
- **Ý tưởng chính:** Thiết kế cơ chế heuristic điều chỉnh bán kính cảm nhận thích nghi cục bộ cho các sensor dọc theo hàng rào để lấp khoảng trống và tối ưu sử dụng năng lượng.
- **Liên hệ với B-PSBC:** Cơ chế điều chỉnh bán kính theo khoảng trống cục bộ rất gần về mặt trực giác với `RadiusFormalize`.

#### 17. Singh, Nagar, Sharma, & Kotiyal (2021) — Dự đoán xác suất $k$-Barrier Coverage bằng GPR
- **Tên bài:** *A Gaussian Process Regression Approach to Predict the $k$-barrier Coverage Probability for Intrusion Detection in Wireless Sensor Networks*
- **Tác giả:** Abhilash Singh, Jaiprakash Nagar, Sandeep Sharma, Vaibhav Kotiyal
- **Tạp chí:** *Expert Systems with Applications*, vol. 172, 114603 (2021)
- **DOI:** https://doi.org/10.1016/j.eswa.2021.114603
- **Ý tưởng chính:** Dùng hồi quy quá trình Gaussian (GPR) làm mô hình thay thế để dự đoán xác suất $k$-barrier coverage trong WSNs.
- **Liên hệ với B-PSBC:** Mở hướng thảo luận/tham khảo về giảm chi phí đánh giá ràng buộc phủ xác suất liên tục (surrogate-assisted constraint evaluation).

---

### 3B. Các thuật toán 1D DP, xấp xỉ & heuristic nền tảng (2009–2018)

#### 18. Zhang, Fan, Lee, Li, Zhao, & Liu (2018) — Quy hoạch động cho Barrier Coverage trên miền tuyến tính
- **Tên bài:** *Minimizing the total cost of barrier coverage in a linear domain*
- **Tác giả:** Xiao Zhang, Haosheng Fan, Victor C. S. Lee, Minming Li, Yingchao Zhao, Chuang Liu
- **Tạp chí:** *Journal of Combinatorial Optimization*, vol. 36, pp. 1344–1361 (2018)
- **DOI:** https://doi.org/10.1007/s10878-018-0306-6
- **Ý tưởng chính:** Giải bài toán tối thiểu hóa tổng chi phí (năng lượng theo bán kính điều chỉnh) của barrier coverage trên miền tuyến tính 1D bằng quy hoạch động (DP).
- **Liên hệ với B-PSBC:** Rất sát giả thiết thực nghiệm $y_i = 0,\ x_i \in [0,L]$ của RDC-MOEA; có thể mở rộng ý tưởng DP 1D (với tập mức bán kính rời rạc) làm baseline hoặc để đánh giá khoảng cách tối ưu của decoder greedy `RadiusFormalize`.

#### 19. Fan, Li, Sun, Wan, & Zhao (2014) — Barrier Coverage với Adjustable Ranges
- **Tên bài:** *Barrier Coverage by Sensors with Adjustable Ranges*
- **Tác giả:** Haosheng Fan, Minming Li, Xianwei Sun, Peng-Jun Wan, Yingchao Zhao
- **Tạp chí:** *ACM Transactions on Sensor Networks (TOSN)*, vol. 11, no. 1, Article 14 (2014)
- **DOI:** https://doi.org/10.1145/2629518
- **Ý tưởng chính:** Phân tích độ phức tạp và đề xuất thuật toán chính xác (DP) cùng thuật toán xấp xỉ cho bài toán barrier coverage với bán kính cảm nhận điều chỉnh được để cực tiểu hóa tổng công suất.

#### 20. Chen, Li, & Lai (2013; INFOCOM 2012) — Global & Local Algorithms cho Probabilistic Barrier Coverage
- **Tên bài:** *Energy-Efficient Intrusion Detection With a Barrier of Probabilistic Sensors: Global and Local*
- **Tác giả:** Jiming Chen, Junkun Li, Ten-Hwang Lai
- **Tạp chí / Hội nghị:** *IEEE Transactions on Wireless Communications*, vol. 12, no. 9, pp. 4742–4755 (2013); bản hội nghị *IEEE INFOCOM 2012*
- **DOI (INFOCOM 2012):** https://doi.org/10.1109/INFCOM.2012.6195535
- **Ý tưởng chính:** Công trình nền tảng về *probabilistic barrier coverage* tối ưu năng lượng / số sensor, đưa bài toán về tìm đường đi ngắn nhất trên đồ thị bảo vệ (global algorithm) kết hợp heuristic phân tán (local algorithm).
- **Liên hệ với B-PSBC:** Tài liệu cốt lõi cần bổ sung vào Related Works khi bàn về các thuật toán chuyên biệt cho probabilistic barrier coverage.

#### 21. Mostafaei (2015) — Stochastic Barrier Coverage bằng Learning Automata
- **Tên bài:** *Stochastic Barrier Coverage in Wireless Sensor Networks Based on Distributed Learning Automata*
- **Tác giả:** Habib Mostafaei
- **Tạp chí:** *Computer Communications*, vol. 55, pp. 51–61 (2015)
- **DOI:** https://doi.org/10.1016/j.comcom.2014.10.003
- **Ý tưởng chính:** Thiết kế heuristic phân tán dựa trên Learning Automata để chọn tập sensor tối thiểu đảm bảo hàng rào ngẫu nhiên (*stochastic barrier coverage*).

#### 22. Yang & Qiao (2009) — Barrier Information Coverage
- **Tên bài:** *Barrier Information Coverage with Wireless Sensors*
- **Tác giả:** Guanqun Yang, Daji Qiao
- **Hội nghị:** *Proceedings of IEEE INFOCOM 2009*, pp. 918–926 (2009)
- **DOI:** https://doi.org/10.1109/INFCOM.2009.5062002
- **Ý tưởng chính:** Khởi xướng mô hình nhiều sensor hợp tác đóng góp thông tin/cường độ cảm nhận (*collaborative sensing*) trên hàng rào thay cho mô hình đĩa nhị phân độc lập.

#### 23. Wang, Wang, Xu, & Liu (2012) — Energy-Efficient Barrier Coverage với Adjustable Sensing Ranges
- **Tên bài:** *Energy-Efficient Barrier Coverage in WSNs with Adjustable Sensing Ranges*
- **Tác giả:** Changqing Wang, Bang Wang, Han Xu, Wenyu Liu
- **Hội nghị:** *IEEE 75th Vehicular Technology Conference (VTC Spring 2012)* (2012)
- **DOI:** https://doi.org/10.1109/VETECS.2012.6239946
- **Ý tưởng chính:** Đề xuất mô hình đồ thị và thuật toán tối ưu năng lượng cho barrier coverage khi mỗi sensor có thể điều chỉnh bán kính cảm nhận.

---

## 4. Bảng tổng hợp nhanh theo mục đích sử dụng

| # | Paper | Năm | Nhóm | Cơ chế chính | Vai trò gợi ý cho nghiên cứu RDC-MOEA |
|---:|---|---:|---|---|---|
| 1 | Shao et al. (*IEEE TSMC*) | 2026 | Mixed / Sparse CMOEA | Adaptive space switching + constraint-guided operators | Trích dẫn SOTA SCMOP & làm baseline không decoder mạnh nhất |
| 2 | Tian et al. — SparseEA (*IEEE TEVC*) | 2020 | Mixed / Sparse MOEA | Biểu diễn 2 lớp `Mask + Dec` không decoder | Baseline decoder-free sát cấu trúc `(u, r)` |
| 3 | Zhang et al. — SparseEA2 (*CIS*) | 2023 | Mixed / Sparse MOEA | Biến dị nhóm liên kết `Mask` và `Dec` | Baseline decoder-free tốt hơn SparseEA |
| 4 | Dong et al. (*Inf. Sci.*) | 2024 | Mixed-Variable MOEA | Fully connected weight network | Trích dẫn SOTA mixed-variable MOEA |
| 5 | Chen et al. (*SWEVO*) | 2021 | Mixed-Integer CMOEA | Mô hình hóa phụ thuộc biến nhị phân–liên tục | Trích dẫn Related Work về tương quan biến hỗn hợp |
| 6 | Shir & Emmerich (*IEEE TEVC*) | 2024 | Mixed-Integer MOO | So sánh MINLP/MIQP vs. EA | Trích dẫn thảo luận khó khăn của không gian mixed |
| 7 | Blank & Deb — `pymoo` (*IEEE Access*) | 2020 | Mixed-Variable NSGA-II | Mixed operators + CDP (không decoder) | Baseline trực tiếp nhất đối chứng với `RDC-NSGA-II` |
| 8 | Tian et al. — CCMO (*IEEE TEVC*) | 2021 | Generic CMOEA | Coevolution 2 quần thể (constrained + unconstrained) | Baseline CMOEA không decoder rất mạnh & dễ cài |
| 9 | Tian et al. — CMOEA-MS (*IEEE TCYB*) | 2022 | Generic CMOEA | Cân bằng 2 giai đoạn mục tiêu–ràng buộc | Baseline CMOEA không decoder thay thế |
| 10 | Li et al. — C-TAEA (*IEEE TEVC*) | 2019 | Generic CMOEA | Two-Archive (CA + DA) | Baseline CMOEA không decoder cho vùng khả thi hẹp |
| 11 | Fan et al. — PPS (*SWEVO*) | 2019 | Generic CMOEA | Push-and-Pull Search | Baseline CMOEA vượt vùng bất khả thi lớn |
| 12 | Jia et al. (*CAMWA*) | 2009 | WSN Mixed NSGA-II | Đồng mã hóa activation + adjustable radius | Trích dẫn nền tảng WSN không tách decoder |
| 13 | Xu et al. (*JIT*) | 2025 | Probabilistic Barrier Heuristic | PSM + adjustable range + bottleneck cooperative detection | Trích dẫn & cảm hứng baseline heuristic mới nhất |
| 14 | Binh et al. (*LNICST*) | 2024 | Probabilistic Strong Barrier | $k$-strong barrier dưới PSM | Bổ sung Related Work trực tiếp cùng hướng |
| 15 | Si et al. (*IEEE Sensors J.*) | 2020 | Probabilistic Barrier Heuristic | Safe cells + Kuhn–Munkres dưới PSM | Trích dẫn chuẩn về heuristic probabilistic barrier |
| 16 | Dong et al. (*IEEE Access*) | 2020 | Adaptive-Range Heuristic | Điều chỉnh bán kính cục bộ theo khoảng trống | So sánh trực tiếp cơ chế gán bán kính thích nghi |
| 17 | Singh et al. (*ESWA*) | 2021 | Surrogate / ML | Gaussian Process Regression cho $k$-barrier | Thảo luận hướng giảm chi phí đánh giá ràng buộc |
| 18 | Zhang et al. (*JOCO*) | 2018 | 1D Linear DP | Quy hoạch động tối thiểu hóa chi phí trên $[0,L]$ | Cảm hứng thiết kế baseline DP/heuristic 1D |
| 19 | Fan et al. (*ACM TOSN*) | 2014 | Adjustable-Range Barrier | DP & thuật toán xấp xỉ cho bán kính điều chỉnh | Nền tảng lý thuyết về bài toán bán kính điều chỉnh |
| 20 | Chen, Li, & Lai (*IEEE TWC*) | 2013 | Probabilistic Barrier Algo | Shortest-path (global) + local heuristic | Bổ sung Related Work cốt lõi + baseline greedy/graph |
| 21 | Mostafaei (*Comput. Commun.*) | 2015 | Stochastic Barrier Heuristic | Distributed Learning Automata | Trích dẫn nhánh heuristic cho stochastic barrier |
| 22 | Yang & Qiao (*INFOCOM*) | 2009 | Collaborative Barrier | Barrier Information Coverage | Trích dẫn nền tảng aggregate sensing trên hàng rào |
| 23 | Wang et al. (*VTC Spring*) | 2012 | Adjustable-Range Barrier | Graph-based energy minimization | Trích dẫn nền tảng điều chỉnh bán kính |

---

## 5. Đề xuất bộ baseline thực nghiệm gọn & thuyết phục

Nếu mục tiêu là bổ sung thực nghiệm để phản hồi nhận xét reviewer về việc thiếu đối chứng với **"mixed binary–continuous space without decoders"** và **"recent specialized heuristics for probabilistic barrier coverage"**, nên ưu tiên triển khai 3–4 baseline sau trên cùng tập instance $N \in \{100, 150, 200, 250, 300\}$ và cùng ngân sách đánh giá:

1. **Mixed-Variable NSGA-II (CDP, không decoder)** *(theo Blank & Deb 2020; Jia et al. 2009)*:
   - Chromosome trực tiếp $(\mathbf{u}, \mathbf{r}) \in \{0,1\}^N \times [0, R_U^{\max}]^N$.
   - Toán tử: Block/Uniform crossover + Bit-flip cho $\mathbf{u}$; SBX + Polynomial mutation cho $\mathbf{r}$.
   - Xử lý ràng buộc: Constrained Dominance Principle (CDP) với độ vi phạm $CV(\mathbf{u}, \mathbf{r}) = \frac{1}{|B|}\sum_{x \in B}\max(0, \gamma - I(x;\mathbf{u},\mathbf{r}))$.
   - *Giá trị đối chứng:* Cô lập hoàn toàn tác động của `RadiusFormalize` khi giữ nguyên backbone NSGA-II.

2. **Mixed-Variable CCMO** *(Tian et al. 2021)* hoặc **Constrained SparseEA2** *(Zhang et al. 2023)*:
   - Giữ nguyên mã hóa trực tiếp $(\mathbf{u}, \mathbf{r})$ không decoder, nhưng dùng cơ chế xử lý ràng buộc / tìm kiếm nghiệm thưa hiện đại để tránh phản biện rằng "NSGA-II + CDP đơn giản quá yếu trong không gian hỗn hợp".

3. **Specialized Heuristic / Scalarized Baseline cho Probabilistic Barrier Coverage**:
   - **Weighted-Sum Baseline** *(My & Thi 2025 `[31]`)* chạy quét nhiều trọng số $w \in [0, 1]$ (ví dụ 20–30 mức trọng số) để tái tạo mặt biên Pareto và kiểm chứng trực tiếp nhận định rằng weighted-sum bỏ sót nghiệm vùng không lồi.
   - **Greedy / 1D Dynamic-Programming Heuristic** *(lấy cảm hứng từ Chen, Li, & Lai 2013; Zhang et al. 2018; Dong et al. 2020; Xu et al. 2025)*: xây dựng hàng rào từ trái sang phải trên $[0,L]$ theo giới hạn số sensor $k$ hoặc ngưỡng bán kính cực đại, đánh giá trực tiếp chất lượng của decoder greedy `RadiusFormalize` và cho thấy giá trị của tối ưu đa mục tiêu toàn cục.
