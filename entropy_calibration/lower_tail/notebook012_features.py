"""Notebook 012 feature definitions, reused for each synchronization letter.

Source: notebooks/paper_results012.ipynb, cell 7. The two features requiring
the separate historical scalar entropy_rate are deliberately omitted.
Zeros are observed failed/zero estimates, not missing cutoff invocations.
"""
import numpy as np
N_RATES = 41

def runs(mask):
    z = np.r_[False, mask, False].astype(int)
    edges = np.diff(z)
    return np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)

def summaries(x):
    mean = float(np.mean(x))
    std = float(np.std(x))
    med = float(np.median(x))
    standardized = (x - mean) / std if std > 0 else np.zeros_like(x)
    return {
        "mean": mean, "std": std, "median": med,
        "mad": float(np.median(np.abs(x - med))),
        "min": float(np.min(x)), "max": float(np.max(x)),
        "skew": float(np.mean(standardized ** 3)),
        "excess_kurtosis": float(np.mean(standardized ** 4) - 3) if std > 0 else 0.,
    }

def corr(x, y):
    sx, sy = np.std(x), np.std(y)
    return float(np.mean((x - x.mean()) * (y - y.mean())) / (sx * sy)) if sx > 0 and sy > 0 else 0.

def entropy_of_weights(w):
    w = np.asarray(w, dtype=float)
    s = w.sum()
    if s <= 0 or len(w) <= 1:
        return 0.
    p = w[w > 0] / s
    return float(-np.sum(p * np.log(p)) / np.log(len(w)))

def build_features(entropy, a):
    a = np.asarray(a, dtype=float)
    nz = a[a != 0]
    z = a == 0
    mask = ~z
    d = np.diff(a)
    zr = runs(z)
    nr = runs(mask)
    med = float(np.median(nz))
    scale = max(abs(med), 1e-12)
    centered = a - a.mean()
    spectrum = np.abs(np.fft.rfft(centered))[1:] ** 2
    qlevels = [0.05, 0.10, 0.25, 0.75, 0.90, 0.95]
    f = {}
    f["base"] = {
        "entropy_rate": float(entropy),
        **{f"rates_{i}": float(v) for i, v in enumerate(a)},
        "nz_entropy_rate": med,
        "nzmean": float(mask.mean()),
        "nzstd": float(mask.astype(float).std(ddof=1)),
        "nzero": int(z.sum()),
    }
    f["distribution"] = {
        **{"all_" + k: v for k, v in summaries(a).items()},
        **{"nonzero_" + k: v for k, v in summaries(nz).items()},
        **{f"all_q{int(q*100):02d}": float(np.quantile(a, q)) for q in qlevels},
        **{f"nonzero_q{int(q*100):02d}": float(np.quantile(nz, q)) for q in qlevels},
        "all_iqr": float(np.quantile(a, .75) - np.quantile(a, .25)),
        "nonzero_iqr": float(np.quantile(nz, .75) - np.quantile(nz, .25)),
    }
    zero_idx = np.flatnonzero(z)
    f["sparsity"] = {
        "zero_runs": len(zr), "nonzero_runs": len(nr),
        "longest_zero_run": int(zr.max()) if len(zr) else 0,
        "mean_zero_run": float(zr.mean()) if len(zr) else 0.,
        "std_zero_run": float(zr.std()) if len(zr) else 0.,
        "longest_nonzero_run": int(nr.max()) if len(nr) else 0,
        "first_zero_position": int(zero_idx[0]) if len(zero_idx) else N_RATES,
        "last_zero_position": int(zero_idx[-1]) if len(zero_idx) else N_RATES,
        "zero_position_mean": float(zero_idx.mean()) if len(zero_idx) else N_RATES,
        "zero_position_std": float(zero_idx.std()) if len(zero_idx) else 0.,
        "zero_transitions": int(np.sum(z[:-1] != z[1:])),
        **{f"block_{i}_zero_fraction": float(b.mean()) for i, b in enumerate(np.array_split(z, 5))},
    }
    f["local"] = {
        "diff_mean": float(d.mean()), "diff_std": float(d.std()),
        "diff_abs_mean": float(np.abs(d).mean()),
        "total_variation": float(np.abs(d).sum()),
        "diff_abs_max": float(np.abs(d).max()),
        "second_diff_abs_mean": float(np.abs(np.diff(d)).mean()),
        "adjacent_corr": corr(a[:-1], a[1:]),
        "lag2_corr": corr(a[:-2], a[2:]),
        "lag4_corr": corr(a[:-4], a[4:]),
        "nonzero_adjacent_corr": corr(nz[:-1], nz[1:]) if len(nz) > 1 else 0.,
        "slope": float(np.dot(np.arange(N_RATES) - (N_RATES-1)/2, centered) /
                       np.sum((np.arange(N_RATES) - (N_RATES-1)/2)**2)),
        **{f"block_{i}_mean": float(b.mean()) for i, b in enumerate(np.array_split(a, 5))},
        **{f"block_{i}_std": float(b.std()) for i, b in enumerate(np.array_split(a, 5))},
    }
    f["global"] = {
        "l1_norm": float(np.linalg.norm(a, 1)),
        "l2_norm": float(np.linalg.norm(a)),
        "linf_norm": float(np.linalg.norm(a, np.inf)),
        "rate_weight_entropy": entropy_of_weights(np.abs(a)),
        "spectral_entropy": entropy_of_weights(spectrum),
        "spectral_low_fraction": float(spectrum[:4].sum() / spectrum.sum()) if spectrum.sum() > 0 else 0.,
        "spectral_peak_fraction": float(spectrum.max() / spectrum.sum()) if spectrum.sum() > 0 else 0.,
        "spectral_centroid": float(np.dot(np.arange(1, len(spectrum)+1), spectrum) / spectrum.sum()) if spectrum.sum() > 0 else 0.,
        "energy_concentration": float(np.max(a*a) / np.sum(a*a)),
    }
    f["relative"] = {
        "relative_all_std": float(a.std() / scale),
        "relative_nonzero_std": float(nz.std() / scale),
        "relative_nonzero_mad": float(np.median(np.abs(nz - med)) / scale),
        "relative_range": float(np.ptp(nz) / scale),
        "relative_mean_median_gap": float((nz.mean() - med) / scale),
        "relative_entropy_median_gap": float((entropy - med) / scale),
        "relative_diff_abs_mean": float(np.abs(d).mean() / scale),
        "fraction_below_half_median": float(np.mean(a < .5 * med)),
        "fraction_above_1p5_median": float(np.mean(a > 1.5 * med)),
        **{f"relative_rate_{i}": float(v / scale) for i, v in enumerate(a)},
    }
    return f


def _flatten(a):
    med=float(np.median(a[a>0]))
    return {k:v for family in build_features(med,a).values() for k,v in family.items()
            if k not in ("entropy_rate","relative_entropy_median_gap")}

# Derive canonical columns from a finite nonzero example, never from training data.
NOTEBOOK_NAMES=tuple(_flatten(np.linspace(.5,1.5,N_RATES)))
assert len(NOTEBOOK_NAMES)==170

def profile_features(raw):
    """170 earlier features plus explicit absent-cutoff indicators.

    The historical formula assumes a finite vector. For incomplete invocation
    profiles, keep exact notebook features missing rather than fabricate zeros;
    still expose actual zero counts and absence separately. Complete shared
    profiles use the unmodified formulas.
    """
    a=np.asarray(raw,dtype=float)
    if a.shape!=(N_RATES,):raise ValueError("expected 41 cutoffs")
    observed=np.isfinite(a)
    if np.any(observed & (a<0)):raise ValueError("negative rate")
    absent=~observed
    z=observed & (a==0)
    if observed.all() and np.any(a>0):
        features=_flatten(a)
    else:
        features={k:np.nan for k in NOTEBOOK_NAMES}
        features["nzero"]=int(z.sum())
    return {**features,"absent_count":int(absent.sum()),
            "observed_zero_fraction":float(z.sum()/observed.sum()) if observed.any() else np.nan,
            **{f"absent_m{i:02}":int(v) for i,v in enumerate(absent)}}
