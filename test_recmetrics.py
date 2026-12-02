import numpy as np
import pytest
from recmetrics import precision_at_k, recall_at_k, catalogue_coverage, gini_exposure

def test_precision_counts_hits_in_first_k():
    assert precision_at_k(["a", "b", "c", "d"], {"b", "d"}, 2) == 0.5

def test_precision_rejects_non_positive_k():
    with pytest.raises(ValueError):
        precision_at_k(["a"], {"a"}, 0)

def test_recall_divides_by_relevant_items():
    assert recall_at_k(["a", "b"], {"a", "x", "y", "z"}, 2) == 0.25

def test_recall_empty_relevant_is_zero():
    assert recall_at_k(["a"], set(), 1) == 0.0

def test_coverage_counts_distinct_items():
    assert catalogue_coverage([["a", "b"], ["b", "c"]], 10, 2) == 0.3

def test_gini_equal_exposure_is_zero():
    assert gini_exposure([["a", "b"], ["c", "d"]], ["a", "b", "c", "d"], 2) == pytest.approx(0.0)

def test_gini_single_item_is_high():
    g = gini_exposure([["a"], ["a"], ["a"]], ["a", "b", "c", "d"], 1)
    assert g == pytest.approx(0.75)
