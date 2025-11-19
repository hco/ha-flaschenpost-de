# Flaschenpost.de Integration for Home Assistant

[![Open your Home Assistant instance and show the add-on repository dialog with a specific repository URL.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=hco&repository=ha-flaschenpost-de&category=integration)

This integration allows you to track your Flaschenpost.de orders in Home Assistant. It provides sensors for order status, order number, total price, and delivery time estimates.

**Disclaimer**: This integration is not affiliated with, endorsed by, or connected to flaschenpost SE or any of its subsidiaries.

<img src="doc/screenshot.png" alt="Screenshot of Flaschenpost.de sensors" width="600">

## Features

- **Order Status**: Current status of your active order
- **Order Number**: Your order number
- **Total Price**: Total price of your order in EUR
- **Delivery ETA**: Estimated delivery time window (from and until)

## Installation

Install this integration via HACS or manually by copying the `custom_components/integration_flaschenpost_de` folder to your Home Assistant `custom_components` directory.

## Configuration

1. Go to **Settings** → **Devices & Services** → **Add Integration**
2. Search for **Flaschenpost.de** and select it
3. Enter your session cookie (see instructions below)

## How to Retrieve Your Session Cookie

1. Open your web browser and navigate to [flaschenpost.de](https://www.flaschenpost.de)
2. Log in to your account
3. Open your browser's Developer Tools:
   - **Chrome/Edge**: Press `F12` or right-click → **Inspect** → **Application** tab
   - **Firefox**: Press `F12` or right-click → **Inspect** → **Storage** tab → **Cookies**
   - **Safari**: Enable Developer menu first, then press `Cmd+Option+I` → **Storage** tab → **Cookies**
4. Navigate to the **Cookies** section for `flaschenpost.de`
5. Find the cookie that contains the session ID (for me it starts with `fp-retailer-visitor-id`)
6. Copy the entire cookie value (including the cookie name and value, e.g., `fp-retailer-visitor-id=your-cookie-value-here`)
7. Paste this into the integration configuration form

**Note**: The cookie might expire after some time. If the integration stops working, you may need to retrieve a new cookie.
