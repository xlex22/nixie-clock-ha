# Testing and release validation

This document records the automated checks and physical-device validation for the 1.0.0 stable code.

## Automated checks

The repository runs the Home Assistant Marketplace validation action, Home Assistant hassfest validation and the official Home Assistant pytest package.

### Requirements

- Python 3.14.2 or newer.
- The test dependencies in `requirements_test.txt`.

The test environment is pinned to `pytest-homeassistant 2026.12.3`, aligned with Home Assistant Core 2026.12.3. This is the currently tested Core version; older Core releases have not yet been verified. Update the pytest-homeassistant pin together with the Home Assistant version used for testing.

### Run locally

Create and activate a virtual environment, then run:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements_test.txt
python -m pytest -q
```

The GitHub Actions workflow at `.github/workflows/validate.yaml` runs Marketplace validation, Home Assistant hassfest validation and the Python test suite on pushes and pull requests, with a daily scheduled validation.

### Current automated test coverage

- Decoding complete and partial LED, switch and timer response frames.
- Protocol handshake completeness.
- Notification acceptance and rejection of malformed frames.
- LED write input validation.
- Guarded setting transaction order: query current frame, write once, query for readback, and disconnect.
- Time synchronization preserves the three timer values, writes the local date/time, then performs a full three-frame exchange on the same connection.
- Full three-frame status exchange after a setting write, on the same BLE connection.
- Frame-specific queries stop after the requested frame; full queries retain notifications until all three valid response frames arrive.
- No-write behavior when the current frame is missing, rejection of mismatched readback, and notification-before-query ordering.
- Off and all five colour preset byte mappings.
- Preset current-option matching, including Off and custom colour combinations.
- Native light shared on/off state, brightness, HS conversion and byte mapping.
- Digit-light construction leaves Home Assistant's reserved `group` property untouched and retains the existing light unique IDs.

The tests use synthetic protocol data and fake coordinators. They do not connect to a physical clock and do not replace hardware validation.

## Physical-device regression checklist

Before a stable release, repeat the following against the NixTime-W Wendy clock:

1. Discover and configure the clock through Home Assistant Bluetooth.
2. Confirm the full three-frame handshake and the decoded diagnostic values.
3. Confirm all four digit lights appear with the expected names and keep their stable entity IDs.
4. Change each digit's colour individually; confirm the other three colours are retained.
5. Change brightness and confirm it is shared by all four lights.
6. Turn one digit off and confirm all four digits go off; turn a digit on and confirm the shared backlight returns.
7. Apply all five colour presets and confirm the correct four-digit palette and brightness `1`.
8. Apply Off and confirm brightness `0` while the stored four digit colours remain unchanged.
9. Confirm preset selection leaves the backlight animation mode unchanged.
10. Exercise the Home Assistant scene and automation examples.
11. Exercise the switches, all three timer values and 12/24-hour selection.
12. Change a light colour/brightness, a switch and a timer separately. Confirm each physical change applies promptly without pressing Refresh status. Record any delay (the current observed result is almost immediate, with one observation around five seconds).
13. Test Sync time on the clock display; confirm that all timer values remain unchanged and the post-write three-frame exchange completes on the same connection. The observed time-frame RTC fields do not provide usable independent readback of the date/time.
14. Confirm manual Refresh status updates the Last successful refresh timestamp after a complete poll.
15. Restart Home Assistant with the clock available and unavailable; confirm expected setup and recovery behavior.
16. Confirm logs remain quiet during successful writes and surface warnings/errors on communication or verification failures.
17. Confirm a successful setting write completes its full three-frame post-write status exchange on the same connection and that readback matches the edited setting.

## Stable-release checklist

- [x] Automated tests pass in GitHub Actions (47 passed on the 1.0.0-beta.2 candidate).
- [x] Home Assistant hassfest passes.
- [x] Marketplace validation passes without ignored checks.
- [x] Core physical-device regression passed on the release candidate; the beta.2 update was separately checked for the Home Assistant entity compatibility fix.
- [x] Documentation and installation instructions are updated for 1.0.0; the owner confirmed the beta.2 update and Home Assistant restart.
- [ ] The Home Assistant version compatibility range is stated and verified.
- [x] Add an explicit OSI-approved MIT software license.
- [x] Add a GitHub repository description and relevant topics; confirm issues remain enabled.
- [x] Confirm the `v1.0.0` release tag matches the integration manifest version and publish a full GitHub release.
- [ ] Submit the repository to the Home Assistant Marketplace catalog (`hacs/default`) after all catalog checks pass.
- [ ] Confirm the stable package installs cleanly from the intended distribution path.
