## 1.0.0 — Stable

- Complete the full three-frame status exchange after settings writes and time synchronization on the same BLE connection.
- Retain edited-byte readback verification for LED, switch and timer settings; preserve all three timer values during time synchronization.
- Fix Home Assistant compatibility by leaving the reserved entity `group` attribute untouched while preserving all four digit-light unique IDs.
- Add regression coverage for BLE notification cleanup, connection failure handling, recovery after a failed poll, time synchronization and digit-light entity construction.
- Declare the integration as a Home Assistant device with Bluetooth connectivity metadata.
- Add MIT licensing and the repository metadata required for Marketplace validation.
- Validation: 47 Python tests passed; Home Assistant hassfest and HACS Marketplace validation passed.
- Physical validation: the owner confirmed the feature regression on the release-candidate build and verified that the 1.0.0-beta.2 update resolves the Home Assistant entity warning without changing the existing light entities.





## 0.4.1

- Add an Off lighting preset that sets the shared master brightness byte to `0` without changing the stored digit colours.
- Make each colour preset set shared master brightness to `1` while updating all four hue/saturation pairs in one debounced LED-frame batch.
- Preserve the existing backlight animation mode when applying Off or a colour preset.
- Add a local Nixie-tube integration icon under `custom_components/nixie_clock/brand/` for Home Assistant 2026.3 and newer.


## 0.4.0

- Add a Lighting preset select with Warm white, Amber, Ice blue, Ocean gradient and Rainbow palettes.
- Apply all four digit hue/saturation pairs through one debounced LED-frame batch.
- Preserve the current master brightness and backlight animation mode when applying presets.
- Document native Home Assistant scene support through the four digit lights.
- Document automation examples using the standard `light.turn_on` and `select.select_option` actions.
- Retain the 0.3.1 digit names, simplified number controls, manual refresh and last-refresh diagnostics.


## 0.3.1

- Rename the four native light entities to Hour first digit, Hour second digit, Minute first digit and Minute second digit.
- Preserve the existing light unique IDs so entity registry entries remain stable.
- Remove the eight raw hue/saturation number entities; retain the shared Brightness number control.
- Add a manual Refresh status button that requests a coordinator refresh.
- Add a diagnostic Last successful refresh timestamp sensor.
- Keep the existing five-minute automatic refresh, guarded BLE writes, verification and shared brightness behavior.


## 0.3.0

- Add four native Home Assistant HS light entities, one for each independently coloured LED group.
- Expose the clock's shared master brightness through each group light; document that brightness and off state are shared across the four groups.
- Route native light colour/brightness changes, numeric slider updates and the backlight-mode select through one debounced LED-frame batch.
- Keep raw-byte number controls available for advanced adjustments.
- Remove routine BLE query and settings-write timing logs.
- Remove per-slider debug/info messages so ordinary adjustments do not fill Home Assistant logs.
- Retain concise warnings and errors for notification shutdown, failed writes and failed recovery refreshes.


## 0.2.4

- LED setting writes now require only the LED response frame (`0x7F`), not all three status frames.
- Switch setting writes require only the switch response frame (`0x16`).
- Timer/time writes require only the time response frame (`0x99`).
- Follow-up verification waits only for the frame being edited.
- Merge a partial fresh frame into existing coordinator data, retaining unrelated entity states.
- Add per-phase query timing for notification subscription, query write, response wait and notification shutdown.
- Keep the full three-frame query for normal diagnostics refresh.

## 0.2.3

- Add timing logs for BLE lock wait, connection, initial query, GATT write, verification query, disconnect and total transaction duration.
- Log the duration and completeness of each three-frame status query.
- Keep the 0.2.2 asyncio trailing-debounce and batched LED write behavior unchanged.

## 0.2.2

- Replace the callback-based LED slider debounce timer with a cancellable asyncio task.
- Keep trailing-edge 650 ms debounce and batch queued slider changes into one LED-frame write.
- Preserve the existing query/write/readback verification and reserved-byte handling.
- Add an INFO log when a slider batch starts and traceback logging for failures.

## 0.2.1

- Add a 650 ms trailing debounce for brightness and the four colour-group hue/saturation sliders.
- Batch queued slider changes into one LED-frame write per quiet period.
- Keep the Home Assistant slider values responsive with optimistic display updates.
- Continue to query before writing, preserve the current LED-frame reserved bytes and unrelated settings, and query again for readback verification.
- Log failed batches and refresh values from the clock.

## 0.2.0

- Add editable controls for brightness, hue/saturation groups, backlight mode, switch functions and timer settings.
- Group entities under a Home Assistant Nixie Clock device.
- Verify settings writes by querying the clock after the write.
