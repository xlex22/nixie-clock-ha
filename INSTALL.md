# Installation and test instructions

This guide covers version **0.4.0** and the **NixTime-W Wendy** clock.

## Identifying the clock

The model name supplied from the product box is **NixTime-W Wendy**.

| Front view | Rear / power connection |
|---|---|
| ![NixTime-W Wendy front view](docs/images/nixie-clock-front.webp) | ![Rear of the clock with its circuit board and power connection](docs/images/nixie-clock-rear.webp) |

| Internal tube / PCB detail | Additional internal detail |
|---|---|
| ![Close-up of tubes and internal PCB](docs/images/nixie-clock-internal-detail.webp) | ![Internal detail through the transparent enclosure](docs/images/nixtime-w-model-detail.webp) |

### WeChat Mini Program

The clock is also associated with a companion **WeChat Mini Program (小程序)** for phone-based control/configuration. This integration communicates directly with the clock over Bluetooth Low Energy (BLE); the WeChat Mini Program does not need to remain open for Home Assistant control. Use the applet entry or QR code supplied with the clock to access the manufacturer's phone interface.

## Requirements

- Home Assistant with Bluetooth support.
- Bluetooth coverage between Home Assistant (or a Bluetooth proxy) and the clock.
- A compatible clock advertising as `NIXIE` and exposing service `FFF0` and characteristic `FFF1`.

## Installation

### Home Assistant Marketplace (Home Assistant 2026.11 and newer)

1. Open **Settings → Marketplace**.
2. Select **Add from link**.
3. Enter `https://github.com/xlex22/nixie-clock-ha`.
4. Select **Add**. Choose **Integration** if prompted.
5. Open the repository entry in Marketplace and select **Install**.
6. Restart Home Assistant if requested.
7. Open **Settings → Devices & services → Add integration**.
8. Search for **Nixie Clock (FFF0 BLE)**.

### HACS (Home Assistant 2026.10 and older)

1. Open **HACS**.
2. Open the upper-right menu and select **Custom repositories**.
3. Add `https://github.com/xlex22/nixie-clock-ha`.
4. Select **Integration** as the category and add the repository.
5. Find **Nixie Clock BLE** in HACS and download it.
6. Restart Home Assistant.
7. Open **Settings → Devices & services → Add integration**.
8. Search for **Nixie Clock (FFF0 BLE)**.

### Manual installation

1. Download the repository using **Code → Download ZIP**.
2. Extract the archive.
3. Copy the repository's `custom_components/nixie_clock` directory into your Home Assistant configuration directory.
4. Confirm the final path is `/config/custom_components/nixie_clock/manifest.json`.
5. Restart Home Assistant and open **Settings → Devices & services → Add integration**.

## Updating to 0.4.0

Update the repository in Marketplace or HACS and restart Home Assistant. For manual installation, replace the existing `custom_components/nixie_clock` folder with the new version, then restart. Keep the existing config entry; do not remove and re-add the integration.

## Available controls

### Native lighting

Four native Home Assistant light entities represent the four clock digits:

- **Hour first digit**
- **Hour second digit**
- **Minute first digit**
- **Minute second digit**

Each supports hue and saturation through the standard light interface. Brightness is one shared master value on the clock, so adjusting brightness or turning off one digit affects all four digits.

The eight raw hue/saturation number controls have been removed because the native lights now provide colour editing. The master **Brightness** number (0–255), **Backlight mode** select and new **Lighting preset** select remain available.

After restarting Home Assistant, the eight hue/saturation number entities will no longer be created. If their old entity-registry entries remain visible as unavailable, remove those obsolete entries from **Settings → Devices & services → Entities**.



## Presets, scenes and automations

The **Lighting preset** select provides five built-in colour palettes:

| Preset | Appearance |
|---|---|
| Warm white | Soft, low-saturation white |
| Amber | Saturated amber across all four digits |
| Ice blue | Cool blue across all four digits |
| Ocean gradient | Four related blue/teal shades |
| Rainbow | A different hue on each digit |

Presets change only the four hue/saturation pairs. The current master brightness and backlight animation mode are preserved. If the user changes a digit after applying a preset, the select reports no matching preset until the four digit colours match one of the built-in palettes again.

### Home Assistant scenes

Create a scene in **Settings → Automations & scenes → Scenes** and add the four Nixie digit lights. Set each digit's colour and save the scene. Home Assistant stores and restores the native light states, including each digit's hue/saturation and the shared brightness state. Because the clock has one master brightness value, all four lights share the same on/off state; scenes cannot switch individual digits off independently.

### Home Assistant automations

Automations can call the standard light action for individual digits or select a complete preset. Replace the placeholder entity IDs below with the IDs shown in your Home Assistant instance.

Apply a preset:

```yaml
action: select.select_option
target:
  entity_id: YOUR_NIXIE_LIGHTING_PRESET_SELECT
data:
  option: Rainbow
```

Set an individual digit:

```yaml
action: light.turn_on
target:
  entity_id: YOUR_NIXIE_HOUR_FIRST_DIGIT_LIGHT
data:
  hs_color:
    - 35
    - 85
```

### Clock functions

- **Hour format** — 24-hour or 12-hour.
- **Mute**, **Blinking colon** and **Remote control lock**.
- **Timed power-off**, **Timed power-on** and **Alarm** enable switches.
- **Power-off time**, **Power-on time** and **Alarm time**.
- **Sync time** button.

## What's changed in 0.4.0

Version 0.4.0 adds the **Lighting preset** select with Warm white, Amber, Ice blue, Ocean gradient and Rainbow. Presets update the eight hue/saturation bytes for all four digits as one debounced LED-frame batch. They preserve the current master brightness and backlight mode.

The native digit lights are supported directly by Home Assistant scenes and standard light actions. The Lighting preset select can be used in automations with `select.select_option`. The guide above includes examples. The digit-specific entity names, removed raw hue/saturation controls, master brightness, manual refresh button and Last successful refresh sensor from 0.3.1 remain unchanged.

The release also retains the quieter logging introduced during housekeeping: routine BLE timing and slider progress messages are removed.

The per-frame query path retained from 0.2.4 waits only for the response relevant to each operation:

- LED controls read and verify `0x7F`.
- Switches read and verify `0x16`.
- Timer controls and time sync read and verify `0x99`.
- Normal diagnostic refresh still collects all three frames.

The current frame is still read before editing, unrelated bytes in that frame are preserved, and a follow-up query still verifies the change. The coordinator keeps the last reported values for unrelated entity groups instead of clearing them during a partial settings query.

Routine query timing, transaction timing and slider progress messages have been removed. Concise warnings and errors remain for actual BLE or recovery failures.

## First test after updating

The owner has confirmed that the 0.3.0 native lighting interface works as expected. The owner has confirmed the 0.3.1 digit names, simplified controls, manual refresh button and timestamp sensor. Version 0.4.0's preset selection and scene/automation workflows require validation after updating.

1. Keep the clock close to the Home Assistant Bluetooth adapter or proxy.
2. Confirm **Nixie Protocol handshake** reports `true`.
3. Confirm the four lights are named **Hour first digit**, **Hour second digit**, **Minute first digit** and **Minute second digit**.
4. Change one digit's colour and confirm the other three digits retain their colours.
5. Adjust brightness from one digit and confirm that the shared master brightness changes for all four lights.
6. Turn one digit off and confirm that the clock's shared backlight turns off for all digits; turn it back on and confirm all digits illuminate.
7. Confirm the Group 1–4 hue/saturation number entities are no longer loaded, while **Brightness** and **Backlight mode** remain.
8. Press **Refresh status** and confirm the **Last successful refresh** timestamp updates.
9. Test a switch, a timer and time synchronization.
10. Select each preset and confirm all four digit colours change together while brightness and backlight mode stay the same.
11. Create and activate a Home Assistant scene containing the four digit lights.
12. Test an automation action using both `light.turn_on` and `select.select_option`.
13. Check **Settings → System → Logs** only if a control fails or the handshake is incomplete.

Routine successful operations no longer produce query, transaction or slider progress messages. When reporting a failure, copy the concise Nixie warning/error message from the log.

## Troubleshooting

- **Controls missing:** confirm the installed version is 0.4.0 and restart Home Assistant after the update.
- **LED control fails:** stop adjusting sliders and copy the Nixie error message from the Home Assistant log.
- **A write is not confirmed:** the integration checks the relevant frame after writing. Do not repeatedly retry the same setting.
- **Clock not discovered:** make sure it is powered on and nearby. A Bluetooth proxy may be needed if it is out of range.
- **Connection or handshake fails:** check Home Assistant logs and ensure a phone app is not holding the BLE connection.

When reporting a problem, include your Home Assistant Core version, install method, Bluetooth adapter/proxy details and the relevant warning/error message. Remove Bluetooth addresses and other personal information before posting logs publicly.

## Uninstallation

1. Remove the integration from **Settings → Devices & services**.
2. Remove `/config/custom_components/nixie_clock/` if installed manually.
3. Restart Home Assistant.
