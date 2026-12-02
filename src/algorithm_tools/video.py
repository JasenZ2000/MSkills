from __future__ import annotations

import hashlib
import json
import math
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from algorithm_tools import TOOL_CONTRACT_VERSION, __version__

VIDEO_EXTENSIONS = {".avi", ".mkv", ".mov", ".mp4", ".mpeg", ".mpg", ".m4v", ".h264", ".webm"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


class VideoError(ValueError):
    pass


def _cv2():
    try:
        import cv2
        return cv2
    except ImportError as exc:
        raise VideoError("Video support is optional; install algorithm-tools[video]") from exc


def _stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _new_run() -> str:
    return uuid.uuid4().hex


def _file_identity(path: Path) -> dict[str, Any]:
    stat = path.stat()
    return {"path": str(path), "size_bytes": stat.st_size,
            "mtime_ns": stat.st_mtime_ns, "suffix": path.suffix.lower()}


def scan(source: str, recursive: bool = True) -> dict[str, Any]:
    path = Path(source).expanduser().resolve()
    if not path.exists():
        raise VideoError(f"Input path does not exist: {path}")
    if path.is_file():
        files = [path] if path.suffix.lower() in VIDEO_EXTENSIONS else []
    elif path.is_dir():
        iterator = path.rglob("*") if recursive else path.glob("*")
        files = sorted(
            (item for item in iterator if item.is_file() and item.suffix.lower() in VIDEO_EXTENSIONS),
            key=lambda item: str(item).casefold(),
        )
    else:
        files = []

    cv2 = _cv2()
    items = []
    for video in files:
        capture = cv2.VideoCapture(str(video))
        if capture.isOpened():
            fps = float(capture.get(cv2.CAP_PROP_FPS))
            count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            metadata = {
                "width": width, "height": height,
                "fps": fps if fps > 0 else None,
                "frame_count": count if count >= 0 else None,
                "duration_seconds": count / fps if fps > 0 and count >= 0 else None,
                "status": "ok",
            }
        else:
            metadata = {"width": None, "height": None, "fps": None, "frame_count": None,
                        "duration_seconds": None, "status": "decode_error"}
        capture.release()
        items.append({"path": str(video), "size_bytes": video.stat().st_size,
                      "suffix": video.suffix.lower(), **metadata})
    return {"run_id": _new_run(), "videos": items, "video_count": len(items),
            "scan_errors": sum(item["status"] != "ok" for item in items)}


def _unique_dir(path: str) -> Path:
    output = Path(path).expanduser().resolve()
    if output.exists():
        raise VideoError(f"Output path already exists; refusing to overwrite: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir()
    return output


def _check_output_not_inside_source(source: str, output: str) -> None:
    src = Path(source).expanduser().resolve()
    dst = Path(output).expanduser().resolve()
    if src.is_dir() and (dst == src or src in dst.parents):
        raise VideoError("Output directory must not be inside the input directory")


def _video_files(source: str, recursive: bool = True) -> list[Path]:
    result = scan(source, recursive)
    return [Path(item["path"]) for item in result["videos"]]


def extract(source: str, output: str, mode: str, interval: float | int,
            recursive: bool = True, image_format: str = "jpg", jpeg_quality: int = 95) -> dict[str, Any]:
    cv2 = _cv2()
    if mode not in ("time", "frame"):
        raise VideoError("mode must be time or frame")
    if not math.isfinite(float(interval)) or interval <= 0 or (mode == "frame" and not float(interval).is_integer()):
        raise VideoError("interval must be a positive whole number of frames or positive seconds")
    if image_format.lower() not in ("jpg", "png"):
        raise VideoError("image-format must be jpg or png")
    if not 1 <= jpeg_quality <= 100:
        raise VideoError("jpeg-quality must be 1..100")
    _check_output_not_inside_source(source, output)
    files = _video_files(source, recursive)
    if not files:
        raise VideoError("No supported video files found")

    started = _stamp()
    output_dir = _unique_dir(output)
    run_id = _new_run()
    records: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    outputs: list[str] = []
    for video_index, video in enumerate(files):
        capture = cv2.VideoCapture(str(video))
        if not capture.isOpened():
            errors.append({"video": str(video), "error": "decode_error"})
            capture.release()
            continue
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        if mode == "time" and fps <= 0:
            errors.append({"video": str(video), "error": "invalid_fps_for_time_sampling"})
            capture.release()
            continue
        frame_index = 0
        saved = 0
        while True:
            read_ok, frame = capture.read()
            if not read_ok:
                break
            if mode == "frame":
                selected = frame_index % int(interval) == 0
            else:
                selected = fps > 0 and frame_index / fps + 1e-9 >= saved * float(interval)
            if selected:
                filename = f"{video_index:04d}_{video.stem}_{frame_index:08d}.{image_format.lower()}"
                destination = output_dir / filename
                parameters = [cv2.IMWRITE_JPEG_QUALITY, jpeg_quality] if image_format.lower() == "jpg" else []
                created_output = False
                try:
                    encoded_ok, encoded = cv2.imencode(destination.suffix, frame, parameters)
                    if not encoded_ok:
                        raise OSError("OpenCV image encoder failed")
                    # Python's Path API handles Unicode paths consistently on Windows.
                    created_output = False
                    with destination.open("xb") as image_file:
                        created_output = True
                        image_file.write(encoded.tobytes())
                except (OSError, ValueError, cv2.error):
                    if created_output:
                        try:
                            destination.unlink(missing_ok=True)
                        except OSError:
                            pass
                    errors.append({"video": str(video), "frame_index": frame_index,
                                   "error": "image_write_failed"})
                    frame_index += 1
                    continue
                else:
                    timestamp = frame_index / fps if fps > 0 else None
                    records.append({"video": str(video), "output": str(destination),
                                    "frame_index": frame_index, "timestamp_seconds": timestamp,
                                    "status": "written"})
                    outputs.append(str(destination))
                    saved += 1
            frame_index += 1
        capture.release()
        if frame_index == 0:
            errors.append({"video": str(video), "error": "no_decodable_frames"})

    manifest = {
        "schema_version": 1, "tool_contract_version": TOOL_CONTRACT_VERSION,
        "run_id": run_id, "started_at": started, "skill": "data-video-preprocess",
        "tool": "algorithm-tools", "tool_version": __version__, "skill_version": __version__,
        "status": "succeeded" if not errors else ("partial" if records else "failed"),
        "configuration": {"source": str(Path(source).expanduser().resolve()),
                           "recursive": recursive, "mode": mode, "interval": interval,
                           "image_format": image_format, "jpeg_quality": jpeg_quality},
        "inputs": [_file_identity(video) for video in files], "outputs": outputs, "samples": records,
        "counts": {"videos": len(files), "frames_written": len(records),
                   "errors": len(errors), "skipped": 0},
        "errors": errors, "finished_at": _stamp(),
    }
    (output_dir / "run-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def dedup(source: str, output: str, recursive: bool = True, mode: str = "pixel") -> dict[str, Any]:
    cv2 = _cv2()
    if mode not in ("file", "pixel"):
        raise VideoError("dedup mode must be file or pixel; visual-near dedup is not enabled")
    root = Path(source).expanduser().resolve()
    if not root.is_dir():
        raise VideoError("dedup source must be a directory")
    _check_output_not_inside_source(str(root), output)
    iterator = root.rglob("*") if recursive else root.glob("*")
    files = sorted((item for item in iterator if item.is_file() and item.suffix.lower() in IMAGE_EXTENSIONS),
                   key=lambda item: str(item).casefold())
    started = _stamp()
    output_dir = _unique_dir(output)
    hashes: dict[str, str] = {}
    records: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for image_path in files:
        try:
            if mode == "file":
                digest_builder = hashlib.sha256()
                with image_path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest_builder.update(chunk)
                digest = digest_builder.hexdigest()
            else:
                image = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
                if image is None:
                    raise ValueError("image_decode_error")
                digest = hashlib.sha256(str(image.shape).encode() + image.tobytes()).hexdigest()
            duplicate = hashes.get(digest)
            if duplicate is None:
                hashes[digest] = str(image_path)
            records.append({"source": str(image_path), "status": "duplicate" if duplicate else "kept",
                            "duplicate_of": duplicate, "method": mode, "digest": digest})
        except Exception as exc:
            errors.append({"source": str(image_path), "error": str(exc)})

    manifest = {
        "schema_version": 1, "tool_contract_version": TOOL_CONTRACT_VERSION,
        "run_id": _new_run(), "started_at": started, "skill": "data-video-preprocess",
        "tool": "algorithm-tools", "tool_version": __version__, "skill_version": __version__,
        "status": "succeeded" if not errors else ("partial" if records else "failed"),
        "configuration": {"source": str(root), "recursive": recursive, "mode": mode},
        "inputs": [_file_identity(image_path) for image_path in files],
        "samples": records,
        "counts": {"images": len(files), "kept": sum(r["status"] == "kept" for r in records),
                   "duplicates": sum(r["status"] == "duplicate" for r in records), "errors": len(errors)},
        "errors": errors, "finished_at": _stamp(),
    }
    (output_dir / "dedup-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def preprocess(source: str, output: str, mode: str, interval: float | int,
               recursive: bool = True, dedup_mode: str = "none") -> dict[str, Any]:
    if dedup_mode not in ("none", "file", "pixel"):
        raise VideoError("dedup mode must be none, file, or pixel")
    dedup_output = Path(output).expanduser().resolve().parent / (Path(output).name + "-dedup")
    if dedup_mode != "none" and dedup_output.exists():
        raise VideoError(f"Dedup output path already exists; refusing to overwrite: {dedup_output}")
    manifest = extract(source, output, mode, interval, recursive)
    if dedup_mode != "none":
        result = dedup(output, str(dedup_output), False, dedup_mode)
        manifest["dedup"] = {"manifest": str(dedup_output / "dedup-manifest.json"),
                             "status": result["status"], "counts": result["counts"]}
        if result["status"] != "succeeded":
            manifest["status"] = "partial" if manifest["counts"]["frames_written"] else "failed"
        output_dir = Path(output).expanduser().resolve()
        (output_dir / "run-manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest



