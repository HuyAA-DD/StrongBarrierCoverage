"""Đường dẫn file dataset theo tên instance.

100_0      -> ./dataset/uniform/100_0.txt    (triển khai đồng đều)
gmm_100_0  -> ./dataset/gmm/gmm_100_0.txt    (Gaussian mixture)

Tên instance vẫn là tham số dòng lệnh và nằm trong tên file kết quả, nên kết quả
của hai bộ không ghi đè lên nhau.
"""


def dataset_path(name):
    folder = "gmm" if name.startswith("gmm_") else "uniform"
    return f"./dataset/{folder}/{name}.txt"
