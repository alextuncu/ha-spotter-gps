from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.util import dt as dt_util

from .entity import SpotterEntity, add_watches


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    add_watches(entry, async_add_entities, SpotterTracker)


class SpotterTracker(SpotterEntity, TrackerEntity):
    _attr_name = None

    def __init__(self, coordinator, device_id) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_location"

    @property
    def source_type(self) -> SourceType:
        return SourceType.GPS

    @property
    def latitude(self) -> float | None:
        return (self.data.get("coordinate") or {}).get("latitude")

    @property
    def longitude(self) -> float | None:
        return (self.data.get("coordinate") or {}).get("longitude")

    @property
    def extra_state_attributes(self) -> dict:
        attrs = {"active": self.data.get("isActive")}
        battery = self.data.get("batteryStatus")
        if battery not in (None, ""):
            attrs["battery_level"] = battery
        measured = (self.data.get("coordinate") or {}).get("measuredOn")
        if measured:
            # Spotter sends UTC, sometimes without the trailing Z.
            seen = dt_util.parse_datetime(measured)
            if seen:
                if seen.tzinfo is None:
                    seen = seen.replace(tzinfo=dt_util.UTC)
                attrs["last_seen"] = seen.isoformat()
        return attrs
