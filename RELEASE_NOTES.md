# Nixie Clock 1.0.0

The first stable release of the Home Assistant BLE integration for the NixTime-W Wendy Nixie clock.

## Highlights

- Four native Home Assistant HS light entities for the four digit backlights, with independent digit colours and the device's shared master brightness/on-off behavior.
- Built-in lighting presets: Off, Warm white, Amber, Ice blue, Ocean gradient and Rainbow.
- Native Home Assistant scene and automation support.
- Switch, clock-format, alarm, timed power-on and timed power-off controls.
- Manual status refresh, last-successful-refresh diagnostics and time synchronization.
- Guarded BLE writes that preserve unrelated frame bytes and verify LED, switch and timer changes.
- A complete three-frame status exchange after settings writes and time synchronization on the same BLE connection.
- Home Assistant compatibility fix for the reserved entity `group` attribute, with existing digit-light unique IDs preserved.

## Compatibility and limitations

The physically validated device is the NixTime-W Wendy with four IN-12 tubes and RGB backlighting. Other visually similar clocks are not confirmed compatible; they must expose the same BLE advertisement, service, characteristic and frame protocol.

The clock uses one global backlight brightness value, so the four digit lights share brightness and on/off state. Time synchronization preserves all three timer values. The clock's RTC readback is not reliable, so confirm the displayed time on the physical clock after synchronization.

The integration communicates over BLE. Its infrared remote receiver is not controlled by this release.

## Installation

See [INSTALL.md](INSTALL.md) for Marketplace, HACS and manual installation instructions. Until the repository is accepted into the public Marketplace catalog, users can add it using the repository link as a custom repository.

## Validation

- 47 automated Python tests passed.
- Home Assistant hassfest passed.
- HACS Marketplace validation passed all 10 checks.
- Physical regression testing was completed by the device owner on the release-candidate build. The beta.2 update was also checked to confirm that the Home Assistant compatibility warning was resolved without changing existing light entities.
