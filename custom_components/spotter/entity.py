from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


class SpotterEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, device_id) -> None:
        super().__init__(coordinator)
        self.device_id = device_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(device_id))},
            name=self.data.get("name") or f"Spotter {device_id}",
            manufacturer="Spotter",
        )

    @property
    def data(self) -> dict:
        return self.coordinator.data.get(self.device_id) or {}

    @property
    def available(self) -> bool:
        return super().available and self.device_id in self.coordinator.data


def add_watches(entry, async_add_entities, entity_class) -> None:
    """Add entities now and for any watch that appears on the account later."""
    coordinator = entry.runtime_data
    known = set()

    @callback
    def add_new() -> None:
        new = set(coordinator.data) - known
        known.update(new)
        async_add_entities([entity_class(coordinator, device_id) for device_id in new])

    add_new()
    entry.async_on_unload(coordinator.async_add_listener(add_new))
