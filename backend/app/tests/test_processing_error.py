from app.adapters.persistence.memory import InMemoryUnitOfWork
from app.adapters.storage.memory import InMemoryObjectStorage
from app.services.task_service import TaskService
from app.tests.test_task_repository import _seed_task


def test_processing_error_is_listed_and_can_be_cleared():
    uow = InMemoryUnitOfWork()
    _seed_task(uow)
    service = TaskService(uow, InMemoryObjectStorage())

    service.set_processing_error(
        1,
        "El video se cortó antes de terminar: se leyeron 5400 frames y se esperaban 18000.",
        commit=True,
    )

    listed = service.get_list()[0]
    assert listed.processing_error == (
        "El video se cortó antes de terminar: se leyeron 5400 frames y se esperaban 18000."
    )

    service.set_processing_error(1, None, commit=True)
    assert service.get_list()[0].processing_error is None


def test_summarize_processing_failure_keeps_cutoff_reason_and_measurements():
    from app.services.processing_failure import summarize_processing_failure

    stdout = "\n".join(
        [
            "Video de entrada: clip.mp4 (123456 bytes), duración 600.0s, fps 30.0, frames esperados 18000",
            "Progreso: 30% completado (5400/18000 frames)",
            "Fin del video o error al leer frame.",
            "Frames leídos: 5400. Esperados: 18000. Duración: 600.0s. FPS: 30.0. Tamaño: 123456 bytes.",
        ]
    )
    stderr = (
        "Traceback (most recent call last):\n"
        '  File "process.py", line 850, in run\n'
        "RuntimeError: El video se cortó antes de terminar: se leyeron 5400 frames "
        "y se esperaban 18000 (600.0s a 30.0 fps, 123456 bytes).\n"
    )

    summary = summarize_processing_failure(stdout, stderr, returncode=1)

    assert "El video se cortó antes de terminar: se leyeron 5400 frames" in summary
    assert "Frames leídos: 5400. Esperados: 18000." in summary
    assert "duración 600.0s, fps 30.0" in summary
    assert "Progreso: 30%" not in summary


def test_summarize_processing_failure_uses_fallback_when_logs_are_empty():
    from app.services.processing_failure import summarize_processing_failure

    summary = summarize_processing_failure("", "", returncode=1, fallback="process.py no existe")
    assert "process.py no existe" in summary
