# Nixie Clock BLE for Home Assistant

A Home Assistant custom integration for the **NixTime-W Wendy** Nixie clock, using Bluetooth Low Energy (BLE).

**Model identification:** the model name is transcribed from the product box as **NixTime-W Wendy**.

## Hardware identification and variant compatibility

### Confirmed hardware

The physical unit used for development is labelled **NixTime-W Wendy** on its product box. It is a four-digit clock fitted with **four IN-12 Nixie tubes** and RGB illumination.

A retailer listing for product code **NixTime-W** describes the corresponding product family as a four-tube IN-12 RGB Nixie clock, powered from **5 V over USB-C**, with a multi-button **IR remote control** supplied. This is useful corroboration for the external model/features, but it is a reseller listing rather than an OEM schematic or a controller-board revision document: [NixTime-W product listing (IQ Electric)](https://www.iqelectric.ro/accesorii-pc-retelistica/ceas-cu-tuburi-nixie-cu-cutie-w.html).

The clock also has an onboard **infrared receiver** for its handheld remote. The current Home Assistant integration communicates over BLE only; it does not decode IR signals or send commands through the IR receiver. IR operation is therefore separate from the BLE functionality documented here.

### BLE controller/module identification

The BLE daughterboard fitted to the tested clock has been identified as an **ECB02-family BLE-to-UART transparent-serial module**. The closest available manufacturer documentation is **ECIOT's ECB02C** BLE serial-transmission module. The exact module SKU and board revision have not yet been established.

The ECB02C datasheet describes a BLE serial transparent-transmission device that interfaces to a host MCU over UART. It specifies a **3.3 V** module supply and a **16 MHz, 10 ppm, 9 pF passive crystal**. These are specifications of the ECB02C reference design; confirm the exact module revision before assuming every electrical detail is identical. Source: [ECIOT ECB02C datasheet (PDF)](https://eciot.cn/download/ecb02/ECB02C-Datasheet-V1.0.pdf).

The ECB02C datasheet documents configurable BLE service and characteristic UUIDs. Its documented defaults are service `FFF0`, read characteristic `FFF1` and write characteristic `FFF2`. The clock under test advertises as `NIXIE`; its observed integration endpoint is `FFF1`, with the clock's own query/status frames described below. This is consistent with device-vendor configuration or firmware customization, and is another reason not to assume every off-the-shelf ECB02 module is interchangeable without testing. The datasheet also describes AT commands for configuring the module, but no AT commands have been sent to the clock in this project.

The exact radio SoC inside the ECB02-family module remains **unconfirmed**. A short top-side marking such as `02` is not sufficient to distinguish among possible BLE silicon families. The ECB02C documentation identifies the module/interface, but does not establish whether the radio silicon is a CH9141, KT6368A, AC632N/JL or another particular die.

The experimentally confirmed BLE identity for this clock is its **configured protocol profile**:

- Advertised local name: `NIXIE`
- GATT service: `0000fff0-0000-1000-8000-00805f9b34fb`
- Integration's observed GATT characteristic: `0000fff1-0000-1000-8000-00805f9b34fb`
- Query frame: `23000000000000000000000000E8`
- Expected 14-byte status frames: LED `0x7F` (footer `0x55`), switch `0x16` (footer `0xE9`), and time/timers `0x99` (footer `0x66`).


### Which variants may work?

The physically validated target is the **NixTime-W Wendy** unit described above. Other clocks should be treated as *candidate-compatible*, not confirmed-compatible, even if they also use IN-12 tubes, an acrylic enclosure, RGB lighting or a similar IR remote.

A candidate variant is worth testing when it exposes the same `NIXIE` BLE advertisement, FFF0 service and FFF1 characteristic, and responds to the query with the same three 14-byte frame types and semantics. For this integration's current four-light model, it must also implement the four colour-group values and shared master-brightness byte as described above. Matching only the tube type or product appearance is not enough to establish compatibility; different controller boards or firmware revisions may use a different BLE protocol.

Before listing another model as supported, its complete BLE handshake and read/write/readback behavior must be tested. Record the model/box label and a BLE service/characteristic scan when assessing another variant.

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
- Exposes diagnostics for protocol handshake, clock-reported settings and last successful refresh time.
- Provides **Refresh status** and **Sync time** buttons.
- Adds four native Home Assistant HS light entities for the clock digits: Hour first digit, Hour second digit, Minute first digit and Minute second digit.
- Provides built-in **Lighting preset** choices, including **Off**, while retaining native digit lights and the shared brightness/backlight controls.
- Supports native Home Assistant scenes and automations through standard light and select actions.
- Retains 12/24-hour format, mute, colon blink, remote lock, timer/alarm enable flags, and three timer times.
- Preserves unrelated settings and reserved bytes when writing.
- Verifies settings with a follow-up query.

## Version 1.0.0 — stable

Version 1.0.0 consolidates the BLE protocol, native digit lights, presets, scenes/automation support, diagnostics and release-readiness fixes. Settings writes and time synchronization complete a full three-frame status exchange on the same BLE connection before disconnecting. LED, switch and timer edits retain edited-byte readback verification. Time synchronization preserves all three timer values; because the clock's RTC fields do not provide reliable readback, users should confirm the displayed time physically.

Validation passed: 47 Python tests, Home Assistant hassfest and HACS Marketplace validation. The owner confirmed the physical feature regression on the release-candidate build and verified that the beta.2 compatibility update removes the reserved-attribute warning while retaining the four existing digit-light entities. The v1.0.0 GitHub release is published. Inclusion in the public Marketplace catalog requires a separate pull request to HACS's `default` repository; until that is accepted, users can add this repository by link as a custom repository.

## Version 0.4.1 — preset brightness and integration icon

Version 0.4.1 adds an **Off** option to the Lighting preset select. It sets the clock's shared master brightness byte to `0` and leaves all four stored colours unchanged. Selecting any colour preset now updates all four hue/saturation pairs and sets master brightness to `1`, ensuring the selected colours are visible at the clock's minimum non-zero brightness. The backlight animation mode is preserved.

The integration now includes a local Nixie-tube brand icon in `custom_components/nixie_clock/brand/`, using Home Assistant's custom-integration branding location. The four digit lights remain native Home Assistant light entities and continue to work with scenes and standard light/automation actions.

Version 0.3.1's digit names, simplified controls, manual refresh button and last-refresh diagnostic remain unchanged. The five-minute polling, guarded BLE writes, readback verification, shared-brightness behavior and quiet routine logging are retained.

- LED settings writes wait for and verify the LED frame (`0x7F`) only.
- Switch settings writes wait for and verify the switch frame (`0x16`) only.
- Timer/time writes wait for and verify the time frame (`0x99`) only.
- The full three-frame refresh remains unchanged.
- Current frame bytes and unrelated/reserved settings are still preserved.
- Routine successful polls, writes and slider adjustments no longer emit timing or progress logs. Warnings and errors remain for actual communication or recovery problems.

A setting is still written only after the relevant current frame has been received, and the changed bytes are checked against the relevant follow-up response.

After each setting write, the integration performs a complete three-frame status exchange on the same BLE connection and verifies the edited frame before reporting success. Time synchronization follows the same connection pattern: it preserves the three timer values, writes the current local date/time and performs a full three-frame exchange before disconnecting. The clock's RTC fields are not reliable readback, so the post-write time frame confirms completion of the exchange but cannot independently verify the written date/time. The owner has physically tested prompt setting application across lights, switches and timers: updates are now almost immediate, with one observed delay of approximately five seconds. The exact firmware or BLE-bridge mechanism behind the improvement remains unconfirmed.

## Tested status

The owner has physically confirmed that versions 0.3.0, 0.3.1, 0.4.0 and 0.4.1 work as expected. The 0.4.1 Off preset, minimum-brightness behavior for colour presets and Nixie-tube icon were physically tested and confirmed on January 1, 2027.

## BLE compatibility

The tested clock advertises as `NIXIE` and exposes:

- Service: `0000fff0-0000-1000-8000-00805f9b34fb`
- Characteristic: `0000fff1-0000-1000-8000-00805f9b34fb`
- Query frame: `23000000000000000000000000E8`

Protocol reference: [WangZhiYao/Amber](https://github.com/WangZhiYao/Amber).

## Installation

[![Open in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=xlex22&repository=nixie-clock-ha&category=integration)

The link opens this repository in the appropriate installer for your Home Assistant version:

- **Home Assistant 2026.11 and newer:** the built-in **Settings → Marketplace**.
- **Home Assistant 2026.10 and older:** HACS.

The repository is not yet in the public Marketplace catalog. Until it is listed there, the first install is handled as a custom repository. In the built-in Marketplace, this requires a connected GitHub account and an administrator to add the repository.

Manual installation is also available.

See [INSTALL.md](INSTALL.md) for step-by-step installation and updates, [TESTING.md](TESTING.md) for automated and hardware validation, and [CHANGELOG.md](CHANGELOG.md) for release notes.

## Proposed development order

| Version | Main improvement |
| ------- | ---------------- |
| 0.2.1 | Slider debounce and batched writes |
| 0.3.0 | Native lighting interface and colour groups |
| 0.3.1 | Diagnostics and manual refresh (implemented; physically validated) |
| 0.4.0 | Presets, scenes and automation support (implemented; physically validated) |
| 0.4.1 | Off preset, preset brightness behavior and integration icon (implemented; physically validated) |
| 1.0.0 | Stable source: protocol, entity, physical regression and compatibility checks completed |

Feature milestones through 0.4.1 and the 1.0.0 release-candidate regression have been physically confirmed. The beta.2 update was installed and checked against the Home Assistant reserved-attribute warning. GitHub release/tag publication and submission to the public Marketplace catalog remain separate distribution steps.

## Safety and limitations

All edits are real BLE writes. Settings writes query the clock for the relevant frame, preserve unrelated/reserved bytes in that frame, and verify the changed bytes with a follow-up query. The full three-frame read is retained for normal diagnostic refreshes. If a write is not reflected in the follow-up report, the integration raises an error rather than silently treating the request as successful.

The clock's observed RTC readback fields were zero, so verify time sync on the physical display rather than relying on RTC readback.

## License

This integration is distributed under the **MIT License**. See [LICENSE](LICENSE) for the full text.

The Amber project is a protocol reference and is not the author of this integration.
