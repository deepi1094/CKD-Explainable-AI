from ckd_xai.data.cohort import build_cohort
from ckd_xai.data.splits import stratified_split


def test_split_is_disjoint_complete_stratified_and_repeatable(raw):
    cohort = build_cohort(raw)
    parts = stratified_split(cohort)
    ids = [set(p["SEQN"]) for p in parts.values()]
    assert sum(map(len, ids)) == len(cohort) == len(set.union(*ids))
    rates = [p["ckd_pattern"].mean() for p in parts.values()]
    assert max(rates) - min(rates) < 0.02
    again = stratified_split(cohort)
    assert all(parts[k]["SEQN"].equals(again[k]["SEQN"]) for k in parts)
