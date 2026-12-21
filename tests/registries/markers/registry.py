"""Реестр классов маркеров для регистрации в pytest."""

from tests.registries.markers.base import BaseMarkerEnum
from tests.registries.markers.common_markers import TestMarker

#: Реестры маркеров, которые плагин регистрирует в конфиге pytest.
MARKER_REGISTRIES: tuple[type[BaseMarkerEnum], ...] = (TestMarker,)
