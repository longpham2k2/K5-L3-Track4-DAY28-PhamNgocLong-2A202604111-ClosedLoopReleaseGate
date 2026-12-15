"""ST2 (+5 điểm) · Săn biên va chạm hiếm của PercMLP_plus bằng Cross-Entropy Method (CEM) vs Monte Carlo."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lib import sim  # noqa: E402
from starter.scenarios import min_ttc  # noqa: E402


def _eval_sample(v_init: float, gap_cut: float, extra_delay_s: float) -> dict:
    """Chạy 1 lượt mô phỏng cho PercMLP_plus và đo mức độ nguy hiểm."""
    sc = {
        "v_init": float(v_init),
        "t_cut": 2.0,
        "gap_cut": float(gap_cut),
        "v_lead": 0.05,
        "gap_rear": 2.6,
    }
    ep = sim.run_episode(
        "PercMLP_plus",
        sc,
        follower_mode="reactive",
        extra_delay_s=float(extra_delay_s),
    )
    ttc_min = min_ttc(
        np.asarray(ep.get("gaps", []), dtype=float),
        np.asarray(ep.get("v_egos", []), dtype=float),
        np.asarray(ep.get("v_leads", []), dtype=float),
    )
    collided = bool(ep.get("collided", False))
    hazardous = collided or (ttc_min < 0.4)
    # Điểm nguy hiểm càng cao càng nguy hiểm: ưu tiên va chạm, sau đó TTC càng nhỏ
    risk = (10.0 if collided else 0.0) + max(0.0, 2.0 - min(ttc_min, 2.0))
    return {
        "v_init": round(float(v_init), 4),
        "gap_cut": round(float(gap_cut), 4),
        "extra_delay_s": round(float(extra_delay_s), 4),
        "collided": collided,
        "min_ttc_s": round(float(ttc_min), 4) if np.isfinite(ttc_min) else float("inf"),
        "hazardous": hazardous,
        "risk": float(risk),
    }


def _monte_carlo_hunt(bounds: np.ndarray, budget: int = 120, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    samples = []
    for _ in range(budget):
        x = rng.uniform(bounds[:, 0], bounds[:, 1])
        samples.append(_eval_sample(x[0], x[1], x[2]))
    haz = [s for s in samples if s["hazardous"]]
    crashes = [s for s in samples if s["collided"]]
    worst = max(samples, key=lambda s: s["risk"])
    return {
        "budget": budget,
        "n_hazardous": len(haz),
        "n_collisions": len(crashes),
        "hazard_rate": round(len(haz) / budget, 4),
        "worst_case": worst,
    }


def _cem_hunt(
    bounds: np.ndarray,
    n_iters: int = 6,
    pop_size: int = 20,
    elite_frac: float = 0.25,
    seed: int = 0,
) -> dict:
    rng = np.random.default_rng(seed)
    mu = 0.5 * (bounds[:, 0] + bounds[:, 1])
    sigma = 0.35 * (bounds[:, 1] - bounds[:, 0])
    n_elite = max(2, int(round(pop_size * elite_frac)))

    all_samples = []
    per_iter_haz = []
    for _ in range(n_iters):
        iter_samples = []
        for _ in range(pop_size):
            x = np.clip(rng.normal(mu, sigma), bounds[:, 0], bounds[:, 1])
            res = _eval_sample(x[0], x[1], x[2])
            iter_samples.append(res)
            all_samples.append(res)
        iter_samples.sort(key=lambda s: s["risk"], reverse=True)
        elites = np.array(
            [[e["v_init"], e["gap_cut"], e["extra_delay_s"]] for e in iter_samples[:n_elite]],
            dtype=float,
        )
        mu = np.mean(elites, axis=0)
        sigma = np.maximum(np.std(elites, axis=0), 0.05 * (bounds[:, 1] - bounds[:, 0]))
        per_iter_haz.append(sum(1 for s in iter_samples if s["hazardous"]))

    haz = [s for s in all_samples if s["hazardous"]]
    crashes = [s for s in all_samples if s["collided"]]
    worst = max(all_samples, key=lambda s: s["risk"])
    return {
        "budget": n_iters * pop_size,
        "n_hazardous": len(haz),
        "n_collisions": len(crashes),
        "hazard_rate": round(len(haz) / len(all_samples), 4),
        "per_iter_hazardous": per_iter_haz,
        "final_mu": [round(float(v), 4) for v in mu],
        "worst_case": worst,
    }


def run_cem_comparison() -> dict:
    # Dải 1: extra_delay_s nhỏ (0.0 .. 0.20 s)
    bounds_small = np.array([[1.2, 2.3], [0.8, 3.0], [0.0, 0.20]], dtype=float)
    # Dải 2: extra_delay_s mở rộng (0.0 .. 0.80 s)
    bounds_wide = np.array([[1.2, 2.3], [0.8, 3.0], [0.0, 0.80]], dtype=float)

    return {
        "small_delay_0_to_0.2s": {
            "monte_carlo": _monte_carlo_hunt(bounds_small, budget=120, seed=42),
            "cem": _cem_hunt(bounds_small, n_iters=6, pop_size=20, seed=42),
        },
        "wide_delay_0_to_0.8s": {
            "monte_carlo": _monte_carlo_hunt(bounds_wide, budget=120, seed=42),
            "cem": _cem_hunt(bounds_wide, n_iters=6, pop_size=20, seed=42),
        },
    }


if __name__ == "__main__":
    out = run_cem_comparison()
    out_path = ROOT / "results" / "st2_cem_hunter.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))
