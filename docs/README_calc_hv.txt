LUU Y: cac script nam trong metrics/, chay tu thu muc goc cua project.
Du lieu doc tu results/result/, anh xuat ra figures/, bang CSV xuat ra results/summary/.

README - Khac biet giua cac file calc_hv
=========================================

Muc dich chung
--------------
Nhom file calc_hv dung de tinh Hypervolume (HV) tu ket qua chay cac thuat toan
MOEA/D, NSGA-II, NSPSO va weak_decoder. Cac file deu doc du lieu tu thu muc
result/f/... hoac result/pareto/..., chuan hoa gia tri muc tieu, tinh HV bang
pygmo.hypervolume, sau do xuat bieu do hoac bang thong ke.

4 file chinh
------------

1. calc_hv.py
   - Tinh duong hoi tu HV theo tung generation cho mot kich thuoc dataset co
     dinh: dts = 250.
   - Doc 10 sub-dataset 250_0 den 250_9, moi sub-dataset co 10 lan chay.
   - So sanh 4 thuat toan: moead, nsga, nspso, weak_decoder.
   - Chuan hoa moi diem bang z_nad nam o dong dau cua tung file ket qua.
   - Tinh mean va std cua HV theo generation, ve bieu do va luu thanh
     hv_noshared_only_250.png.
   - Phu hop khi chi can xem nhanh ket qua hoi tu HV cho rieng dataset size 250.

2. calc_hv_all.py
   - La ban mo rong cua calc_hv.py cho tat ca dataset size:
     100, 150, 200, 250, 300.
   - Gom tat ca sub-dataset va tat ca lan chay cua moi thuat toan vao mot tap
     lon de tinh duong HV trung binh tong the.
   - Van chuan hoa bang z_nad cua tung file rieng le, tuc la moi file co moc
     chuan hoa rieng.
   - Co xu ly loi doc file, dung np.nan khi generation khong co du lieu, va bo
     qua cac diem nam ngoai reference point [1, 1].
   - Xuat bieu do hv_all.png.
   - Phu hop khi muon xem xu huong HV tong the tren toan bo cac dataset size,
     nhung chua dung chung mot moc tham chieu giua cac thuat toan.

3. calc_hv_stat.py
   - Khong ve duong hoi tu theo generation.
   - Chi tinh HV o generation cuoi cung cua moi file ket qua. Neu file khong du
     10000 generation thi lay pop_size ca the cuoi cung.
   - Tinh thong ke theo tung dataset size va tung thuat toan:
     Mean, Std, Best, Worst.
   - Chuan hoa bang z_nad cua tung file rieng le va bo qua cac diem nam ngoai
     reference point [1, 1].
   - Xuat bang hv_summary_by_dataset.csv.
   - Phu hop khi can bang so lieu cuoi cung de dua vao bao cao, bai viet hoac
     bang so sanh.

4. calc_hv_all_shared.py
   - La ban day du va linh hoat nhat de tinh duong hoi tu HV.
   - Thay vi chuan hoa bang z_nad rieng cua tung file, file nay dung chung moc
     chuan hoa cho tung cap dataset_size/subdataset.
   - Moc chuan hoa chung duoc lay tu Pareto fronts:
     result/pareto/<algorithm>/... neu REFERENCE_SOURCE=pareto, hoac
     result/pareto/approx/... neu REFERENCE_SOURCE=approx.
   - Tinh ideal va nadir chung, sau do chuan hoa theo cong thuc:
     normalized = (front - ideal) / (nadir - ideal).
   - Co the cau hinh bang bien moi truong:
     POP_SIZE, MAX_GENERATION, DATASET_SIZES, NUM_SUBDATASETS, NUM_RUNS,
     RESULT_ROOT, OUTPUT_PATH, CSV_OUTPUT, REFERENCE_SOURCE, REFERENCE_POINT,
     SHOW_PLOT.
   - Ho tro chay headless bang matplotlib Agg neu khong can hien bieu do.
   - Xuat ca anh hv_all_shared.png va file du lieu duong cong
     hv_all_shared_curve.csv.
   - Phu hop nhat khi can so sanh cong bang giua cac thuat toan, vi cac thuat
     toan duoc tinh HV tren cung mot he quy chieu.

Bang so sanh nhanh
------------------

File                  | Pham vi du lieu              | Cach chuan hoa/reference                 | Ket qua xuat ra
----------------------|------------------------------|------------------------------------------|------------------------------
calc_hv.py           | Chi dataset size 250          | z_nad rieng cua tung file, ref [1, 1]    | hv_noshared_only_250.png
calc_hv_all.py       | Tat ca size 100-300           | z_nad rieng cua tung file, ref [1, 1]    | hv_all.png
calc_hv_stat.py      | Tat ca size 100-300           | z_nad rieng cua tung file, ref [1, 1]    | hv_summary_by_dataset.csv
calc_hv_all_shared.py| Tat ca size 100-300           | ideal/nadir chung tu Pareto/approx front | hv_all_shared.png, hv_all_shared_curve.csv

Khac biet chinh
---------------
- calc_hv.py va calc_hv_all.py deu ve duong HV theo generation, nhung
  calc_hv.py chi chay cho dataset size 250, con calc_hv_all.py gom tat ca
  dataset size.
- calc_hv_stat.py khac hai file tren vi no chi lay HV cuoi cung va xuat bang
  thong ke, khong ve duong hoi tu.
- calc_hv_all_shared.py khac biet quan trong nhat o cach chuan hoa: no dung
  chung ideal/nadir cho cac thuat toan tren cung dataset, nen ket qua phu hop
  hon de so sanh cong bang.
- Cac file dung z_nad rieng cua tung file co the tien loi cho viec xem nhanh,
  nhung khi so sanh giua thuat toan thi co nguy co khong cung he quy chieu.
- calc_hv_all_shared.py nen duoc uu tien neu muc tieu la tao bieu do hoac so
  lieu chinh thuc cho bao cao.

Goi y su dung
-------------
- Muon xem nhanh dataset 250: dung calc_hv.py.
- Muon xem bieu do tong hop tren tat ca dataset: dung calc_hv_all.py.
- Muon lay bang Mean/Std/Best/Worst o ket qua cuoi: dung calc_hv_stat.py.
- Muon so sanh cong bang hon giua cac thuat toan: dung calc_hv_all_shared.py.

Ghi chu ve file bo sung
-----------------------
Trong thu muc con co calc_hv_ablation_shared.py. File nay khong nam trong nhom
4 file chinh o tren. No dung cho thi nghiem ablation, chi so sanh nsga voi
weak_decoder/Common-Radius NSGA-II tren cac Pareto front cuoi cung, dung moc
tham chieu chung tu result/pareto/approx va xuat hv_ablation_shared_summary.csv.
