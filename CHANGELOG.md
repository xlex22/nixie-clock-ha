# Changelog

## 0.2.1

- Add a 650 ms trailing debounce for brightness and the four colour-group hue/saturation sliders.
- Batch queued slider changes into one LED-frame write per quiet period.
- Keep the Home Assistant slider values responsive with optimistic display updates.
- Continue to query before writing, preserve the current LED-frame reserved bytes and unrelated settings, and query again for readback verification.
- Log failed batches and refresh values from the clock.
- Flush queued LED changes when the integration is unloaded.

## 0.2.0

- Add editable controls for brightness, hue/saturation groups, backlight mode, switch functions and timer settings.
- Group entities under a Home Assistant Nixie Clock device.
- Verify settings writes by querying the clock after the write.
