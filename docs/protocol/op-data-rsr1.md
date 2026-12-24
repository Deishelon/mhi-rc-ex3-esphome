# Operational Data (`RSR1` / `RSR2`) Protocol

This document describes the RC-EX3 operational ("drive") data protocol, verified against `PC-Remote.exe` (VB6,
`sub_529580` / `sub_52c710` / `sub_512a20`) and live UART captures.

## Serial Framing

- **UART:** `38400` baud, `8E1` (8 data bits, Even parity, 1 stop bit)
- **Frame:** `STX` (`0x02`) + `<ASCII payload>` + `<2-char uppercase hex checksum>` + `ETX` (`0x03`)
- **Checksum:** 8-bit sum of all ASCII payload bytes (`sum(payload) & 0xFF`), formatted as 2 uppercase hex characters.

## Polling Handshake (`RSR1` / `RSR2`)

1. Host requests page 1 operational data:
   ```
   RSR10000E8
   ```
2. While the panel is still collecting data from the indoor/outdoor units, it replies with an `RSR2` ("not ready")
   frame.
3. Host echoes `RSR20000E9` (paced by `diagnostic_echo_delay`, default `500 ms`) until the panel responds with an `RSR1`
   frame.
4. The `RSR1` response contains a 4-byte ASCII header (`"RSR1"`) followed by 65 hex-encoded binary bytes (130 ASCII hex
   characters) and the 2-char checksum.

### Why `RSR1` Takes ~40–50 Seconds

The 40–50 s turnaround is a **hardware/protocol limitation of the RC-EX3 wall controller**, not a UART baud-rate or
ESPHome issue:

- **Fast `RSSL` (~15–150 ms):** Standard status and control queries (`RSSL`) are served directly from the RC-EX3's local
  memory.
- **Slow `RSR1` (~40–50 s):** The RC-EX3 does not continuously cache the 65 bytes of indoor and outdoor diagnostic data.
  Upon receiving `RSR10000E8`, it sequentially polls the indoor unit (IU) and outdoor unit (OU) over the slow MHI 2-wire
  bus for each temperature, frequency, EEV, fan, and runtime register.
- **`RSR2` retry loop:** While collection is in progress, the panel answers `RSR2` ("busy / not ready"). In
  `PC-Remote.exe` (`sub_52c710`), `RSR2` returns without setting the ready flag (`data_57db4a = 0xFFFF`), so even the
  official Windows application sits in a retry loop (`RSR20000E9`) behind `ProgressDialog` until `RSR1` arrives.

## `RSR1` Payload Layout

Offsets below are:

- **Decoded Byte:** 0-based index into the hex-decoded binary payload after the 4-char `"RSR1"` header.
- **`POS` (`+4`):** Constant offset used in `components/rc_ex3/rc_ex3.h` (`HEADER_LEN = 4`, `idx = POS - HEADER_LEN`).
- **Unavailable sentinel:** `0xFF` (or `0xFFFF` for 2-byte fields) is rendered as `"-"` in `PC-Remote.exe` and skipped
  by the ESPHome component.

| Decoded Byte | `POS` (`+4`) | `PC-Remote.exe` Label | Type / Decoding                                                 | ESPHome Entity              |
|--------------|--------------|-----------------------|-----------------------------------------------------------------|-----------------------------|
| `5`          | `9`          | Indoor air temp       | `int8` (°C)                                                     | `indoor_temperature`        |
| `9`          | `13`         | `IU fan speed`        | `uint8` raw speed step (`0xFF` = unavailable)                   | `indoor_fan_speed`          |
| `10..11`     | `14..15`     | `Required Hz`         | `uint16` BE `/ 10.0` (Hz, `0xFFFF` = unavailable)               | `required_frequency`        |
| `12`         | `16`         | `Answer Hz`           | `uint8` (Hz, `0xFF` = unavailable)                              | `answer_frequency`          |
| `13..14`     | `17..18`     | `IU EEV opening`      | `uint16` BE (pulses, `0xFFFF` = unavailable)                    | `indoor_eev_opening`        |
| `15`         | `19`         | `IU operation Hrs.`   | `uint8 * 100` hours (`0xFF` = unavailable)                      | `indoor_operation_hours`    |
| `16..21`     | `20..25`     | *(discarded)*         | 6 bytes read and discarded by `sub_52c710`                      | —                           |
| `22`         | `26`         | Outdoor air temp      | `uint8 / 4.0 - 22.0` (°C)                                       | `outdoor_temperature`       |
| `23`         | `27`         | Return air temp       | `uint8 / 10.0` (°C)                                             | `return_air_temperature`    |
| `28`         | `32`         | Compressor frequency  | `uint8` (Hz)                                                    | `compressor_frequency`      |
| `38`         | `42`         | `OU fan speed`        | `uint8` raw speed step (`0xFF` = unavailable)                   | `outdoor_fan_speed`         |
| `40`         | `44`         | `Defrost`             | `uint8`, active when `(val & 0x0F) != 0` (`0xFF` = unavailable) | `defrost` (`binary_sensor`) |
| `41`         | `45`         | `Comp. running Hrs`   | `uint8 * 100` hours (`0xFF` = unavailable)                      | `compressor_running_hours`  |

### Notes on `IU fan speed` vs `Comp. running Hrs`

Earlier community implementations mapped `POS = 45` (decoded byte `41`) to indoor fan speed. Decompiling `PC-Remote.exe`
(`sub_52c710` and `DriveDataDialog` at `sub_512a20`) confirmed:

- Byte `41` (`POS = 45`, global `0x57b5e8`, `Me + 0x80`) is **`Comp. running Hrs`** (`val * 100` hours, e.g. `0x0F` =
  `1500` hours).
- Byte `9` (`POS = 13`, global `0x57b5b2`, `Me + 0x4a`) is **`IU fan speed`**, sitting directly before the 5-byte block
  `10..14` (`Required Hz`, `Answer Hz`, `IU EEV opening`, which often appears as `FFFFFFFFFF`).

## `PC-Remote.exe` Reference Addresses

| Address    | Role                                                                                               |
|------------|----------------------------------------------------------------------------------------------------|
| `0x529580` | Serial RX frame dispatcher (`"RS"` header check, dispatches `RSR*` to `sub_52c710`)                |
| `0x52c710` | `RSR1` / `RSR2` parser; reads 65 hex bytes via `sub_52d8d0` into `0x57b5a0` (`0x64`-byte struct)   |
| `0x52d8d0` | Sequential 2-char ASCII hex byte reader                                                            |
| `0x512a20` | `DriveDataDialog` grid setup & formatting (copies `0x57b5a0` to `Me + 0x38`)                       |
| `0x55cd70` | `IU fan speed` formatter (`"-"`, or `Format(val, "0") & "Speed"`)                                  |
| `0x55cf80` | `Required Hz` formatter (`"-"` if `>= 0xFFFF`, else `Format(val / 10, "0") & "Hz"`)                |
| `0x55d1b0` | `Answer Hz` formatter (`"-"` if `>= 0xFF`, else `Format(val, "0") & "Hz"`)                         |
| `0x55d3c0` | `IU EEV opening` formatter (`"-"` if `>= 0xFFFF`, else `Format(val, "0") & "pulse"`)               |
| `0x55d5d0` | `IU operation Hrs.` / `Comp. running Hrs` formatter (`"-"`, or `Format(val * 100, "0") & "hours"`) |
| `0x55fda0` | `Defrost` formatter (`"-"` if `>= 0xFF`, else `(val & 0x0F) <= 0` → `OFF` / `> 0` → `ON`)          |
