import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import SpotterAuthError, SpotterClient, SpotterError
from .const import CONF_REFRESH_TOKEN, DOMAIN

PASSWORD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class SpotterConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def _sign_in(self, email, password, errors):
        """Return the refresh token. The password is never stored."""
        client = SpotterClient(async_get_clientsession(self.hass))
        try:
            await client.login(email, password)
            await client.devices()
        except SpotterAuthError:
            errors["base"] = "invalid_auth"
        except SpotterError:
            errors["base"] = "cannot_connect"
        else:
            return client.refresh_token
        return None

    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip()
            await self.async_set_unique_id(email.lower())
            self._abort_if_unique_id_configured()
            token = await self._sign_in(email, user_input[CONF_PASSWORD], errors)
            if token:
                return self.async_create_entry(
                    title=email, data={CONF_EMAIL: email, CONF_REFRESH_TOKEN: token}
                )
        schema = vol.Schema({vol.Required(CONF_EMAIL): str, vol.Required(CONF_PASSWORD): PASSWORD})
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_reauth(self, entry_data) -> ConfigFlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None) -> ConfigFlowResult:
        errors = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            token = await self._sign_in(entry.data[CONF_EMAIL], user_input[CONF_PASSWORD], errors)
            if token:
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_REFRESH_TOKEN: token}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD}),
            errors=errors,
        )
