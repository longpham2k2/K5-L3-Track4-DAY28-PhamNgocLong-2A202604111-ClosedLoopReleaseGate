"""CP4 · Đếm thành công đúng thống kê (Wilson CI, Quy tắc 3/N, Chạy cặp) và Chẩn đoán nút thắt (Oracle Substitution)."""
from __future__ import annotations

import math
import numpy as np


def rule_of_three_upper_bound(n_runs: int, alpha: float = 0.05) -> float:
    """Cận trên tin cậy (1 - alpha) của xác suất va chạm khi chạy `n_runs` lượt độc lập đều KHÔNG va chạm.

    Công thức chính xác: `p_max = 1 - alpha ** (1 / n_runs)` (xấp xỉ `3 / n_runs` khi alpha = 0.05).
    Ví dụ: `n_runs = 30`, `alpha = 0.05` -> `p_max ≈ 0.0950` (tức vẫn có thể tới ~9,5 % va chạm, không phải 0 %!).
    Ném `ValueError` nếu `n_runs <= 0`.
    """
    if n_runs <= 0:
        raise ValueError("n_runs phải nguyên dương")
    return float(1.0 - alpha ** (1.0 / n_runs))


def wilson_interval(k_success: int, n_total: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson cho tỷ lệ thành công `k_success / n_total`.

    Công thức:
        denom = 1 + z^2 / N
        center = (p_hat + z^2 / (2N)) / denom
        half = (z / denom) * sqrt(p_hat * (1 - p_hat) / N + z^2 / (4 N^2))
    Trả về `(max(0.0, center - half), min(1.0, center + half))`. Ném `ValueError` nếu `n_total <= 0` hoặc `k_success` ngoài `[0, n_total]`.
    """
    if n_total <= 0 or k_success < 0 or k_success > n_total:
        raise ValueError("n_total phải > 0 và 0 <= k_success <= n_total")
    p_hat = k_success / n_total
    denom = 1.0 + (z ** 2) / n_total
    center = (p_hat + (z ** 2) / (2.0 * n_total)) / denom
    half = (z / denom) * math.sqrt(
        p_hat * (1.0 - p_hat) / n_total + (z ** 2) / (4.0 * (n_total ** 2))
    )
    return (float(max(0.0, center - half)), float(min(1.0, center + half)))


def paired_rollout_diff(v1_pass: np.ndarray, v2_pass: np.ndarray) -> dict:
    """Lập bảng đối chiếu 2×2 khi chạy v1 và v2 trên đúng cùng N kịch bản/seed.

    Trả về dict:
        - "n_pairs"          : N
        - "both_pass"        : số cặp cả v1 và v2 đều đạt
        - "v1_only"          : số cặp v1 đạt nhưng v2 trượt (suy giảm!)
        - "v2_only"          : số cặp v1 trượt nhưng v2 đạt (cải thiện!)
        - "both_fail"        : số cặp cả hai cùng trượt
        - "discordant_pairs" : `v1_only + v2_only` (những cặp cần mở log ra xem)
        - "net_gain_rate"    : `(v2_only - v1_only) / N`
    """
    p1 = np.asarray(v1_pass, dtype=bool).ravel()
    p2 = np.asarray(v2_pass, dtype=bool).ravel()
    if p1.shape != p2.shape:
        raise ValueError("v1_pass và v2_pass phải cùng kích thước")
    n_pairs = len(p1)
    both_pass = int(np.sum(p1 & p2))
    v1_only = int(np.sum(p1 & ~p2))
    v2_only = int(np.sum(~p1 & p2))
    both_fail = int(np.sum(~p1 & ~p2))
    discordant_pairs = v1_only + v2_only
    net_gain_rate = float((v2_only - v1_only) / n_pairs) if n_pairs > 0 else 0.0
    return {
        "n_pairs": n_pairs,
        "both_pass": both_pass,
        "v1_only": v1_only,
        "v2_only": v2_only,
        "both_fail": both_fail,
        "discordant_pairs": discordant_pairs,
        "net_gain_rate": net_gain_rate,
    }


def oracle_bottleneck_attribution(base_rate: float, oracle_rates: dict[str, float]) -> dict:
    """Tìm nút thắt cổ chai lớn nhất bằng phép thay thế từng khối bằng đáp án chuẩn (Oracle Substitution).

    Tham số:
        base_rate    : tỷ lệ thành công vòng kín của cấu hình gốc (ví dụ 0.62).
        oracle_rates : dict `{tên_khối: tỷ_lệ_thành_công_khi_riêng_khối_đó_dùng_oracle}`.

    Trả về dict:
        - "gains"          : dict `{tên_khối: oracle_rate - base_rate}` được sắp xếp theo mức tăng GIẢM DẦN.
        - "top_bottleneck" : tên khối có mức tăng lớn nhất (nếu bằng nhau trong 1e-12 thì ưu tiên theo thứ tự chữ cái).
        - "top_gain"       : mức tăng của `top_bottleneck`.
    """
    if not oracle_rates:
        return {"gains": {}, "top_bottleneck": "", "top_gain": 0.0}
    raw_gains = {k: float(v - base_rate) for k, v in oracle_rates.items()}
    max_gain = max(raw_gains.values())
    top_bottleneck = min(k for k, g in raw_gains.items() if abs(max_gain - g) <= 1e-12)
    gains = dict(sorted(raw_gains.items(), key=lambda kv: (-kv[1], kv[0])))
    return {
        "gains": gains,
        "top_bottleneck": top_bottleneck,
        "top_gain": float(raw_gains[top_bottleneck]),
    }


def scene_cluster_bootstrap_ci(
    ep_success: np.ndarray,
    cluster_ids: np.ndarray,
    n_boot: int = 400,
    seed: int = 0,
    alpha: float = 0.05,
) -> tuple[float, float]:
    """Khoảng tin cậy Bootstrap theo cụm cảnh (Scene-Cluster Bootstrap).

    Khi nhiều lượt chạy/khung đến từ cùng một cảnh đường phố (`cluster_id`), chúng không độc lập.
    Quy tắc lấy mẫu lại:
        1. Lấy danh sách các mã cụm duy nhất đã sắp xếp `uniq = np.unique(cluster_ids)` (số cụm C).
        2. Dùng `rng = np.random.default_rng(seed)` lặp `n_boot` lần:
           chọn có hoàn lại C mã cụm (`rng.choice(uniq, size=C, replace=True)`), gom toàn bộ kết quả
           `ep_success` của các cụm được chọn và tính tỷ lệ thành công trung bình của lượt bootstrap đó.
        3. Trả về `(low, high)` là phân vị `100 * (alpha / 2)` và `100 * (1 - alpha / 2)` của `n_boot` tỷ lệ này.
    """
    ep = np.asarray(ep_success, dtype=float).ravel()
    cids = np.asarray(cluster_ids).ravel()
    uniq = np.unique(cids)
    groups = {c: ep[cids == c] for c in uniq}
    rng = np.random.default_rng(seed)
    n_clusters = len(uniq)
    boot_rates = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        chosen = rng.choice(uniq, size=n_clusters, replace=True)
        vals = np.concatenate([groups[c] for c in chosen])
        boot_rates[b] = float(np.mean(vals))
    lo, hi = np.percentile(
        boot_rates,
        [100.0 * (alpha / 2.0), 100.0 * (1.0 - alpha / 2.0)],
    )
    return (float(lo), float(hi))
