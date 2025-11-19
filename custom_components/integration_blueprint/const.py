"""Constants for flaschenpost_de."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "flaschenpost_de"
ATTRIBUTION = "Data provided by flaschenpost.de"
API_URL = "https://www.flaschenpost.de/api/myaccount/order/active/0"
CONF_COOKIE = "cookie"
