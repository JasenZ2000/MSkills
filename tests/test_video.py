import json
from pathlib import Path
import pytest

cv2=pytest.importorskip("cv2")
from algorithm_tools.cli import main

def make_video(path: Path, fps=4, frames=8):
    writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*"MJPG"),fps,(32,24))
    if not writer.isOpened(): pytest.skip("OpenCV test video encoder unavailable")
    for i in range(frames):
        import numpy as np
        writer.write(np.full((24,32,3),i*20,dtype=np.uint8))
    writer.release()

def test_scan_and_extract_time_frames(tmp_path,capsys):
    v=tmp_path/"clip.avi"; make_video(v)
    assert main(["video","scan",str(v),"--json"])==0
    scan=json.loads(capsys.readouterr().out)
    assert scan["videos"][0]["frame_count"]==8
    assert scan["videos"][0]["fps"]==4
    out=tmp_path/"frames"
    assert main(["video","extract",str(v),"--output",str(out),"--mode","time","--interval","0.5","--json"])==0
    result=json.loads(capsys.readouterr().out)
    assert len(result["samples"])==4
    assert [x["frame_index"] for x in result["samples"]]==[0,2,4,6]
    assert [x["timestamp_seconds"] for x in result["samples"]]==[0,.5,1,1.5]
    manifest=json.loads((out/"run-manifest.json").read_text())
    assert all(Path(x["output"]).is_file() for x in manifest["samples"])

def test_frame_sampling_and_output_collision(tmp_path,capsys):
    v=tmp_path/"x.avi"; make_video(v,frames=7); out=tmp_path/"f"
    assert main(["video","extract",str(v),"--output",str(out),"--mode","frame","--interval","3","--json"])==0
    assert [x["frame_index"] for x in json.loads(capsys.readouterr().out)["samples"]]==[0,3,6]
    assert main(["video","extract",str(v),"--output",str(out),"--mode","frame","--interval","3","--json"])==2
    assert json.loads(capsys.readouterr().out)["ok"] is False

def test_pixel_dedup_and_bad_input(tmp_path,capsys):
    import numpy as np
    from algorithm_tools.video import dedup
    images=tmp_path/"im"; images.mkdir()
    img=np.full((8,9,3),120,dtype=np.uint8)
    cv2.imwrite(str(images/"a.png"),img); cv2.imwrite(str(images/"b.png"),img)
    result=dedup(str(images),str(tmp_path/"dedup"),mode="pixel")
    assert result["counts"]["duplicates"]==1
    assert sorted(x["status"] for x in result["samples"])==["duplicate","kept"]
    assert main(["video","scan",str(tmp_path/"missing"),"--json"])==2
    assert "does not exist" in json.loads(capsys.readouterr().out)["error"]

def test_invalid_interval(tmp_path,capsys):
    v=tmp_path/"z.avi"; make_video(v)
    assert main(["video","extract",str(v),"--output",str(tmp_path/"out"),"--mode","frame","--interval","0","--json"])==2
    assert "positive" in json.loads(capsys.readouterr().out)["error"]

def test_same_stem_videos_and_source_output_overlap(tmp_path):
    first=tmp_path/"a"/"same.avi"; second=tmp_path/"b"/"same.avi"
    first.parent.mkdir(); second.parent.mkdir(); make_video(first,frames=2); make_video(second,frames=2)
    source=tmp_path/"videos"; source.mkdir(); (source/"nested").mkdir(); first.rename(source/"same.avi"); second.rename(source/"nested"/"same.avi")
    out=tmp_path/"frames"
    result=__import__("algorithm_tools.video",fromlist=["extract"]).extract(str(source),str(out),"frame",1)
    names=[Path(x["output"]).name for x in result["samples"]]
    assert len(names)==4 and len(set(names))==4
    with pytest.raises(ValueError,match="inside the input"):
        __import__("algorithm_tools.video",fromlist=["extract"]).extract(str(source),str(source/"out"),"frame",1)

def test_corrupt_video_produces_partial_manifest(tmp_path):
    import numpy as np
    source=tmp_path/"videos"; source.mkdir()
    (source/"a-broken.avi").write_bytes(b"not a valid video")
    make_video(source/"b-good.avi",frames=2)
    result=__import__("algorithm_tools.video",fromlist=["extract"]).extract(str(source),str(tmp_path/"partial"),"frame",1)
    assert result["status"]=="partial"
    assert result["counts"]["frames_written"]==2 and result["counts"]["errors"]>=1
    manifest=json.loads((tmp_path/"partial"/"run-manifest.json").read_text())
    assert manifest["status"]=="partial"


def test_second_frame_rate_and_dedup_file_hash(tmp_path):
    from algorithm_tools.video import extract, dedup
    import shutil
    video=tmp_path/"slower.avi"; make_video(video,fps=2,frames=6)
    result=extract(str(video),str(tmp_path/"slow-frames"),"time",1.0)
    assert [x["frame_index"] for x in result["samples"]]==[0,2,4]
    imgs=tmp_path/"images"; imgs.mkdir()
    (imgs/"a.png").write_bytes(b"same file bytes")
    shutil.copyfile(imgs/"a.png",imgs/"b.png")
    file_result=dedup(str(imgs),str(tmp_path/"file-dedup"),mode="file")
    assert file_result["counts"]["duplicates"]==1

def test_nan_interval_is_rejected(tmp_path):
    from algorithm_tools.video import extract
    video=tmp_path/"nan.avi"; make_video(video)
    with pytest.raises(ValueError,match="positive"):
        extract(str(video),str(tmp_path/"nan-output"),"time",float("nan"))

def test_preprocess_combines_extraction_and_dedup_without_deletion(tmp_path):
    from algorithm_tools.video import preprocess
    video=tmp_path/"static.avi"; make_video(video,fps=2,frames=4)
    output=tmp_path/"pipeline"
    result=preprocess(str(video),str(output),"frame",1,dedup_mode="pixel")
    assert result["status"]=="succeeded"
    assert result["skill_version"] == result["tool_version"] == "0.1.0"
    assert len(result["samples"])==4
    assert result["inputs"][0]["size_bytes"] == video.stat().st_size
    assert result["inputs"][0]["mtime_ns"] == video.stat().st_mtime_ns
    assert result["dedup"]["counts"]["images"]==4
    dmanifest=Path(result["dedup"]["manifest"])
    assert dmanifest.is_file()
    assert len(list(output.glob("*.jpg")))==4


def test_extract_unicode_input_and_output_paths(tmp_path):
    from algorithm_tools.video import extract
    source = tmp_path / "输入 & [样本].avi"
    make_video(source, frames=3)
    output = tmp_path / "输出 目录 & [结果]"
    result = extract(str(source), str(output), "frame", 1)
    assert result["status"] == "succeeded"
    assert result["counts"]["frames_written"] == 3
    assert all(Path(sample["output"]).is_file() for sample in result["samples"])
    manifest = json.loads((output / "run-manifest.json").read_text(encoding="utf-8"))
    assert manifest["outputs"] == [sample["output"] for sample in manifest["samples"]]


def test_extract_encoding_failure_is_recorded(tmp_path, monkeypatch):
    from algorithm_tools.video import extract
    source = tmp_path / "encoding-failure.avi"
    make_video(source, frames=2)
    monkeypatch.setattr(cv2, "imencode", lambda *args, **kwargs: (False, None))
    output = tmp_path / "failed-output"
    result = extract(str(source), str(output), "frame", 1)
    assert result["status"] == "failed"
    assert result["counts"]["frames_written"] == 0
    assert result["counts"]["errors"] == 2
    assert all(error["error"] == "image_write_failed" for error in result["errors"])
    assert json.loads((output / "run-manifest.json").read_text())["status"] == "failed"


def test_extract_image_write_failure_is_recorded_and_cleaned(tmp_path, monkeypatch):
    from algorithm_tools.video import extract
    source = tmp_path / "write-failure.avi"
    make_video(source, frames=1)
    original_open = Path.open

    def failing_image_open(path, mode="r", *args, **kwargs):
        if path.suffix == ".jpg" and mode == "xb":
            raise OSError("simulated write failure")
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", failing_image_open)
    output = tmp_path / "write-failure-output"
    result = extract(str(source), str(output), "frame", 1)
    assert result["status"] == "failed"
    assert result["counts"]["frames_written"] == 0
    assert not list(output.glob("*.jpg"))
    assert json.loads((output / "run-manifest.json").read_text())["errors"][0]["error"] == "image_write_failed"
