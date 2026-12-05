"""The eval harness itself must keep working (CI runs it with the offline baseline)."""

from evals.run_evals import load_dataset, run


def test_dataset_has_enough_cases():
    assert 8 <= len(load_dataset().cases) <= 12


def test_baseline_run_scores_every_case():
    report = run("offline")
    assert report.failures == []  # no case crashed or was refused
    assert len(report.cases) == len(load_dataset().cases)
    assert report.averages() is not None
