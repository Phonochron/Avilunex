import hashlib
import json
import zipfile
import zlib
from pathlib import Path

import pytest
from PIL import Image

from avilunex.data.acquisition import acquire
from avilunex.data.analysis import summarize
from avilunex.data.conversion import convert, to_coco, to_yolo
from avilunex.data.validation import audit, select_for_detection


def test_unsafe_archive_member(tmp_path):
    archive = tmp_path / "bad.zip"
    with zipfile.ZipFile(archive, "w") as source:
        source.writestr("../outside.txt", "unsafe")
    md5 = hashlib.md5(archive.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="Unsafe"):
        acquire(archive, tmp_path / "raw", md5)
    assert not (tmp_path / "raw").exists()


@pytest.fixture
def release(tmp_path):
    crc = {}
    config = {"splits": {}, "published_test_farm": "F04"}
    for split, folder, color in (
        ("train", "Train", "red"),
        ("val", "Validation", "blue"),
        ("test", "Test", "green"),
    ):
        image_path = Path("images") / folder / "frame.jpg"
        (tmp_path / image_path).parent.mkdir(parents=True)
        Image.new("RGB", (20, 10), color).save(tmp_path / image_path)
        crc[image_path.as_posix()] = zlib.crc32((tmp_path / image_path).read_bytes())
        coco = {
            "categories": [{"id": 7, "name": "Chicken"}],
            "images": [{"id": 1, "file_name": "frame.jpg", "width": 20, "height": 10}],
            "annotations": [{"id": 2, "image_id": 1, "category_id": 7, "bbox": [2, 3, 4, 5]}],
        }
        path = f"annotations/instances_{folder}.json"
        (tmp_path / path).parent.mkdir(exist_ok=True)
        (tmp_path / path).write_text(json.dumps(coco), encoding="utf-8")
        crc[path] = zlib.crc32((tmp_path / path).read_bytes())
        config["splits"][split] = [folder, 1, 1]
    return tmp_path, config, crc


def test_convert_preserves_splits_and_class_mapping(release):
    raw, config, crc = release
    records, categories, validation, splits = audit(raw, config, crc)
    assert not validation["errors"]
    assert splits["cross_split_image_ids"] == {"1": ["train", "val", "test"]}
    output = raw / "result"
    report = convert(raw, output, records, categories, {})
    assert report["class_map"] == {7: 0}
    for split in config["splits"]:
        assert report["counts"][split] == {"images": 1, "annotations": 1}
        assert (output / "images" / split / "frame.jpg").is_file()
        cid, *box = (output / "labels" / split / "frame.txt").read_text().split()
        assert cid == "0"
        assert to_coco(tuple(map(float, box)), 20, 10) == pytest.approx((2, 3, 4, 5))
    assert to_coco(to_yolo((0, 0, 20, 10), 20, 10), 20, 10) == (0, 0, 20, 10)


def test_audit_detects_cross_split_duplicates(release):
    raw, config, crc = release
    identical = (raw / "images/Train/frame.jpg").read_bytes()
    (raw / "images/Test/frame.jpg").write_bytes(identical)
    crc["images/Test/frame.jpg"] = zlib.crc32(identical)
    _, _, validation, splits = audit(raw, config, crc)
    assert "Unresolved cross-split file duplicates" in validation["errors"]
    assert splits["decoded_rgb_duplicates"][0]["cross_split"]


def test_audit_rejects_invalid_boxes_references_and_label_collision(release):
    raw, config, crc = release
    path = "annotations/instances_Train.json"
    coco = json.loads((raw / path).read_text())
    prototype = coco["annotations"][0]
    coco["annotations"] += [
        prototype | {"id": 3, "bbox": [0, 0, 0, 1]},
        prototype | {"id": 4, "bbox": [19, 0, 2, 1]},
        prototype | {"id": 5, "image_id": 999},
        prototype | {"id": 6, "category_id": 999},
    ]
    coco["images"].append(coco["images"][0] | {"id": 9, "file_name": "FRAME.png"})
    encoded = json.dumps(coco).encode()
    (raw / path).write_bytes(encoded)
    crc[path] = zlib.crc32(encoded)
    _, _, validation, _ = audit(raw, config, crc)
    errors = "\n".join(validation["errors"])
    for failure in (
        "annotation 3",
        "annotation 4",
        "annotation 5",
        "annotation 6",
        "label collision",
    ):
        assert failure in errors


def test_converter_writes_empty_label_for_negative_image(release):
    raw, config, crc = release
    records, categories, validation, _ = audit(raw, config, crc)
    assert not validation["errors"]
    records[0]["boxes"] = ()
    output = raw / "negative"
    report = convert(raw, output, records, categories, {})
    assert report["counts"]["train"] == {"images": 1, "annotations": 0}
    assert (output / "labels/train/frame.txt").read_bytes() == b""


def test_development_statistics_include_small_box_rate(release):
    raw, config, crc = release
    records, _, validation, _ = audit(raw, config, crc)
    assert not validation["errors"]
    summarize(raw, records, raw)
    statistics = (raw / "dataset_statistics.csv").read_text()
    assert "train,small_box_native,1,1.0" in statistics
    assert "test," not in statistics


def test_only_reviewed_zero_box_training_images_can_be_excluded():
    rows = [
        {"split": "train", "id": 1, "boxes": ()},
        {"split": "val", "id": 1, "boxes": ()},
        {"split": "test", "id": 2, "boxes": ((7, 2, 3, 4, 5),)},
    ]
    report = {"errors": []}
    assert select_for_detection(rows, {"1": "missing labels"}, report) == rows[1:]
    assert report["excluded_images"] == [
        {"split": "train", "image_id": 1, "reason": "missing labels"}
    ]
    assert report["errors"] == ["val: unreviewed zero-box image 1"]
