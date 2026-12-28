import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SpotterAuthError, SpotterClient, SpotterError
from .const import CONF_REFRESH_TOKEN, DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class SpotterCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=SCAN_INTERVAL
        )

        @callback
        def save_token(token: str) -> None:
            hass.config_entries.async_update_entry(
                entry, data={**entry.data, CONF_REFRESH_TOKEN: token}
            )

        self.client = SpotterClient(
            async_get_clientsession(hass), entry.data[CONF_REFRESH_TOKEN], save_token
        )

    async def _async_update_data(self):
        try:
            return await self.client.devices()
        except SpotterAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except SpotterError as err:
            raise UpdateFailed(str(err)) from err
