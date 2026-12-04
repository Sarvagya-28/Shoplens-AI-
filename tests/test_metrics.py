from backend.app.ml.evaluate import average_precision, precision_at_k, recall_at_k


def test_precision_at_k() -> None:
    assert precision_at_k([True, False, True], 3) == 2 / 3


def test_recall_at_k() -> None:
    assert recall_at_k([True, False, True], total_relevant=4, k=3) == 0.5


def test_average_precision() -> None:
    assert round(average_precision([True, False, True], 3), 4) == 0.8333

