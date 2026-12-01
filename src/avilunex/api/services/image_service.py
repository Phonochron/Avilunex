"""Validate uploaded image and generate Phase 4 outputs."""

from pathlib import Path

from PIL import Image, UnidentifiedImageError

from avilunex.analytics.engine import Engine
from avilunex.api.errors import ApiError
from avilunex.api.storage.artifact_store import write_json


def analyze_image(
    engine: Engine, path: Path, output: Path, max_pixels: int, visualize: bool
) -> dict:
    try:
        with Image.open(path) as media:
            if media.format not in {"JPEG", "PNG"}:
                raise ApiError(415, "Only JPEG and PNG are supported")
            if media.width * media.height > max_pixels:
                raise ApiError(413, "Decoded image exceeds the pixel limit")
            if (
                media.mode not in {"L", "RGB", "RGBA", "P", "LA"}
                or getattr(media, "n_frames", 1) != 1
            ):
                raise ApiError(415, "Unsupported image channels or multiple frames")
            media.verify()
        with Image.open(path) as media:
            media.load()
            orientation = media.getexif().get(274, 1)
    except Image.DecompressionBombError as error:
        raise ApiError(413, "Decoded image exceeds the pixel limit") from error
    except (OSError, ValueError, SyntaxError, UnidentifiedImageError) as error:
        raise ApiError(422, "Image cannot be decoded") from error
    result, _, rendered = engine.analyze(path, visualize=visualize)
    result["exif_orientation"] = orientation if isinstance(orientation, int) else 0
    output.mkdir()
    for name, image in rendered.items():
        image.save(output / name, quality=92)
    result["artifacts"] = {name: name for name in rendered}
    write_json(output / "analysis.json", result)
    return result
