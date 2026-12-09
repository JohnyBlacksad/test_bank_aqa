import pytest

from tests.registries.markers.registry import MARKER_REGISTRIES

def _extract_registered_marker_names(config: pytest.Config) -> set[str]:
    raw_marks: list[str] = config.getini("markers")
    return {
        line.split(":", maxsplit=1)[0].split("(", maxsplit=1)[0].strip()
        for line in raw_marks
        if line.strip()
    }


def pytest_configure(config: pytest.Config) -> None:
    regs_names = _extract_registered_marker_names(config)

    for registry in MARKER_REGISTRIES:
        for marker in registry:
            if marker.value in regs_names:
                raise pytest.UsageError(
                    f"Конфликт маркеров: '{marker.value}' ({registry.__name__}.{marker.name}) "
                    f"уже зарегистрирован!"
                )

            config.addinivalue_line("markers", f"{marker.value}: {marker.description}")
            regs_names.add(marker.value)