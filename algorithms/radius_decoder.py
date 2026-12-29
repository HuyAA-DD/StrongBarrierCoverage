"""Decoder RadiusFormalize dùng chung cho RDC-NSGA-II, RDC-MOEA/D và RDC-NSPSO.

Mô hình cảm nhận (Mục 3 của paper), với d là khoảng cách tới sensor:
    d <= (k-1)R         : cường độ 1 (vùng chắc chắn)
    (k-1)R < d <= kR    : exp(-beta * (d - (k-1)R))
    d > kR              : 0   (tín hiệu bị CẮT, không giảm dần tiếp)
"""
import math

BARRIER_LENGTH = 1000
R_U_MAX = 500
CV_TOL = 1e-9  # sai số số học cho phép của I(x) >= gamma


def endpoint_ok(distance, radius, k, beta, gamma):
    """Một sensor đứng riêng có phủ được điểm cách nó `distance` không."""
    tail = distance - (k - 1) * radius
    return tail <= 0 or (tail <= radius and math.exp(-beta * tail) >= gamma)


def pair_ok(distance, r1, r2, k, beta, gamma):
    """Hai sensor cách nhau `distance` có phủ kín khoảng giữa chúng không.

    gap là khoảng cách giữa hai mép vùng chắc chắn. Đuôi suy giảm của mỗi sensor
    dài đúng bằng bán kính của nó, nên khi hai đuôi chạm nhau chỉ cần kiểm tra:
      1. điểm giữa khe, nơi tổng hai tín hiệu thấp nhất;
      2. ngay sau chỗ sensor 1 hết tầm, chỉ còn sensor 2;
      3. ngay trước chỗ sensor 2 bắt đầu có tín hiệu, chỉ còn sensor 1.
    """
    gap = distance - (k - 1) * (r1 + r2)
    if gap <= 0:
        return True
    if r1 + r2 < gap:  # hai đuôi không chạm nhau: có đoạn không ai với tới
        return False
    return (
        2 * math.exp(-beta * gap / 2) >= gamma
        and (r1 >= gap or math.exp(-beta * (gap - r1)) >= gamma)
        and (r2 >= gap or math.exp(-beta * (gap - r2)) >= gamma)
    )


def _piece_violation(p, q, h, beta, gamma):
    """Xét I(s) = p*exp(-beta*s) + q*exp(-beta*(h-s)) trên đoạn s in [0, h].

    Trả về (min I, tích phân của max(0, gamma - I)), đều ở dạng công thức đóng.
    I lồi nên {I < gamma} là một khoảng duy nhất.
    """
    decay = math.exp(-beta * h)
    left = p + q * decay
    right = p * decay + q
    lowest = min(left, right)
    if p > 0.0 and q > 0.0:
        s_min = 0.5 * h + math.log(p / q) / (2.0 * beta)
        if 0.0 < s_min < h:  # valley point nằm trong đoạn
            lowest = 2.0 * math.sqrt(p * q) * math.exp(-0.5 * beta * h)
    if lowest >= gamma - CV_TOL:
        return lowest, 0.0

    root = math.sqrt(max(0.0, gamma * gamma - 4.0 * p * q * decay))
    s1, s2 = 0.0, h
    if left > gamma:
        s1 = min(h, max(0.0, math.log(2.0 * p / (gamma + root)) / beta))
    if right > gamma:
        s2 = max(0.0, min(h, h - math.log(2.0 * q / (gamma + root)) / beta))
    if s2 <= s1:
        return lowest, 0.0
    area = (
        gamma * (s2 - s1)
        - p / beta * (math.exp(-beta * s1) - math.exp(-beta * s2))
        - q / beta * (math.exp(-beta * (h - s2)) - math.exp(-beta * (h - s1)))
    )
    return lowest, max(area, 0.0)


def coverage_violation(xs, radii, k, beta, gamma, length=BARRIER_LENGTH):
    """Kiểm tra I(x) >= gamma trên TOÀN BỘ [0, length], không lấy mẫu lưới.

    I(x) chỉ đổi dạng tại các biên vùng chắc chắn x_i ± (k-1)R_i và biên vùng
    cảm nhận x_i ± k*R_i. Giữa hai biên liên tiếp, I là tổng của một hàm mũ giảm
    và một hàm mũ tăng, nên tính được cực tiểu và tích phân vi phạm chính xác.

    Trả về (cv, min_I). cv = 1/(gamma*length) * ∫ max(0, gamma - I(x)) dx,
    thuộc [0, 1]; cv == 0 nghĩa là khả thi. Các đoạn nằm trong vùng chắc chắn có
    I >= 1 >= gamma nên được bỏ qua; min_I được chặn trên bởi 1.
    """
    c = k - 1.0
    # Khe hở giữa các vùng chắc chắn.
    zones = sorted((x - c * r, x + c * r) for x, r in zip(xs, radii) if r > 0.0)
    gaps, reach = [], 0.0
    for lo, hi in zones:
        if lo > reach:
            if reach >= length:
                break
            gaps.append((reach, min(lo, length)))
        if hi > reach:
            reach = hi
    if reach < length:
        gaps.append((reach, length))
    if not gaps:
        return 0.0, 1.0

    # Vùng suy giảm: bên phải sensor (I giảm theo x) và bên trái (I tăng theo x).
    falling = sorted((x + c * r, x + k * r) for x, r in zip(xs, radii) if r > 0.0)
    rising = sorted((x - k * r, x - c * r) for x, r in zip(xs, radii) if r > 0.0)

    area, lowest = 0.0, 1.0
    for a, b in gaps:
        # Trong khe không có biên vùng chắc chắn nào, chỉ có biên cảm nhận.
        fall = [z for z in falling if z[0] <= a and z[1] > a]
        rise = [z for z in rising if z[1] >= b and z[0] < b]
        cuts = {a, b}
        cuts.update(end for _, end in fall if end < b)
        cuts.update(start for start, _ in rise if start > a)
        cuts = sorted(cuts)
        for t0, t1 in zip(cuts, cuts[1:]):
            p = sum(math.exp(-beta * (t0 - s)) for s, e in fall if e >= t1)
            q = sum(math.exp(-beta * (e - t1)) for s, e in rise if s <= t0)
            low, part = _piece_violation(p, q, t1 - t0, beta, gamma)
            lowest = min(lowest, low)
            area += part
    return area / (gamma * length), lowest


class RadiusDecoder:
    """Gán bán kính nguyên cho các sensor đang bật, đi từ trái sang phải."""

    def __init__(self, x_corr, k, beta, gamma, r_max=R_U_MAX, length=BARRIER_LENGTH):
        self.x = [int(v) for v in x_corr]
        self.k, self.beta, self.gamma = k, beta, gamma
        self.r_max, self.length = r_max, length
        # Khe lớn nhất mà điểm giữa còn đạt gamma: 2*exp(-beta*gap/2) = gamma.
        self.max_gap = 2 * math.log(2 / gamma) / beta

    def _outermost(self, distance):
        """(bán kính nhỏ nhất phủ tới biên, thành công?)."""
        start = max(1, math.floor((distance - self.max_gap) / (self.k - 1)))
        for r in range(start, self.r_max + 1):
            if endpoint_ok(distance, r, self.k, self.beta, self.gamma):
                return r, True
        return self.r_max, False

    def _next_sensor(self, r1, x1, x2):
        """(bán kính của sensor tại x2, thành công?).

        (0, True)      : sensor trước đã phủ chắc chắn tới x2.
        (r_max, False) : không bán kính nào <= r_max phủ kín khoảng giữa.
        """
        need = x2 - x1 - (self.k - 1) * r1
        if need <= 0:
            return 0, True
        start = max(1, math.floor((need - self.max_gap) / (self.k - 1)))
        for r2 in range(start, self.r_max + 1):
            if pair_ok(x2 - x1, r1, r2, self.k, self.beta, self.gamma):
                return r2, True
        return self.r_max, False

    def decode(self, gene):
        """Trả về (bán kính của mọi sensor, cv). cv == 0 nghĩa là khả thi."""
        radii = [0] * len(self.x)
        active = [i for i, bit in enumerate(gene) if bit]
        if not active:
            return radii, 1.0

        prev = active[0]
        radii[prev], ok = self._outermost(self.x[prev])
        for i in active[1:]:
            r, found = self._next_sensor(radii[prev], self.x[prev], self.x[i])
            ok = ok and found
            if r > 0:
                radii[i] = r
                prev = i

        last = active[-1]
        r, found = self._outermost(self.length - self.x[last])
        ok = ok and found
        radii[last] = max(radii[last], r)

        if ok:
            return radii, 0.0
        cv, _ = coverage_violation(
            self.x, radii, self.k, self.beta, self.gamma, self.length
        )
        return radii, cv


def constrained_dominates(f1a, f2a, cva, f1b, f2b, cvb):
    """Constrained domination (Deb, 2002): a có trội hơn b không."""
    if cva > 0 or cvb > 0:
        return cva < cvb
    return f1a <= f1b and f2a <= f2b and (f1a < f1b or f2a < f2b)
