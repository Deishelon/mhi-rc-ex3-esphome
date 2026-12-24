# RC-EX3 UART Protocol: `RS*` Commands & `RSSL` Tags

This document summarizes the RC-EX3 PC-Remote serial protocol findings verified from `PC-Remote.exe` (VB6) and live UART
captures. For the 65-byte operational ("drive") data payload and `RSR1`/`RSR2` handshake, see
[`op-data-rsr1.md`](op-data-rsr1.md).

## Serial Framing

- **UART:** `38400` baud, `8E1` (8 data bits, Even parity, 1 stop bit)
- **Frame:** `STX` (`0x02`) + `<ASCII payload>` + `<2-char uppercase hex checksum>` + `ETX` (`0x03`)
- **Checksum:** 8-bit sum of all ASCII payload bytes (`sum(payload) & 0xFF`), formatted as 2 uppercase hex characters.

## `RS*` Command Families

The serial RX dispatcher (`sub_529580`) validates the `"RS"` prefix and dispatches **12 `RS*` command families**:

| Prefix                            | `PC-Remote.exe` Handler     | Purpose                                                                                                                    |
|-----------------------------------|-----------------------------|----------------------------------------------------------------------------------------------------------------------------|
| `RSSL`                            | `sub_52ce70`                | Fast status & control (~15–150 ms, served from RC-EX3 local memory) using TLV tags `0x01`–`0xF8`                           |
| `RSR1` / `RSR2`                   | `sub_52c710`                | Live operational ("Drive") data (65 bytes, ~40–50 s turnaround; see [`op-data-rsr1.md`](op-data-rsr1.md))                  |
| `RSN1` / `RSN2`                   | `sub_52cac0`                | Error-time ("Abnormal") drive data — same 65-byte layout as `RSR1` (`0x57b604`), freeze-frame snapshot from the last fault |
| `RSH1`                            | `sub_52c420`                | Error history — up to 16 fault records (`0..15`), 8 bytes each (`0x57b360`)                                                |
| `RSE`                             | `sub_52c1a0`                | Weekly timer / schedule — 7 day entries (`0..6`), `0x44` bytes each                                                        |
| `RSC`                             | `sub_52c0f0`                | Clock / controller info                                                                                                    |
| `RSF`                             | `sub_52c550`                | Function settings & bitflags (`0x57b2a2..0x57b2e6`)                                                                        |
| `RSM`, `RST`, `RSJ`, `RSK`, `RSW` | `sub_5298f0` – `sub_52bcf0` | Additional controller, timer, and configuration data blocks                                                                |

## `RSSL` Fast Status & Control Protocol

`RSSL` is the main fast-polling and control protocol used by both `PC-Remote.exe` and the ESPHome component
(`components/rc_ex3/rc_ex3.cpp`):

- **Status poll (`RSSL12`):**
  ```
  RSSL12FF0001FF02FF03FF04FF05FF06FF0FFF43FF25
  ```
- **Status reply (`RSSL11`):**
  Returns the requested TLV tags (e.g. `RSSL11FF00011102120317041105133006110F1076`).
- **Control command (`RSSL13`):**
  Writes modified fields (`0x01`–`0x05`, `0x0F`); unchanged fields can be sent as `FF` (except setpoint `0x05`, which is
  always sent).

### Supported `RSSL` Tags

`sub_52ce70` (via `lookup_table_52d6e4`) supports **12 tags**:

| Tag    | Access | Meaning / Notes                                                                                             | ESPHome Status (`parse_status_response`)                                                       |
|--------|--------|-------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| `0x01` | R/W    | Power (`0` = OFF, `1` = ON)                                                                                 | Parsed (`buf[13]`) → Climate `mode`                                                            |
| `0x02` | R/W    | Operation mode (`0` = Auto, `1` = Dry, `2` = Cool, `3` = Fan, `4` = Heat)                                   | Parsed (`buf[17]`) → Climate `mode`                                                            |
| `0x03` | R/W    | Fan speed (`0` = 1, `1` = 2, `2` = 3, `6` = 4, `7` = Auto)                                                  | Parsed (`buf[21]`) → Climate `fan_mode`                                                        |
| `0x04` | R/W    | Louver / vane fixed position (`0..3`, stored in `data_57a060`)                                              | Queried in `RSSL12`, ignored                                                                   |
| `0x05` | R/W    | Target setpoint (`raw * 0.5` °C) + Auto-temp mode/offset                                                    | Parsed (`buf[29]`, `buf[30..31]`) → `target_temperature`, `auto_temp_mode`, `auto_temp_offset` |
| `0x06` | R      | Central control / remote lock status (`byte & 0x0F` → `data_57a048`)                                        | Queried in `RSSL12`, ignored                                                                   |
| `0x0F` | R/W    | Louver swing ON/OFF (`byte & 0x0F` → `data_57a05c`)                                                         | Queried in `RSSL12`, ignored                                                                   |
| `0x20` | R      | 7 status bitflags (`data_57b352..0x57b35e`)                                                                 | Not queried                                                                                    |
| `0x2A` | R      | Per-unit (`0..15`) 2-byte status/address records (`data_57b520`)                                            | Not queried                                                                                    |
| `0x40` | R      | State/mode flag (`0x12` → `1`, `0x13` → `2`, `data_57db46`)                                                 | Not queried                                                                                    |
| `0xF1` | R      | Sub-indexed (`1..13`) unit capability bitfields (supported modes, louver/silent/eco/timer features)         | Not queried                                                                                    |
| `0xF8` | R/W    | Per-unit (`0..15`) extended function settings (`0x00..0x2B` — 44 installer/room parameters per indoor unit) | Not queried                                                                                    |
| `0x43` | —      | **Unused / unsupported** (ignored by `PC-Remote.exe`; omitted by RC-EX3 in `RSSL11` replies)                | Queried in `RSSL12`, omitted by panel                                                          |

### Details on Tags `0x06`, `0x0F`, and `0x43`

- **Tag `0x06` — Central Control / Remote Lock Status (Read-Only):**
    - Parsed in `sub_52ce70` (`case 5`) as `byte & 0x0F` → `data_57a048`; not writable in TX builder `sub_5343c0`.
    - Controls `Image_Control` / `Label_Control` in `sub_543400`:
        - `0, 2, 3, 5`: Shows the central-control icon (`Image_Control`, resource `0x96`).
        - `1, 4`: Hides the icon (normal local control allowed).
        - `> 5`: Clears `Label_Control`.
    - Typical standalone capture: `0611` → nibble `1` (normal local control).
- **Tag `0x0F` — Louver Swing ON/OFF (Read/Write):**
    - Parsed in `sub_52ce70` (`case 6`) as `byte & 0x0F` → `data_57a05c`; written in `sub_5343c0` (`case 5`) from
      `data_57db6e & 0x0F`.
    - Works with tag `0x04` (`data_57a060`) in `sub_543400` to update `Picture_LouverPosition`:
        - `0`: Swing OFF — displays the fixed louver angle from tag `0x04` (`0..3`, icons `0x79..0x7c`, or `0x7e` in
          Free-Flow mode).
        - Non-zero (`1`): Swing ON — overrides the fixed angle with the swing icon (`0x7d`, or `0x7f` in Free-Flow
          mode).
    - Typical capture on units without louvers: `0F10` → nibble `0`.
- **Tag `0x43` — Unused / Unsupported:**
    - `lookup_table_52d6e4[0x42] == 0x0c` (ignored in `sub_52ce70`).
    - Even when requested in `RSSL12` (`43FF`), the RC-EX3 omits tag `43` completely from its `RSSL11` reply.

## Live Temperature Availability Over UART

There is **no fast UART command** in the RC-EX3 PC-Remote protocol to query live room, return-air, or outdoor
temperatures:

- The wall controller LCD displays room temperature immediately because the RC-EX3 MCU reads its built-in thermistor
  and/or indoor-unit thermostat traffic locally on the 2-wire bus.
- None of the 12 `RSSL` tags carry live temperatures (`0x05` is target setpoint / auto-temp offset only; `lblRoomTemp` /
  `cboRoomTemp` in `PC-Remote.exe` are installer settings for room-temp display/adjustment).
- The **only** live temperature telemetry over UART is **`RSR1`** (`sub_52c710`, ~40–50 s full IU+OU poll). `RSN1`
  contains the same fields, but only as a freeze-frame snapshot from the last fault.

## Notable `PC-Remote.exe` Features Not Yet in ESPHome

- **Louver / Vane & Free-Flow Control** (`LouverPositionSelectDialog`, `LouverFreeSelectDialog`,
  `FreeFlowSettingDialog`):
  Individual flap angle and anti-draft ("Free-Flow") airflow control for multi-louver indoor units (e.g. 4-way ceiling
  cassettes). Not applicable to ducted indoor units without louvers.
- **Outdoor Unit Silent Mode** (`SilentSettingDialog`, `SilentDataSet`):
  Caps outdoor compressor frequency and outdoor fan speed to reduce exterior acoustic noise, typically configured as a
  daily start/end time window. Applicable to ducted systems if supported by the outdoor unit.
- **Eco Schedule** (`EcoScheduleDialog`)
- **Timers & Weekly Timer** (`TimerSettingDialog`, `WeeklyTimerSettingDialog`)
- **Installer / Room & Remote Function Settings** (`RoomFanctionSettingDialog`, `RemoteControlFanctionSettingDialog`)

## `PC-Remote.exe` Reference Addresses

| Address    | Role                                                                        |
|------------|-----------------------------------------------------------------------------|
| `0x529580` | Serial RX frame dispatcher (`"RS"` header check and command-family routing) |
| `0x52ce70` | `RSSL` TLV response parser (dispatches via `lookup_table_52d6e4`)           |
| `0x52d6e4` | `RSSL` tag lookup table (`lookup_table_52d6e4`)                             |
| `0x5343c0` | `RSSL` TX command builder                                                   |
| `0x543400` | Main-screen UI updater (`Image_Control`, `Picture_LouverPosition`, etc.)    |
| `0x52c710` | `RSR1` / `RSR2` live operational data parser (`0x57b5a0`)                   |
| `0x52cac0` | `RSN1` / `RSN2` error-time freeze-frame drive data parser (`0x57b604`)      |
| `0x52c420` | `RSH1` error history parser (`0x57b360`)                                    |
| `0x52c1a0` | `RSE` weekly timer / schedule parser                                        |
| `0x52c0f0` | `RSC` clock / controller info parser                                        |
| `0x52c550` | `RSF` function settings & bitflags parser (`0x57b2a2..0x57b2e6`)            |
