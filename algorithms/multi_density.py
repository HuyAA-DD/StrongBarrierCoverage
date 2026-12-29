"""Khởi tạo nhiều mật độ, dùng chung cho moead_exp.py và common_decoder.py (--init multi).

Cùng cách với kỹ thuật `init` của optimzed-nsga/optimized_nsga1.py: cá thể thứ i bật
mỗi sensor với xác suất p_i, cách đều theo thang log từ min_active/N đến 0.5.
"""
import random

import numpy as np

MIN_ACTIVE = 3.0  # số sensor bật kỳ vọng của cá thể thưa nhất


def multi_density_genes(size, num_sensor, min_active=MIN_ACTIVE):
    """Trả về `size` gene khác rỗng, xếp từ thưa đến dày."""
    low = min(0.5, min_active / num_sensor)
    genes = []
    for p in np.geomspace(low, 0.5, size).tolist():
        gene = [int(random.random() < p) for _ in range(num_sensor)]
        while not any(gene):
            gene = [int(random.random() < p) for _ in range(num_sensor)]
        genes.append(gene)
    return genes
