"""Adds config flow for Flaschenpost."""

from __future__ import annotations

import hashlib

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_create_clientsession

from .api import (
    FlaschenpostApiClient,
    FlaschenpostApiClientAuthenticationError,
    FlaschenpostApiClientCommunicationError,
    FlaschenpostApiClientError,
)
from .const import CONF_COOKIE, DOMAIN, LOGGER


class FlaschenpostFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for Flaschenpost."""

    VERSION = 1

    async def async_step_user(
        self,
        user_input: dict | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle a flow initialized by the user."""
        _errors = {}
        if user_input is not None:
            try:
                await self._test_cookie(
                    cookie=user_input[CONF_COOKIE],
                )
            except FlaschenpostApiClientAuthenticationError as exception:
                LOGGER.warning(exception)
                _errors["base"] = "auth"
            except FlaschenpostApiClientCommunicationError as exception:
                LOGGER.error(exception)
                _errors["base"] = "connection"
            except FlaschenpostApiClientError as exception:
                LOGGER.exception(exception)
                _errors["base"] = "unknown"
            else:
                # Use hash of cookie as unique_id (stable but doesn't expose cookie)
                cookie_hash = hashlib.sha256(
                    user_input[CONF_COOKIE].encode()
                ).hexdigest()[:16]
                await self.async_set_unique_id(unique_id=cookie_hash)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="Flaschenpost.de",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_COOKIE): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.TEXT,
                            multiline=True,
                        ),
                    ),
                },
            ),
            errors=_errors,
            description_placeholders={
                "cookie_help": (
                    "Enter your flaschenpost.de session cookie. "
                    "You can find it in your browser's developer tools under "
                    "Application > Cookies when logged into flaschenpost.de"
                ),
            },
        )

    async def _test_cookie(self, cookie: str) -> None:
        """Validate cookie."""
        client = FlaschenpostApiClient(
            cookie=cookie,
            session=async_create_clientsession(self.hass),
        )
        await client.async_get_active_order()
