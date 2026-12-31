# Nixie Clock BLE for Home Assistant

A Home Assistant custom integration for the **NixTime-W Wendy** Nixie clock, using Bluetooth Low Energy (BLE).

**Model identification:** the model name is transcribed from the product box as **NixTime-W Wendy**.

## Clock photos

| Front view | Rear / power connection |
|---|---|
| ![NixTime-W Wendy front view, with four illuminated tubes](docs/images/nixie-clock-front.webp) | ![Rear of the clock showing its circuit board and power connection](docs/images/nixie-clock-rear.webp) |

| Internal tube / PCB detail | Additional internal detail |
|---|---|
| ![Close-up of the tubes and internal PCB](docs/images/nixie-clock-internal-detail.webp) | ![Close-up detail through the transparent enclosure](docs/images/nixtime-w-model-detail.webp) |

## Companion WeChat Mini Program

The clock is also associated with a companion **WeChat Mini Program (小程序)** for phone-based control/configuration. This Home Assistant integration communicates directly with the clock over BLE. The WeChat Mini Program does not need to remain open for Home Assistant to read or change the clock settings.

## Features

- Connects through Home Assistant Bluetooth using the BLE retry connector.
- Queries and decodes the observed LED, switch and time frames.
- Groups the integration's entities under one **Nixie Clock** device in Home Assistant.
- Exposes diagnostics for protocol handshake and clock-reported settings.
- Provides an explicit **Sync time** button.
- Adds editable controls for LED brightness, four colour groups (hue and saturation), backlight mode, 12/24-hour format, mute, colon blink, remote lock, timer/alarm enable flags, and three timer times.
- Preserves unrelated settings and reserved bytes when writing.
- Verifies settings with a follow-up query.

## Version 0.2.2 — slider debounce fix

Version 0.2.1's LED slider scheduling did not trigger a write reliably on the first physical test. In 0.2.2, the debounce scheduler has been replaced with a cancellable asyncio task:

- Every slider movement updates the optimistic Home Assistant value and resets a 650 ms quiet-period timer.
- When the timer expires, all queued brightness and colour-group changes are combined into one LED-frame write.
- Changes arriving during an in-flight batch are kept for a subsequent batch rather than cancelling the active BLE operation.
- The existing query → write → query/readback verification remains in place.
- An informational log entry is emitted when a batch starts, and failures include a traceback to help diagnose the problem.

The new scheduler has not yet been confirmed on the physical clock. See the 0.2.2 test steps in [INSTALL.md](INSTALL.md).

## Tested status

The owner has tested version 0.2.0 with a NixTime-W Wendy clock:

- Diagnostic entities populated with settings matching the physical clock.
- Time synchronization worked.
- Switches, selectors, brightness, colour groups and timer controls worked.

Version 0.2.1 did not trigger LED slider writes in the first physical test. Version 0.2.2 replaces its timer scheduling mechanism and adds logging to make the next test diagnosable. Discrete switches and selections remain on their previously working immediate-write path.

## BLE compatibility

The tested clock advertises as `NIXIE` and exposes:

- Service: `0000fff0-0000-1000-8000-00805f9b34fb`
- Characteristic: `0000fff1-0000-1000-8000-00805f9b34fb`
- Query frame: `23000000000000000000000000E8`

Protocol reference: [WangZhiYao/Amber](https://github.com/WangZhiYao/Amber).

## Installation

- **Home Assistant 2026.11 and newer:** install from the built-in **Settings → Marketplace** using **Add from link** and repository URL `https://github.com/xlex22/nixie-clock-ha`.
- **Home Assistant 2026.10 and older:** add this as a custom Integration repository in HACS.
- Manual installation is also documented.

See [INSTALL.md](INSTALL.md) for step-by-step installation and updates. See [CHANGELOG.md](CHANGELOG.md) for release notes.

## Safety and limitations

All edits are real BLE writes. Normal settings writes query the clock first, preserve unrelated/reserved bytes, and check the clock's follow-up report. Change one value at a time when testing a new firmware/model. If a write is not reflected in the follow-up report, the integration raises an error instead of silently treating the request as successful.

The clock's observed RTC readback fields were zero, so verify time sync on the physical display rather than relying on RTC readback.

## License

No license has been assigned. Until one is added, standard copyright restrictions apply. The Amber project is a protocol reference and is not the author of this integration.
