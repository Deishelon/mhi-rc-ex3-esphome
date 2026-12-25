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
- A **buck converter** rated for the panel's supply ~roughly 18 V VCC rail, stepping it down to 3.3 V (e.g. an MP1584 module); a linear
  regulator draws too much quiescent current from the panel rail
- **470 µF / 10 V capacitor** across the 3.3 V and GND rails (the ESP32 can pull transient current spikes that brown-out the panel)
- 4 jumper wires, bent header pins, or solid-core Ethernet cable

### Wiring

The RC-EX3 PCB has four through-hole vias accessible after taking display cover:

![RC-EX3 PCB Overview](docs/install/overview.jpg)

#### Connect the power

The panel's VCC is ~18 V, step it down with a buck converter rated for that input voltage, then connect its 3.3 V output to the ESP32.
If the converter has an adjustable output, verify it is set to 3.3 V before connecting the ESP32.

Add the capacitor across the converter's 3.3 V output and GND.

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
    status_update_interval: 5min # Default to 5min if not set
    diagnostic_update_interval: off # Disabled by default; set e.g. 10min for periodic polling
```

Diagnostic polling is disabled by default, so diagnostic sensors will not update periodically unless you set
`diagnostic_update_interval` to an interval such as `10min`. 

The climate entity's current temperature also comes from
diagnostic data, so it remains unavailable until the first diagnostic cycle completes. 

A cycle takes about 38–40 seconds
on the tested unit; 

You can start one with the **Poll Diagnostic Data** button in Home Assistant.

### Home Assistant Entities

With the example configuration, the component provides:

- The `AC` climate entity for power, mode, fan, and temperature controls.
- The `Auto Temp Mode` switch and `Auto Temp Offset` number. The offset ranges from −6 to +6 °C in 1 °C steps.
- Indoor, outdoor, and return-air temperature sensors, plus operating diagnostics for fan speeds, operating hours,
  frequencies, indoor EEV opening, and defrost status.
- `Poll Status` and `Poll Diagnostic Data` buttons, poll-interval entities, and `Last Status Refresh` and
  `Last Diagnostic Refresh` timestamps.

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