# Nixie Clock BLE for Home Assistant

A Home Assistant custom integration for the **NixTime-W Wendy** Nixie clock, using Bluetooth Low Energy (BLE).

**Model identification:** the model name is transcribed from the product box as **NixTime-W Wendy**.

## Hardware identification and variant compatibility

### Confirmed hardware

The physical unit used for development is labelled **NixTime-W Wendy** on its product box. It is a four-digit clock fitted with **four IN-12 Nixie tubes** and RGB illumination.

A retailer listing for product code **NixTime-W** describes the corresponding product family as a four-tube IN-12 RGB Nixie clock, powered from **5 V over USB-C**, with a multi-button **IR remote control** supplied. This is useful corroboration for the external model/features, but it is a reseller listing rather than an OEM schematic or a controller-board revision document: [NixTime-W product listing (IQ Electric)](https://www.iqelectric.ro/accesorii-pc-retelistica/ceas-cu-tuburi-nixie-cu-cutie-w.html).

The clock also has an onboard **infrared receiver** for its handheld remote. The current Home Assistant integration communicates over BLE only; it does not decode IR signals or send commands through the IR receiver. IR operation is therefore separate from the BLE functionality documented here.

### BLE controller/module identification

The close-up's layout is a strong visual match for a compact **ECB02-family BLE-to-UART transparent-serial module**, rather than a bare Bluetooth SoC mounted directly on the clock PCB. The four connection pads, 16-pin SOP/SOIC-style IC and adjacent crystal match product photographs of the ECB01/ECB02-style serial module family. The closest documented reference found is **ECIOT's ECB02C** BLE serial-transmission module. This is a likely family identification, not a confirmed exact module SKU: the supplied clock photograph does not make a full module marking or revision legible.

The reference ECB02C datasheet describes a BLE serial transparent-transmission device that interfaces to a host MCU over UART. It specifies a **3.3 V** module supply and a **16 MHz, 10 ppm, 9 pF passive crystal**. A visually matching reseller module photograph labels the four pads **3V3, RXD, TXD and GND** and shows a crystal marked **16.000 MHz**. This supports correcting the earlier tentative 24/32 MHz estimate: the matching reference design uses 16 MHz. Sources: [ECIOT ECB02C datasheet (PDF)](https://eciot.cn/download/ecb02/ECB02C-Datasheet-V1.0.pdf), [ECB01/ECB02-style module product photograph](https://www.ruten.com.tw/item/show?22523772569774).

The ECB02C datasheet documents configurable BLE service and characteristic UUIDs. Its documented defaults are service `FFF0`, read characteristic `FFF1` and write characteristic `FFF2`. The clock under test advertises as `NIXIE`; its observed integration endpoint is `FFF1`, with the clock's own query/status frames described below. That difference is consistent with device-vendor configuration or firmware customization, and is another reason not to assume every off-the-shelf ECB02 module is interchangeable without testing. The datasheet also describes AT commands for configuring the module, but no AT commands have been sent to the clock in this project.

The exact radio SoC inside the photographed module remains **unconfirmed**. A short top-side marking such as `02` is not sufficient to distinguish among possible BLE silicon families, and the ECB02C documentation identifies the module/interface rather than establishing that this photographed board uses a CH9141, KT6368A, AC632N/JL or another particular die. The README therefore identifies the likely module family and UART role without guessing the underlying SoC.

The experimentally confirmed BLE identity for this clock is its **configured protocol profile**:

- Advertised local name: `NIXIE`
- GATT service: `0000fff0-0000-1000-8000-00805f9b34fb`
- Integration's observed GATT characteristic: `0000fff1-0000-1000-8000-00805f9b34fb`
- Query frame: `23000000000000000000000000E8`
- Expected 14-byte status frames: LED `0x7F` (footer `0x55`), switch `0x16` (footer `0xE9`), and time/timers `0x99` (footer `0x66`).


### Which variants may work?

The physically validated target is the **NixTime-W Wendy** unit described above. Other clocks should be treated as *candidate-compatible*, not confirmed-compatible, even if they also use IN-12 tubes, an acrylic enclosure, RGB lighting or a similar IR remote.

A candidate variant is worth testing when it exposes the same `NIXIE` BLE advertisement, FFF0 service and FFF1 characteristic, and responds to the query with the same three 14-byte frame types and semantics. For this integration's current four-light model, it must also implement the four colour-group values and shared master-brightness byte as described above. Matching only the tube type or product appearance is not enough to establish compatibility; different controller boards or firmware revisions may use a different BLE protocol.

Before listing another model as supported, its complete BLE handshake and read/write/readback behavior must be tested. Please provide the model/box label, a clear photograph of both sides of the BLE module (with the IC top marking in focus), and a BLE service/characteristic scan when assessing another variant.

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

## Tested status

The owner has physically confirmed that versions 0.3.0, 0.3.1, 0.4.0 and 0.4.1 work as expected. The 0.4.1 Off preset, minimum-brightness behavior for colour presets and Nixie-tube icon were physically tested and confirmed on January 1, 2027.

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

See [INSTALL.md](INSTALL.md) for step-by-step installation and updates, [TESTING.md](TESTING.md) for automated and hardware validation, and [CHANGELOG.md](CHANGELOG.md) for release notes.

## Proposed development order

| Version | Main improvement |
| ------- | ---------------- |
| 0.2.1 | Slider debounce and batched writes |
| 0.3.0 | Native lighting interface and colour groups |
| 0.3.1 | Diagnostics and manual refresh (implemented; physically validated) |
| 0.4.0 | Presets, scenes and automation support (implemented; physically validated) |
| 0.4.1 | Off preset, preset brightness behavior and integration icon (implemented; physically validated) |
| 1.0.0 | Automated tests, compatibility review, documentation and stable release (in progress) |

All feature milestones through 0.4.1 have been physically confirmed. The 1.0.0 milestone is now in progress: automated protocol/entity tests, continuous validation, compatibility review and final documentation. A stable release will follow once these checks and remaining release decisions are complete.

## Safety and limitations

All edits are real BLE writes. Settings writes query the clock for the relevant frame, preserve unrelated/reserved bytes in that frame, and verify the changed bytes with a follow-up query. The full three-frame read is retained for normal diagnostic refreshes. If a write is not reflected in the follow-up report, the integration raises an error rather than silently treating the request as successful.

The clock's observed RTC readback fields were zero, so verify time sync on the physical display rather than relying on RTC readback.

## License

No license has been assigned. Until one is added, standard copyright restrictions apply. The Amber project is a protocol reference and is not the author of this integration.
