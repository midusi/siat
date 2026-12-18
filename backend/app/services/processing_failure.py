from __future__ import annotations

MAX_PROCESSING_ERROR_CHARS = 4000

_KEEP_MARKERS = (
    "runtimeerror",
    "error",
    "el video se cortó",
    "frames leídos",
    "frames esperados",
    "duración",
    "no se pudo abrir",
    "fin del video",
    "video de entrada",
    "traceback",
    "ffmpeg",
)


def _useful_lines(text: str) -> list[str]:
    lines: list[str] = []
    for raw in text.replace("\r", "\n").splitlines():
        line = raw.strip()
        if not line:
            continue
        lowered = line.lower()
        if lowered.startswith("progreso:"):
            continue
        if any(marker in lowered for marker in _KEEP_MARKERS):
            lines.append(line)
    return lines


def summarize_processing_failure(
    stdout: str | None,
    stderr: str | None,
    returncode: int | None = None,
    fallback: str | None = None,
    limit: int = MAX_PROCESSING_ERROR_CHARS,
) -> str:
    parts: list[str] = []
    if returncode not in (None, 0):
        parts.append(f"El procesamiento falló con código {returncode}.")

    seen: set[str] = set()
    for line in _useful_lines(stdout or "") + _useful_lines(stderr or ""):
        if line not in seen:
            seen.add(line)
            parts.append(line)

    if len(parts) == (1 if returncode not in (None, 0) else 0):
        leftover = (stderr or "").strip() or (stdout or "").strip() or (fallback or "").strip()
        if leftover:
            parts.append(leftover)

    if fallback and fallback.strip() and fallback.strip() not in "\n".join(parts):
        if not (stdout or "").strip() and not (stderr or "").strip():
            parts.append(fallback.strip())

    text = "\n".join(parts).strip()
    if not text:
        text = (fallback or "El procesamiento falló sin detalle.").strip()
    if len(text) > limit:
        return text[: limit - 1] + "…"
    return text
