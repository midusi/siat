import cv2
import numpy as np

from app.modelo.video_completeness import (
    expected_frame_count,
    probe_video,
    processing_is_complete,
    select_output_fps,
)


def test_hour_video_with_only_a_few_minutes_is_incomplete():
    assert processing_is_complete(frames_read=5400, duration_seconds=3600, fps=30) is False


def test_full_read_is_complete():
    assert processing_is_complete(frames_read=18000, duration_seconds=600, fps=30) is True


def test_shortfall_within_tolerance_is_complete():
    assert processing_is_complete(frames_read=17950, duration_seconds=600, fps=30) is True


def test_unknown_duration_does_not_fail():
    assert processing_is_complete(frames_read=10, duration_seconds=None, fps=30) is True


def test_expected_frame_count_uses_duration_and_fps():
    assert expected_frame_count(600, 30) == 18000


def test_output_fps_keeps_fractional_rate():
    assert select_output_fps(probed_fps=29.97, opencv_fps=29) == 29.97


def test_probe_video_reads_duration_fps_and_size(tmp_path):
    path = tmp_path / "clip.mp4"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 10, (64, 48))
    assert writer.isOpened()
    frame = np.zeros((48, 64, 3), dtype=np.uint8)
    for _ in range(20):
        writer.write(frame)
    writer.release()

    probed = probe_video(str(path))

    assert probed["size_bytes"] == path.stat().st_size
    assert probed["fps"] == 10
    assert probed["duration_seconds"] is not None
    assert 1.5 <= probed["duration_seconds"] <= 2.5
