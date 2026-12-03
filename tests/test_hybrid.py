"""Fusion RRF (sans base ni modèle)."""
from maintidoc.retrieval.hybrid import rrf


def test_rrf_rewards_items_found_by_several_lists():
    fused = rrf([["a", "b", "c"], ["b", "d"], ["e", "b"]])
    assert fused[0] == "b"                     # présent dans les 3 listes


def test_rrf_uses_ranks_not_scores():
    # même rang dans deux listes -> même score : l'ordre d'apparition départage
    fused = rrf([["a", "x"], ["b", "y"]])
    assert set(fused[:2]) == {"a", "b"} and set(fused[2:]) == {"x", "y"}


def test_rrf_formula():
    k = 60
    fused = rrf([["a"], ["a", "b"]], k=k)
    assert fused == ["a", "b"]
    # a : 1/61 + 1/61 > b : 1/62
    assert 2 / (k + 1) > 1 / (k + 2)
