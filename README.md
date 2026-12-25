# MHI RC-EX3 - ESPHome Integration for Home Assistant

ESPHome integration that bridges a **Mitsubishi Heavy Industries (MHI) RC-EX3 / RC-EXZ3A HVAC wall controller** into
Home Assistant as a first-class `climate` entity.

![Climate entity shown in HA](docs/install/climate_ha.png)

![MHI RC](docs/install/mhi_rc.png)

---

## Features

- **Temperature controls:** Switch the heat pump between **Auto** temperature and **manual** temperature control.
- **Fan controls:** Switch the fan between Auto and manual speed control.
- **Mode controls:** Switch the heat pump between Auto, Cool, Heat, Dry, and Fan modes.
- **Diagnostic data:** Exposes additional operating data, including indoor and outdoor fan speeds, indoor and
  compressor operating hours, required and reported frequency, indoor EEV opening, and defrost status.

## Compatible devices

The RC-EX3 panel is fitted to most MHI ducted and split-system indoor units, including:

- SRK / SRR / SRF families
- FDTC / FDUM / FDEN / FDT / FDE families
- **FDUA** (the unit this hardware was built and tested on)

## Install

### What you need

- Any ESP32 board (the only requirements are 3.3 V I/O and two free GPIO pins for UART.)
- Small **3.3 V buck converter** (e.g. MP1584 or similar AliExpress module) - a linear regulator draws too much quiescent current from the panel rail
- **470 µF / 10 V capacitor** across the 3.3 V and GND rails (the ESP32 can pull transient current spikes that brown-out the panel)
- 4xjumper wires or bent header pins or solid core Ethernet cable

### Wiring

The RC-EX3 PCB has four through-hole vias accessible after taking the display off:

![RC-EX3 PCB Overview](docs/install/overview.jpg)

| Panel via | ESP32 pin                                 | Notes                       |
|-----------|-------------------------------------------|-----------------------------|
| VCC       | Buck converter IN → 3.3 V OUT → ESP32 3V3 | Do **not** use a linear reg |
| GND       | GND                                       |                             |
| TX        | **GPIO16** (UART RX)                      | Panel → ESP32               |
| RX        | **GPIO17** (UART TX)                      | ESP32 → Panel               |

Prepare 4 wires to connect to the panels PCB (vcc, gnd, tx & rx).

#### Connect the power

It's recommended to add a capacitor across the (output) 3.3 V and GND rails of buck converter.
If you are using a buck converter with a variable output voltage, make sure it is set to 3.3V before connecting ESP.

![Power Pins](/docs/install/power_2.jpg)

![Buck](/docs/install/buck.png)

#### Connect UART

![TX RX](/docs/install/rx_tx.jpg)

NOTE: The TX pin on the panel is connected to the RX pin on the ESP32, and vice versa.

## ESP Home Configuration

```yaml
time:
  - platform: homeassistant
    id: ha_time

external_components:
  - source:
      type: git
      url: https://github.com/Deishelon/mhi-rc-ex3-esphome.git
      ref: main
    refresh: 0s
    components: [ rc_ex3 ]

substitutions:
  mhi_uart_rx_pin: GPIO5
  mhi_uart_tx_pin: GPIO4

uart:
  id: rc_ex3_uart
  rx_pin: ${mhi_uart_rx_pin}
  tx_pin: ${mhi_uart_tx_pin}
  baud_rate: 38400 # Do not change this value
  parity: EVEN # Do not change this value
  stop_bits: 1 # Do not change this value
  data_bits: 8 # Do not change this value

climate:
  - platform: rc_ex3
    name: "AC"
    uart_id: rc_ex3_uart
    time_id: ha_time
```

### Troubleshooting

#### RX vs TX Pins

If you are seeing the following message, it's likely that you need to swap the RX and TX pins.
You can do it by swapping the `rx_pin` and `tx_pin` values in the `uart` section.

```
[W][rc_ex3:142]: no reply to status poll within 500 ms
```

#### Log UART Messages

You may add the following to `uart` block, this will log all UART messages to ESP Log console. Useful for debugging

```yaml
  debug:
    direction: BOTH
    dummy_receiver: false
```

## Credits

Thanks to:

- [hump-coder/mhi-rc-ex3-esphome](https://github.com/hump-coder/mhi-rc-ex3-esphome) - for initial ESPHome integration.
- [mcchas/rc-ex3-esp](https://github.com/mcchas/rc-ex3-esp) - Initial reverse engineering of the UART protocol &
  documentation.

### Compared to upstream

- **Auto-temperature controls:** Switch the heat pump between Auto Temp and manual temperature control, and adjust the
  Auto Temp offset
- **More diagnostics:** Exposes additional operating data, including indoor and outdoor fan speeds, indoor and
  compressor operating hours, required and reported frequency, indoor EEV opening, and defrost status.
- **On-demand refresh:** Use Home Assistant buttons to request a status or diagnostic update, rather than relying only
  on periodic polling.
- **Refresh timestamps:** See when status and diagnostic data were last updated.