"""Fixed operating point for machine-generated class (label 1)."""
from __future__ import annotations

import math

import numpy as np

TARGET_SPECIFICITY = 0.99
COMPARATOR = "score > threshold"
SPLIT_SEED = 42
N_SPLITS = 5
CALIBRATION_FOLD = 1  # First fold of the manuscript's seed-42 grouped CV.


def calibration_split(y, groups):
    """Preselected, group-disjoint calibration fold; never pick by performance."""
    from sklearn.model_selection import StratifiedGroupKFold
    y = np.asarray(y)
    groups = np.asarray(groups)
    cv = StratifiedGroupKFold(n_splits=N_SPLITS, shuffle=True, random_state=SPLIT_SEED)
    train, cal = next(cv.split(np.zeros(len(y)), y, groups))
    if (set(groups[train]) & set(groups[cal]) or len(set(y[train])) != 2
            or len(set(y[cal])) != 2):
        raise ValueError("Invalid group-disjoint calibration split")
    return train, cal


def calibrate_99sp(scores, labels):
    """Lowest observed human cutoff allowing <= floor(n_human / 100) FPs.

    Scores equal to the cutoff are classified human; this handles tied
    scores conservatively and ensures >=99% empirical calibration specificity.
    The cutoff is selected from the human scores alone, never AI outcomes.
    """
    scores = np.asarray(scores, dtype=float)
    labels = np.asarray(labels)
    if (scores.ndim != 1 or labels.shape != scores.shape or not len(scores)
            or not np.isfinite(scores).all() or np.any((scores < 0) | (scores > 1))
            or set(labels) != {0, 1}):
        raise ValueError("Expected finite binary-class scores in [0,1]")
    human = np.sort(scores[labels == 0])
    ai = scores[labels == 1]
    n_human = len(human)
    if n_human < 100:
        raise ValueError("99% specificity calibration requires at least 100 human documents")
    max_fp = n_human // 100
    threshold = float(human[n_human - max_fp - 1])
    fp = int(np.sum(human > threshold))
    tp = int(np.sum(ai > threshold))
    return dict(
        target_specificity=TARGET_SPECIFICITY,
        threshold=threshold,
        comparator=COMPARATOR,
        n_human=n_human, n_ai=len(ai),
        false_positives=fp, true_positives=tp,
        specificity=(n_human - fp) / n_human,
        sensitivity=tp / len(ai),
        split_seed=SPLIT_SEED, n_splits=N_SPLITS, fold=CALIBRATION_FOLD,
        scope="group-disjoint calibration fold (empirical operating point)",
    )


def validate_calibration(cal):
    """Reject invalid operating points instead of silently making a decision."""
    try:
        n_h, n_a = cal["n_human"], cal["n_ai"]
        fp, tp = cal["false_positives"], cal["true_positives"]
        threshold = cal["threshold"]
        if not all(type(v) is int for v in (n_h, n_a, fp, tp)):
            raise ValueError
        if (n_h < 100 or n_a < 1 or not 0 <= fp <= n_h // 100 or not 0 <= tp <= n_a
                or not isinstance(threshold, (int, float))
                or not math.isfinite(threshold) or not 0 <= threshold <= 1
                or cal["comparator"] != COMPARATOR
                or cal["target_specificity"] != TARGET_SPECIFICITY
                or cal["split_seed"] != SPLIT_SEED or cal["n_splits"] != N_SPLITS
                or cal["fold"] != CALIBRATION_FOLD
                or not math.isclose(cal["specificity"], (n_h - fp) / n_h, abs_tol=1e-12)
                or not math.isclose(cal["sensitivity"], tp / n_a, abs_tol=1e-12)):
            raise ValueError
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("Invalid 99% specificity calibration metadata") from exc
    return cal


def predict_class(score, cal):
    """Apply the frozen threshold to the same fitted classifier's score."""
    if not math.isfinite(score) or not 0 <= score <= 1:
        raise ValueError("Invalid classifier score")
    return "AI-generated" if score > cal["threshold"] else "Human"
