# Tuya Beacon Lights for Home Assistant

[Русский](README.md) · [MIT](LICENSE)

A local light entity for compatible Tuya Beacon P2 lamps. Requires an already
configured Tuya Beacon Bridge with API v1, a Bluetooth adapter on the bridge
host and control enabled. The bridge is separate. Daily control works offline.

1. Add this repository URL to HACS as a custom **Integration**, then install
   Tuya Beacon Lights. Alternatively copy `custom_components/tuya_beacon`
   into `/config/custom_components/tuya_beacon`. Back up first: this replaces
   the original integration with the same domain.
2. Restart Home Assistant. Under Settings → Devices & services → Add integration,
   select Tuya Beacon Lights. Enter a name, the bridge URL and bridge API token.
   Use `http://127.0.0.1:8099` only when reachable locally, HTTPS for remote hosts.
3. Start with power only, then visually verify switching. Bridge status is
   polled every five seconds; the lamp does not acknowledge commands.

WOLTA `aw7rqqhd` is a power-only candidate, not hardware-tested with this
release. For compatible RGB profiles such as `zfakffqr`, uncheck power only
to enable RGB and brightness. Remove and re-add the entry to change modes.
One lamp per bridge. No colour temperature, scenes or music.

Report the model, versions, mode and observed behaviour in Issues. Omit
credentials, identifiers and captures. Diagnostics only include three flags.

Based on [FinnGrndl's client 0.3.2](https://github.com/FinnGrndl/SunsetLampHATuyaBridge/tree/a3413172a09188ea8062e21adc5ed5b2618c90bf/custom_components/tuya_beacon).
Changes: power-only mode, Russian UI, reduced diagnostics and HTTP error handling.
Copyright © 2026 FinnGrndl.
