import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import climate, uart, sensor, binary_sensor, button, time, switch, number
from esphome.const import (
    CONF_TIME_ID,
    CONF_UPDATE_INTERVAL,
    DEVICE_CLASS_DURATION,
    DEVICE_CLASS_TEMPERATURE,
    DEVICE_CLASS_TIMESTAMP,
    ENTITY_CATEGORY_DIAGNOSTIC,
    STATE_CLASS_MEASUREMENT,
    STATE_CLASS_TOTAL_INCREASING,
    UNIT_CELSIUS,
    UNIT_HERTZ,
    UNIT_HOUR,
    UNIT_MINUTE,
    UNIT_SECOND,
)

from . import rc_ex3_ns

DEPENDENCIES = ["uart"]
AUTO_LOAD = ["climate", "sensor", "binary_sensor", "button", "switch", "number"]

RcEx3Climate = rc_ex3_ns.class_(
    "RcEx3Climate",
    climate.Climate,
    uart.UARTDevice,
    cg.PollingComponent,
)
RcEx3OpDataButton = rc_ex3_ns.class_("RcEx3OpDataButton", button.Button)
RcEx3StatusButton = rc_ex3_ns.class_("RcEx3StatusButton", button.Button)
RcEx3AutoTempSwitch = rc_ex3_ns.class_("RcEx3AutoTempSwitch", switch.Switch)
RcEx3AutoTempOffsetNumber = rc_ex3_ns.class_("RcEx3AutoTempOffsetNumber", number.Number)

CONF_OP_DATA_INTERVAL       = "op_data_interval"
CONF_OP_DATA_ECHO_DELAY     = "op_data_echo_delay"
CONF_INDOOR_TEMPERATURE     = "indoor_temperature"
CONF_OUTDOOR_TEMPERATURE    = "outdoor_temperature"
CONF_RETURN_AIR_TEMPERATURE = "return_air_temperature"
CONF_COMPRESSOR_FREQUENCY     = "compressor_frequency"
CONF_INDOOR_FAN_SPEED         = "indoor_fan_speed"
CONF_OUTDOOR_FAN_SPEED        = "outdoor_fan_speed"
CONF_INDOOR_OPERATION_HOURS   = "indoor_operation_hours"
CONF_COMPRESSOR_RUNNING_HOURS = "compressor_running_hours"
CONF_REQUIRED_FREQUENCY       = "required_frequency"
CONF_ANSWER_FREQUENCY         = "answer_frequency"
CONF_INDOOR_EEV_OPENING       = "indoor_eev_opening"
CONF_DEFROST                  = "defrost"
CONF_OP_DATA_BUTTON           = "op_data_button"
CONF_OP_DATA_INTERVAL_SENSOR = "op_data_interval_sensor"
CONF_STATUS_BUTTON          = "status_button"
CONF_STATUS_INTERVAL_SENSOR = "status_interval_sensor"
CONF_LAST_STATUS_REFRESH    = "last_status_refresh"
CONF_LAST_OP_DATA_REFRESH   = "last_op_data_refresh"
CONF_AUTO_TEMP_MODE         = "auto_temp_mode"
CONF_AUTO_TEMP_OFFSET       = "auto_temp_offset"

CONFIG_SCHEMA = (
    climate.climate_schema(RcEx3Climate)
    .extend(
        {
            cv.Optional(CONF_TIME_ID): cv.use_id(time.RealTimeClock),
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
            cv.Optional(CONF_OUTDOOR_FAN_SPEED): sensor.sensor_schema(
                accuracy_decimals=0,
                icon="mdi:fan",
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_INDOOR_OPERATION_HOURS): sensor.sensor_schema(
                unit_of_measurement=UNIT_HOUR,
                accuracy_decimals=0,
                icon="mdi:clock-outline",
                device_class=DEVICE_CLASS_DURATION,
                state_class=STATE_CLASS_TOTAL_INCREASING,
            ),
            cv.Optional(CONF_COMPRESSOR_RUNNING_HOURS): sensor.sensor_schema(
                unit_of_measurement=UNIT_HOUR,
                accuracy_decimals=0,
                icon="mdi:clock-outline",
                device_class=DEVICE_CLASS_DURATION,
                state_class=STATE_CLASS_TOTAL_INCREASING,
            ),
            cv.Optional(CONF_REQUIRED_FREQUENCY): sensor.sensor_schema(
                unit_of_measurement=UNIT_HERTZ,
                accuracy_decimals=1,
                icon="mdi:sine-wave",
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_ANSWER_FREQUENCY): sensor.sensor_schema(
                unit_of_measurement=UNIT_HERTZ,
                accuracy_decimals=0,
                icon="mdi:sine-wave",
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_INDOOR_EEV_OPENING): sensor.sensor_schema(
                unit_of_measurement="pulses",
                accuracy_decimals=0,
                icon="mdi:valve",
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_DEFROST): binary_sensor.binary_sensor_schema(
                icon="mdi:snowflake-melt",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_OP_DATA_BUTTON): button.button_schema(
                RcEx3OpDataButton,
                icon="mdi:refresh",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_OP_DATA_INTERVAL_SENSOR): sensor.sensor_schema(
                unit_of_measurement=UNIT_MINUTE,
                accuracy_decimals=0,
                icon="mdi:timer-outline",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_STATUS_BUTTON): button.button_schema(
                RcEx3StatusButton,
                icon="mdi:refresh",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_STATUS_INTERVAL_SENSOR): sensor.sensor_schema(
                unit_of_measurement=UNIT_SECOND,
                accuracy_decimals=0,
                icon="mdi:timer-outline",
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_LAST_STATUS_REFRESH): sensor.sensor_schema(
                device_class=DEVICE_CLASS_TIMESTAMP,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_LAST_OP_DATA_REFRESH): sensor.sensor_schema(
                device_class=DEVICE_CLASS_TIMESTAMP,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_AUTO_TEMP_MODE): switch.switch_schema(
                RcEx3AutoTempSwitch,
                icon="mdi:thermostat-auto",
            ),
            cv.Optional(CONF_AUTO_TEMP_OFFSET): number.number_schema(
                RcEx3AutoTempOffsetNumber,
                icon="mdi:thermometer-plus",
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

    if CONF_OUTDOOR_FAN_SPEED in config:
        sens = await sensor.new_sensor(config[CONF_OUTDOOR_FAN_SPEED])
        cg.add(var.set_outdoor_fan_speed_sensor(sens))

    if CONF_INDOOR_OPERATION_HOURS in config:
        sens = await sensor.new_sensor(config[CONF_INDOOR_OPERATION_HOURS])
        cg.add(var.set_indoor_operation_hours_sensor(sens))

    if CONF_COMPRESSOR_RUNNING_HOURS in config:
        sens = await sensor.new_sensor(config[CONF_COMPRESSOR_RUNNING_HOURS])
        cg.add(var.set_compressor_running_hours_sensor(sens))

    if CONF_REQUIRED_FREQUENCY in config:
        sens = await sensor.new_sensor(config[CONF_REQUIRED_FREQUENCY])
        cg.add(var.set_required_frequency_sensor(sens))

    if CONF_ANSWER_FREQUENCY in config:
        sens = await sensor.new_sensor(config[CONF_ANSWER_FREQUENCY])
        cg.add(var.set_answer_frequency_sensor(sens))

    if CONF_INDOOR_EEV_OPENING in config:
        sens = await sensor.new_sensor(config[CONF_INDOOR_EEV_OPENING])
        cg.add(var.set_indoor_eev_opening_sensor(sens))

    if CONF_DEFROST in config:
        sens = await binary_sensor.new_binary_sensor(config[CONF_DEFROST])
        cg.add(var.set_defrost_binary_sensor(sens))

    if CONF_OP_DATA_BUTTON in config:
        btn = await button.new_button(config[CONF_OP_DATA_BUTTON])
        cg.add(btn.set_parent(var))

    if CONF_OP_DATA_INTERVAL_SENSOR in config:
        sens = await sensor.new_sensor(config[CONF_OP_DATA_INTERVAL_SENSOR])
        cg.add(sens.publish_state(config[CONF_OP_DATA_INTERVAL]))

    if CONF_STATUS_BUTTON in config:
        btn = await button.new_button(config[CONF_STATUS_BUTTON])
        cg.add(btn.set_parent(var))

    if CONF_STATUS_INTERVAL_SENSOR in config:
        sens = await sensor.new_sensor(config[CONF_STATUS_INTERVAL_SENSOR])
        cg.add(sens.publish_state(config[CONF_UPDATE_INTERVAL].total_seconds))

    if CONF_TIME_ID in config:
        time_comp = await cg.get_variable(config[CONF_TIME_ID])
        cg.add(var.set_time(time_comp))

    if CONF_LAST_STATUS_REFRESH in config:
        sens = await sensor.new_sensor(config[CONF_LAST_STATUS_REFRESH])
        cg.add(var.set_last_status_refresh_sensor(sens))

    if CONF_LAST_OP_DATA_REFRESH in config:
        sens = await sensor.new_sensor(config[CONF_LAST_OP_DATA_REFRESH])
        cg.add(var.set_last_op_data_refresh_sensor(sens))

    if CONF_AUTO_TEMP_MODE in config:
        sw = await switch.new_switch(config[CONF_AUTO_TEMP_MODE])
        cg.add(sw.set_parent(var))
        cg.add(var.set_auto_temp_switch(sw))

    if CONF_AUTO_TEMP_OFFSET in config:
        num = await number.new_number(
            config[CONF_AUTO_TEMP_OFFSET],
            min_value=-6,
            max_value=6,
            step=1,
        )
        cg.add(num.set_parent(var))
        cg.add(var.set_auto_temp_offset_number(num))
