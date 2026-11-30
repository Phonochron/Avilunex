from avilunex.evaluation.baseline import match_boxes
from avilunex.evaluation.error_analysis import label_boxes


def test_label_conversion_preserves_duplicate_original_annotations(tmp_path):
    labels = tmp_path / "labels.txt"
    labels.write_text("0 0.5 0.5 0.5 0.5\n" * 2, encoding="utf-8")

    assert label_boxes(labels, height=80, width=100) == [(25, 20, 75, 60)] * 2


def test_matching_assigns_one_detection_to_one_annotation():
    box = (25, 20, 75, 60)
    matched_truth, matched_predictions = match_boxes([box, box], [box])
    assert len(matched_truth) == 1
    assert matched_predictions == {0}


def test_matching_ignores_predictions_below_iou_threshold():
    assert match_boxes([(0, 0, 10, 10)], [(0, 0, 4, 4)]) == (set(), set())
