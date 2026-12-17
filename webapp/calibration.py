"""Fixed operating point for machine-generated class (label 1)."""
from __future__ import annotations

import math

import numpy as np

TARGET_SPECIFICITY = 0.99  # Frozen reference calibration, not the serving cutoff.
DECISION_THRESHOLD = 0.30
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


def build_score_tails(scores, labels, groups):
    """Inclusive PPV/NPV tails from scores of the *frozen* model on its held-out fold.

    Each row is [score, total, human, sum(group_count ** 2)]. The last field
    supports a Wilson interval using the effective number of document groups,
    conservatively treating within-group documents as perfectly correlated.
    """
    scores = np.asarray(scores, dtype=float)
    labels = np.asarray(labels)
    groups = np.asarray(groups)
    if (scores.ndim != 1 or scores.shape != labels.shape or scores.shape != groups.shape
            or not np.isfinite(scores).all() or np.any((scores < 0) | (scores > 1))
            or set(labels.tolist()) != {0, 1}):
        raise ValueError("Invalid held-out score calibration inputs")
    ordered = np.argsort(scores, kind="stable")
    def rows(indices):
        result, group_counts = [], {}
        n = human = sum_squared = 0
        for i in indices:
            score = float(scores[i])
            group = groups[i]
            previous = group_counts.get(group, 0)
            group_counts[group] = previous + 1
            n += 1
            human += int(labels[i] == 0)
            sum_squared += 2 * previous + 1
            row = [score, n, human, sum_squared]
            if result and result[-1][0] == score:
                result[-1] = row
            else:
                result.append(row)
        return result
    return {"version": 1, "lower": rows(ordered), "upper": rows(ordered[::-1])[::-1]}


def validate_score_tails(tails, cal):
    """Check schema, matching cutoffs and matching class totals before serving."""
    try:
        if tails["version"] != 1 or cal is None:
            raise ValueError
        lower, upper = tails["lower"], tails["upper"]
        total = cal["n_human"] + cal["n_ai"]
        if not lower or len(lower) != len(upper) or len(lower) > total:
            raise ValueError
        for rows in (lower, upper):
            previous = -1.0
            for score, n, human, squares in rows:
                if (not isinstance(score, (int, float)) or not math.isfinite(score)
                        or not previous < score <= 1 or score < 0
                        or not all(type(x) is int for x in (n, human, squares))
                        or not 1 <= n <= total or not 0 <= human <= n
                        or not n <= squares <= n * n):
                    raise ValueError
                previous = score
        if [r[0] for r in lower] != [r[0] for r in upper]:
            raise ValueError
        if lower[-1][1:3] != [total, cal["n_human"]] or upper[0][1:3] != lower[-1][1:3]:
            raise ValueError
        previous_n = previous_h = previous_sq = 0
        for i, (_, n, human, squares) in enumerate(lower):
            if not (n > previous_n and 0 <= human - previous_h <= n - previous_n
                    and squares > previous_sq):
                raise ValueError
            if upper[i][1:3] != [total - previous_n, cal["n_human"] - previous_h]:
                raise ValueError
            previous_n, previous_h, previous_sq = n, human, squares
        at_cutoff = [x for x in lower if x[0] <= cal["threshold"]]
        if not at_cutoff:
            raise ValueError
        _, n, human, _ = at_cutoff[-1]
        if human != cal["n_human"] - cal["false_positives"] or n - human != cal["n_ai"] - cal["true_positives"]:
            raise ValueError
    except (KeyError, TypeError, ValueError, IndexError) as exc:
        raise ValueError("Invalid score-specific calibration metadata") from exc
    return tails


def score_predictive_value(score, decision, tails):
    """Predictive value at this cutoff; no extrapolation outside an observed tail."""
    from bisect import bisect_left, bisect_right
    if tails is None or decision not in {"Human", "AI-generated"} or not 0 <= score <= 1:
        return None
    is_ai = decision == "AI-generated"
    rows = tails["upper" if is_ai else "lower"]
    levels = [r[0] for r in rows]
    index = bisect_left(levels, score) if is_ai else bisect_right(levels, score) - 1
    if not 0 <= index < len(rows):
        return None
    return dict(_tail_predictive_value(rows[index], is_ai,
                                       "at_or_above" if is_ai else "at_or_below"), score=score)


def _tail_predictive_value(row, is_ai, tail):
    if row is None:
        return None
    _, n, human, sum_squared = row
    p = (n - human if is_ai else human) / n
    effective_n = n * n / sum_squared
    z = 1.959963984540054
    denominator = 1 + z * z / effective_n
    center = (p + z * z / (2 * effective_n)) / denominator
    half = z * math.sqrt(p * (1 - p) / effective_n + z * z / (4 * effective_n**2)) / denominator
    return dict(value=p, lower=min(p, max(0.0, center - half)), upper=max(p, min(1.0, center + half)),
                confidence_level=.95, interval_method="group_adjusted_wilson",
                tail=tail,
                reference="held_out_calibration_cohort")


def decision_operating_point(cal, tails):
    """Serving rule and held-out performance at 0.30; never copy stale metrics."""
    from bisect import bisect_right
    point = dict(threshold=DECISION_THRESHOLD, comparator=COMPARATOR,
                 specificity=None, sensitivity=None, ppv=None, npv=None,
                 scope="group-disjoint calibration fold at the serving cutoff")
    if tails is not None:
        rows = tails["lower"]
        i = bisect_right(rows, DECISION_THRESHOLD, key=lambda row: row[0])
        # lower/upper share ascending score positions. Use the exact serving
        # comparator: ties belong to Human, never to the AI precision tail.
        human_row = rows[i - 1] if i > 0 else None
        ai_row = tails["upper"][i] if i < len(rows) else None
        _, total_below, human_below, _ = human_row or (None, 0, 0, 0)
        point["specificity"] = human_below / cal["n_human"]
        point["sensitivity"] = (cal["n_ai"] - total_below + human_below) / cal["n_ai"]
        point["ppv"] = _tail_predictive_value(ai_row, True, "above")
        point["npv"] = _tail_predictive_value(human_row, False, "at_or_below")
    return point
