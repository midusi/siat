import os

TOLERANCE_SECONDS = 2.0
TOLERANCE_RATIO = 0.02
FALLBACK_FPS = 25.0


def expected_frame_count(duration_seconds: float | None, fps: float | None) -> int | None:
    if duration_seconds is None or fps is None or duration_seconds <= 0 or fps <= 0:
        return None
    return int(round(duration_seconds * fps))


def processing_is_complete(
    frames_read: int,
    duration_seconds: float | None,
    fps: float | None,
) -> bool:
    expected = expected_frame_count(duration_seconds, fps)
    if expected is None or fps is None:
        return True
    allowed_missing = max(fps * TOLERANCE_SECONDS, expected * TOLERANCE_RATIO)
    return frames_read + allowed_missing >= expected


def select_output_fps(probed_fps: float | None, opencv_fps: float | None) -> float:
    if probed_fps is not None and probed_fps > 0:
        return float(probed_fps)
    if opencv_fps is not None and opencv_fps > 0:
        return float(opencv_fps)
    return FALLBACK_FPS


def probe_video(path: str) -> dict:
    from pymediainfo import MediaInfo

    size_bytes = os.path.getsize(path)
    duration_seconds = None
    fps = None
    media_info = MediaInfo.parse(path)
    for track in media_info.tracks:
        if track.track_type != "Video":
            continue
        if track.duration:
            duration_seconds = float(track.duration) / 1000.0
        if track.frame_rate:
            fps = float(track.frame_rate)
        break
    return {
        "duration_seconds": duration_seconds,
        "fps": fps,
        "size_bytes": size_bytes,
    }
