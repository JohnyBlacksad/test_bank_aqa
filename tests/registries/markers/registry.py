from tests.registries.markers.base import BaseMarkerEnum
from tests.registries.markers.common_markers import TestMarker


MARKER_REGISTRIES: tuple[type[BaseMarkerEnum], ...] = (
    TestMarker,
) 