import time

from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later

from .api import SpotterError
from .entity import SpotterEntity, add_watches

# The Spotter web app allows one request every 3 minutes; each one uses watch battery.
COOLDOWN = 180
# Extra reads after a request, so the answer shows up before the next regular poll.
FOLLOW_UP = (30, 90)


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    add_watches(entry, async_add_entities, SpotterLocate)


class SpotterLocate(SpotterEntity, ButtonEntity):
    _attr_name = "Locate now"
    _attr_icon = "mdi:crosshairs-gps"

    def __init__(self, coordinator, device_id) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_locate"
        self._last_press = 0.0

    async def async_press(self) -> None:
        wait = COOLDOWN - (time.monotonic() - self._last_press)
        if wait > 0:
            raise HomeAssistantError(f"Wait {int(wait) + 1} seconds before asking the watch again")
        try:
            await self.coordinator.client.locate(self.device_id)
        except SpotterError as err:
            raise HomeAssistantError(f"Spotter could not locate the watch: {err}") from err
        self._last_press = time.monotonic()

        async def reread(_now) -> None:
            await self.coordinator.async_request_refresh()

        for delay in FOLLOW_UP:
            self.async_on_remove(async_call_later(self.hass, delay, reread))
