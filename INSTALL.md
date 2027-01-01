# Installation and test instructions

This guide covers the **1.0.0 stable code** and the **NixTime-W Wendy** clock.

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

1. Open the [My Home Assistant link](https://my.home-assistant.io/redirect/hacs_repository/?owner=xlex22&repository=nixie-clock-ha&category=integration) or use the Marketplace badge in the repository README.
2. If the repository is not yet in the public catalog, choose **Add as custom repository** when prompted. This requires a connected GitHub account and an administrator account in Home Assistant.
3. Open **Settings → Marketplace**, find **Nixie Clock BLE** and select **Install**.
4. Restart Home Assistant if requested.
5. Open **Settings → Devices & services → Add integration**.
6. Search for **Nixie Clock (FFF0 BLE)**.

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

## Updating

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

The **Lighting preset** select provides one Off option and five colour palettes:

| Preset | Appearance |
|---|---|
| Off | Sets shared master brightness to `0`; stored digit colours are unchanged |
| Warm white | Soft, low-saturation white; sets master brightness to `1` |
| Amber | Saturated amber across all four digits; sets master brightness to `1` |
| Ice blue | Cool blue across all four digits; sets master brightness to `1` |
| Ocean gradient | Four related blue/teal shades; sets master brightness to `1` |
| Rainbow | A different hue on each digit; sets master brightness to `1` |

The Off preset changes only the shared brightness byte (index 9) to `0`, without overwriting the four stored colours. Selecting any colour preset writes the four hue/saturation pairs and sets shared master brightness to `1`, the minimum non-zero device value. The backlight animation mode is preserved. If a digit colour is changed after applying a colour preset, the select reports no matching colour preset until all four digit colours match one of the built-in palettes again. When brightness is zero, the select reports **Off**.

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

## Historical changes in 0.4.1

Version 0.4.1 adds the **Off** preset and updates the brightness behavior of the five colour presets. Off writes `0` to the shared master brightness byte without changing the stored colours. A colour preset writes all four hue/saturation pairs and sets master brightness to `1`; the backlight mode is preserved.

The native digit lights are supported directly by Home Assistant scenes and standard light actions. The Lighting preset select can be used in automations with `select.select_option`. The guide above includes examples. The digit-specific entity names, removed raw hue/saturation controls, master brightness, manual refresh button and Last successful refresh sensor from 0.3.1 remain unchanged.

The release also retains the quieter logging introduced during housekeeping: routine BLE timing and slider progress messages are removed.

The pre-write query waits only for the response relevant to each operation:

- LED controls read `0x7F`.
- Switches read `0x16`.
- Timer controls and time sync read `0x99`.

After a setting write, the integration performs the full three-frame exchange on the same BLE connection. LED, switch and timer edits are verified against the edited bytes. Time synchronization preserves the three timer values and completes the full exchange, but the clock's RTC fields do not provide reliable date/time readback. Normal diagnostic refresh also collects all three frames.

The current frame is still read before editing, unrelated bytes in that frame are preserved, and a follow-up query still verifies the change. The coordinator keeps the last reported values for unrelated entity groups instead of clearing them during a partial settings query.

Routine query timing, transaction timing and slider progress messages have been removed. Concise warnings and errors remain for actual BLE or recovery failures.

## Validation record

The owner physically validated version 0.4.1 on January 1, 2027. The Off preset, stored-colour retention, colour preset brightness of `1`, preserved backlight mode and local Nixie-tube icon were all confirmed working. The sequence below is retained as a repeatable regression checklist for future updates.

1. Keep the clock close to the Home Assistant Bluetooth adapter or proxy.
2. Confirm **Nixie Protocol handshake** reports `true`.
3. Confirm the four lights are named **Hour first digit**, **Hour second digit**, **Minute first digit** and **Minute second digit**.
4. Change one digit's colour and confirm the other three digits retain their colours.
5. Adjust brightness from one digit and confirm that the shared master brightness changes for all four lights.
6. Turn one digit off and confirm that the clock's shared backlight turns off for all digits; turn it back on and confirm all digits illuminate.
7. Confirm the Group 1–4 hue/saturation number entities are no longer loaded, while **Brightness** and **Backlight mode** remain.
8. Press **Refresh status** and confirm the **Last successful refresh** timestamp updates.
9. Test a switch, a timer and time synchronization.
10. Select **Off** and confirm all four lights turn off while their stored colours remain unchanged.
11. Select a colour preset and confirm all four colours update, brightness becomes `1`, and the backlight mode remains unchanged.
12. Create and activate a Home Assistant scene containing the four digit lights.
13. Test an automation action using both `light.turn_on` and `select.select_option`.
14. Check **Settings → System → Logs** only if a control fails or the handshake is incomplete.

Routine successful operations no longer produce query, transaction or slider progress messages. When reporting a failure, copy the concise Nixie warning/error message from the log.

## Troubleshooting

- **Controls missing:** confirm the integration files were updated successfully, then perform a full Home Assistant restart. Keep the existing config entry; do not remove and re-add the integration.
- **LED control fails:** stop adjusting sliders and copy the Nixie error message from the Home Assistant log.
- **A write is not confirmed:** the integration checks the relevant frame after writing. Do not repeatedly retry the same setting.
- **Clock not discovered:** make sure it is powered on and nearby. A Bluetooth proxy may be needed if it is out of range.
- **Connection or handshake fails:** check Home Assistant logs and ensure a phone app is not holding the BLE connection.

When reporting a problem, include your Home Assistant Core version, install method, Bluetooth adapter/proxy details and the relevant warning/error message. Remove Bluetooth addresses and other personal information before posting logs publicly.

## Uninstallation

1. Remove the integration from **Settings → Devices & services**.
2. Remove `/config/custom_components/nixie_clock/` if installed manually.
3. Restart Home Assistant.
