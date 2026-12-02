"""Metric functions used in the evaluation."""
import numpy as np

def precision_at_k(recommended, relevant, k):
    """Share of the first k recommended items that are relevant."""
    if k <= 0:
        raise ValueError("k must be positive")
    return len(set(recommended[:k]) & set(relevant)) / k

def recall_at_k(recommended, relevant, k):
    """Share of the relevant items found in the first k recommendations."""
    if not relevant:
        return 0.0
    return len(set(recommended[:k]) & set(relevant)) / len(relevant)

def catalogue_coverage(rec_lists, catalogue_size, k):
    """Share of the catalogue that appears in at least one top-k list."""
    shown = set()
    for r in rec_lists:
        shown.update(r[:k])
    return len(shown) / catalogue_size

def gini_exposure(rec_lists, catalogue, k):
    """Gini coefficient of how often each catalogue item is recommended (0 = equal, 1 = concentrated)."""
    pos = {item: i for i, item in enumerate(catalogue)}
    counts = np.zeros(len(catalogue))
    for r in rec_lists:
        for item in r[:k]:
            counts[pos[item]] += 1
    if counts.sum() == 0:
        return 0.0
    x = np.sort(counts)
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))
