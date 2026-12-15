"""ST1 (+5 điểm) · So sánh Frame/Episode Bootstrap và Scene-Cluster Bootstrap trên 60 kịch bản (15 cụm cảnh)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lib import sim  # noqa: E402
from lib.io import load_pack  # noqa: E402
from starter.diagnosis import scene_cluster_bootstrap_ci, wilson_interval  # noqa: E402


def _eval_candidate(S: dict, planner: str, missed_key: str, delay_key: str) -> np.ndarray:
    """Chạy 60 kịch bản và trả về mảng nhị phân thành công (1.0 / 0.0)."""
    n = len(S["v_init"])
    success = np.zeros(n, dtype=float)
    for i in range(n):
        sc = {
            "v_init": float(S["v_init"][i]),
            "t_cut": float(S["t_cut"][i]),
            "gap_cut": float(S["gap_cut"][i]),
            "v_lead": float(S["v_lead"][i]),
            "gap_rear": float(S["gap_rear"][i]),
        }
        ep = sim.run_episode(
            planner,
            sc,
            follower_mode="reactive",
            det_missed=bool(S[missed_key][i]),
            det_detect_delay_s=float(S[delay_key][i]),
        )
        success[i] = 1.0 if ep.get("success", False) else 0.0
    return success


def run_cluster_bootstrap_comparison(data_dir: str | Path = ROOT / "data" / "my_data") -> dict:
    """Nhóm 60 kịch bản thành 15 cụm cảnh và so sánh độ rộng CI 95 %."""
    pk = load_pack(Path(data_dir))
    S = pk.scenarios
    n = len(S["v_init"])

    # Nếu cluster_id có sẵn thì dùng, đồng thời bảo đảm nhóm thành 15 cụm (4 kịch bản/cụm)
    raw_clusters = np.asarray(S["cluster_id"]).ravel()
    if len(np.unique(raw_clusters)) == 15:
        cluster_ids_15 = raw_clusters
    else:
        order = np.argsort(S["gap_cut"], kind="mergesort")
        cluster_ids_15 = np.empty(n, dtype=int)
        for rank_idx, orig_idx in enumerate(order):
            cluster_ids_15[orig_idx] = rank_idx // 4

    episode_ids = np.arange(n)

    configs = [
        ("v1", "SafeRule", "v1_missed", "v1_delay"),
        ("v2_monolith", "PercMLP", "v2_missed", "v2_delay"),
        ("v2_staged_patch", "PercMLP_plus", "v2_patched_missed", "v2_patched_delay"),
    ]

    report: dict[str, dict] = {}
    for name, planner, missed_k, delay_k in configs:
        ep_success = _eval_candidate(S, planner, missed_k, delay_k)
        k_ok = int(np.sum(ep_success))
        w_lo, w_hi = wilson_interval(k_ok, n, z=1.96)
        ep_lo, ep_hi = scene_cluster_bootstrap_ci(ep_success, episode_ids, n_boot=1000, seed=0)
        cl_lo, cl_hi = scene_cluster_bootstrap_ci(ep_success, cluster_ids_15, n_boot=1000, seed=0)
        report[name] = {
            "n_episodes": n,
            "n_clusters": int(len(np.unique(cluster_ids_15))),
            "success_rate": float(np.mean(ep_success)),
            "wilson_95": [round(w_lo, 6), round(w_hi, 6)],
            "wilson_width": round(w_hi - w_lo, 6),
            "episode_bootstrap_95": [round(ep_lo, 6), round(ep_hi, 6)],
            "episode_bootstrap_width": round(ep_hi - ep_lo, 6),
            "cluster_bootstrap_95": [round(cl_lo, 6), round(cl_hi, 6)],
            "cluster_bootstrap_width": round(cl_hi - cl_lo, 6),
            "width_ratio_cluster_over_episode": round(
                (cl_hi - cl_lo) / max(ep_hi - ep_lo, 1e-12), 4
            ),
        }
    return report


if __name__ == "__main__":
    out = run_cluster_bootstrap_comparison()
    out_path = ROOT / "results" / "st1_cluster_bootstrap.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))
