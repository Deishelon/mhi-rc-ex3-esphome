import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import climate, uart, sensor, button, number
from esphome.const import (
    DEVICE_CLASS_TEMPERATURE,
    ENTITY_CATEGORY_CONFIG,
    ENTITY_CATEGORY_DIAGNOSTIC,
    STATE_CLASS_MEASUREMENT,
    UNIT_CELSIUS,
    UNIT_HERTZ,
    UNIT_MINUTE,
)

from . import rc_ex3_ns

DEPENDENCIES = ["uart"]
AUTO_LOAD = ["climate", "sensor", "button", "number"]

RcEx3Climate = rc_ex3_ns.class_(
    "RcEx3Climate",
    climate.Climate,
    uart.UARTDevice,
    cg.PollingComponent,
)
RcEx3OpDataButton = rc_ex3_ns.class_("RcEx3OpDataButton", button.Button)
RcEx3OpDataIntervalNumber = rc_ex3_ns.class_("RcEx3OpDataIntervalNumber", number.Number)

CONF_OP_DATA_INTERVAL       = "op_data_interval"
CONF_OP_DATA_ECHO_DELAY     = "op_data_echo_delay"
CONF_INDOOR_TEMPERATURE     = "indoor_temperature"
CONF_OUTDOOR_TEMPERATURE    = "outdoor_temperature"
CONF_RETURN_AIR_TEMPERATURE = "return_air_temperature"
CONF_COMPRESSOR_FREQUENCY   = "compressor_frequency"
CONF_INDOOR_FAN_SPEED       = "indoor_fan_speed"
CONF_OP_DATA_BUTTON         = "op_data_button"
CONF_OP_DATA_INTERVAL_NUMBER = "op_data_interval_number"

CONFIG_SCHEMA = (
    climate.climate_schema(RcEx3Climate)
    .extend(
        {
            cv.Optional(CONF_OP_DATA_INTERVAL, default=0): cv.int_range(min=0, max=1440),
            cv.Optional(CONF_OP_DATA_ECHO_DELAY, default="500ms"): cv.All(
                cv.positive_time_period_milliseconds,
                cv.Range(max=cv.TimePeriod(milliseconds=2000)),
            ),
            cv.Optional(CONF_INDOOR_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                accuracy_decimals=1,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_OUTDOOR_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                accuracy_decimals=1,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_RETURN_AIR_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                accuracy_decimals=1,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_COMPRESSOR_FREQUENCY): sensor.sensor_schema(
                unit_of_measurement=UNIT_HERTZ,
                accuracy_decimals=0,
                icon="mdi:sine-wave",
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_INDOOR_FAN_SPEED): sensor.sensor_schema(
                accuracy_decimals=0,
                icon="mdi:fan",
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_OP_DATA_BUTTON): button.button_schema(
                RcEx3OpDataButton,
                icon="mdi:refresh",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_OP_DATA_INTERVAL_NUMBER): number.number_schema(
                RcEx3OpDataIntervalNumber,
                icon="mdi:timer-outline",
                unit_of_measurement=UNIT_MINUTE,
                entity_category=ENTITY_CATEGORY_CONFIG,
            ),
        }
    )
    .extend(uart.UART_DEVICE_SCHEMA)
    .extend(cv.polling_component_schema("30s"))
)


async def to_code(config):
    var = await climate.new_climate(config)
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)

    cg.add(var.set_op_data_interval(config[CONF_OP_DATA_INTERVAL]))
    cg.add(var.set_op_data_echo_delay(config[CONF_OP_DATA_ECHO_DELAY].total_milliseconds))

    if CONF_INDOOR_TEMPERATURE in config:
        sens = await sensor.new_sensor(config[CONF_INDOOR_TEMPERATURE])
        cg.add(var.set_indoor_temperature_sensor(sens))

    if CONF_OUTDOOR_TEMPERATURE in config:
        sens = await sensor.new_sensor(config[CONF_OUTDOOR_TEMPERATURE])
        cg.add(var.set_outdoor_temperature_sensor(sens))

    if CONF_RETURN_AIR_TEMPERATURE in config:
        sens = await sensor.new_sensor(config[CONF_RETURN_AIR_TEMPERATURE])
        cg.add(var.set_return_air_temperature_sensor(sens))

    if CONF_COMPRESSOR_FREQUENCY in config:
        sens = await sensor.new_sensor(config[CONF_COMPRESSOR_FREQUENCY])
        cg.add(var.set_compressor_frequency_sensor(sens))

    if CONF_INDOOR_FAN_SPEED in config:
        sens = await sensor.new_sensor(config[CONF_INDOOR_FAN_SPEED])
        cg.add(var.set_indoor_fan_speed_sensor(sens))

    if CONF_OP_DATA_BUTTON in config:
        btn = await button.new_button(config[CONF_OP_DATA_BUTTON])
        cg.add(btn.set_parent(var))

    if CONF_OP_DATA_INTERVAL_NUMBER in config:
        num = await number.new_number(
            config[CONF_OP_DATA_INTERVAL_NUMBER],
            min_value=0,
            max_value=1440,
            step=1,
        )
        cg.add(num.set_parent(var))
        cg.add(num.publish_state(config[CONF_OP_DATA_INTERVAL]))
