"""Sinh dataset triển khai sensor KHÔNG đồng đều theo Gaussian mixture (GMM).

Chạy từ thư mục gốc:  python3 scripts/generate_gmm.py
Kết quả: dataset/gmm/gmm_<N>_<id>.txt, N = 100, 200, 300, id = 0-9.

Mỗi instance:
  1. Chia barrier [0, L] thành K đoạn bằng nhau, mỗi đoạn có một tâm cụm ~ U(đoạn).
  2. Trọng số các cụm ~ Dirichlet(alpha, ..., alpha).
  3. Mỗi sensor: xác suất BACKGROUND rơi ngẫu nhiên đều trên barrier, còn lại thuộc
     một cụm và có vị trí ~ N(tâm, SIGMA^2).
  4. Làm tròn về số nguyên; bỏ và lấy lại nếu ngoài [1, L-1] hoặc trùng vị trí đã có.

Seed của mỗi instance là (SEED, N, id), nên các instance độc lập và tái lập được.
File đã có thì không bị ghi đè, trừ khi dùng --force.
"""
import argparse
import os

import numpy as np

L = 1000
SIZES = (100, 200, 300)
INSTANCES = 10
K = 5
SIGMA = 40.0
BACKGROUND = 0.2
ALPHA = 5.0
SEED = 2026


def generate(n, index):
    rng = np.random.default_rng([SEED, n, index])
    centers = (np.arange(K) + rng.random(K)) * L / K
    weights = rng.dirichlet([ALPHA] * K)
    positions = set()
    while len(positions) < n:
        if rng.random() < BACKGROUND:
            value = rng.uniform(0, L)
        else:
            value = rng.normal(centers[rng.choice(K, p=weights)], SIGMA)
        value = int(round(value))
        if 1 <= value <= L - 1:
            positions.add(value)
    return sorted(positions)


def main():
    parser = argparse.ArgumentParser(description="Sinh dataset GMM")
    parser.add_argument("--out", default="./dataset/gmm")
    parser.add_argument("--force", action="store_true", help="ghi đè file đã có")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for n in SIZES:
        for index in range(INSTANCES):
            path = os.path.join(args.out, f"gmm_{n}_{index}.txt")
            if os.path.exists(path) and not args.force:
                print("Đã có, bỏ qua:", path)
                continue
            with open(path, "w") as file:
                file.write("".join(f"{x}\n" for x in generate(n, index)))
            print("Đã ghi:", path)


if __name__ == "__main__":
    main()
