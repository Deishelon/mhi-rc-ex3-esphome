#pragma once

#include "esphome/core/defines.h"
#include "esphome/core/component.h"
#include "esphome/components/climate/climate.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/binary_sensor/binary_sensor.h"
#include "esphome/components/button/button.h"
#include "esphome/components/switch/switch.h"
#include "esphome/components/number/number.h"
#ifdef USE_TIME
#include "esphome/components/time/real_time_clock.h"
#endif
#include "esphome/components/uart/uart.h"
#include <string>

namespace esphome {
namespace rc_ex3 {

static const uint8_t HEADER_LEN               = 4;
static const uint8_t POS_INDOOR_AIR_TEMP      = 9;
static const uint8_t POS_INDOOR_FAN_SPEED     = 13;
static const uint8_t POS_REQUIRED_HZ          = 14;  // 2 bytes (uint16 BE / 10)
static const uint8_t POS_ANSWER_HZ            = 16;
static const uint8_t POS_INDOOR_EEV_OPENING   = 17;  // 2 bytes (uint16 BE)
static const uint8_t POS_INDOOR_OP_HOURS      = 19;
static const uint8_t POS_OUTDOOR_AIR_TEMP     = 26;
static const uint8_t POS_RETURN_AIR_TEMP      = 27;
static const uint8_t POS_COMPRESSOR_HZ        = 32;
static const uint8_t POS_OUTDOOR_FAN_SPEED    = 42;
static const uint8_t POS_DEFROST              = 44;
static const uint8_t POS_COMPRESSOR_RUN_HOURS = 45;

// Op-data handshake diagnostics: log progress this often while waiting, and
// treat this long without any reply to our last request as a stalled handshake.
static const uint32_t OP_DATA_PROGRESS_LOG_MS = 10000;
static const uint32_t OP_DATA_STALL_MS        = 5000;
// Tolerance when checking whether diagnostic_update_interval has elapsed at update().
static const uint32_t OP_DATA_INTERVAL_SLACK_MS = 5000;

// Poll status this long after an HA command to read the applied state.
static const uint32_t CMD_CONFIRM_DELAY_MS    = 2000;
// Until the first status reply arrives (HA commands are dropped meanwhile),
// poll this often instead of waiting for the next update().
static const uint32_t STATUS_STARTUP_RETRY_MS = 5000;

// One request outstanding at a time: give up waiting for a reply after
// TX_REPLY_TIMEOUT_MS (replies measured at 11-155 ms), and leave TX_GAP_MS
// between a reply and the next request.
static const uint32_t TX_REPLY_TIMEOUT_MS     = 500;
static const uint32_t TX_GAP_MS               = 20;

// Setpoint range accepted by the unit (and advertised to HA).
static const float TEMP_MIN_C = 16.0f;
static const float TEMP_MAX_C = 30.0f;

enum class TxKind : uint8_t {
  NONE,
  STATUS,
  COMMAND,
  OP_DATA,
};

enum class RxState : uint8_t {
  WAITING_FOR_SOF,
  READING_PAYLOAD,
};

class RcEx3Climate : public climate::Climate, public uart::UARTDevice, public PollingComponent {
 public:
  RcEx3Climate() = default;

  void setup() override;
  void loop() override;
  void update() override;
  void control(const climate::ClimateCall &call) override;
  climate::ClimateTraits traits() override;

  float get_setup_priority() const override { return setup_priority::DATA; }

  // Protocol probing: queue a hand-written RSSL13 body (hex, no checksum) as the
  // next command, e.g. from an api action. Acked and confirmed like an HA command.
  void send_raw_command(const std::string &body);

  void set_op_data_interval(uint32_t minutes) { op_data_interval_minutes_ = minutes; }
  void set_op_data_echo_delay(uint32_t ms) { op_data_echo_delay_ms_ = ms; }
  void request_op_data();
  void request_status();
#ifdef USE_TIME
  void set_time(time::RealTimeClock *t) { time_ = t; }
#endif

  void set_indoor_temperature_sensor(sensor::Sensor *s)    { indoor_temperature_sensor_    = s; }
  void set_outdoor_temperature_sensor(sensor::Sensor *s)   { outdoor_temperature_sensor_   = s; }
  void set_return_air_temperature_sensor(sensor::Sensor *s){ return_air_temperature_sensor_ = s; }
  void set_compressor_frequency_sensor(sensor::Sensor *s)  { compressor_frequency_sensor_  = s; }
  void set_indoor_fan_speed_sensor(sensor::Sensor *s)      { indoor_fan_speed_sensor_      = s; }
  void set_outdoor_fan_speed_sensor(sensor::Sensor *s)     { outdoor_fan_speed_sensor_     = s; }
  void set_indoor_operation_hours_sensor(sensor::Sensor *s){ indoor_operation_hours_sensor_ = s; }
  void set_compressor_running_hours_sensor(sensor::Sensor *s){ compressor_running_hours_sensor_ = s; }
  void set_required_frequency_sensor(sensor::Sensor *s)    { required_frequency_sensor_    = s; }
  void set_answer_frequency_sensor(sensor::Sensor *s)      { answer_frequency_sensor_      = s; }
  void set_indoor_eev_opening_sensor(sensor::Sensor *s)    { indoor_eev_opening_sensor_    = s; }
  void set_defrost_binary_sensor(binary_sensor::BinarySensor *s) { defrost_binary_sensor_  = s; }
  void set_last_status_refresh_sensor(sensor::Sensor *s)   { last_status_refresh_sensor_   = s; }
  void set_last_op_data_refresh_sensor(sensor::Sensor *s)  { last_op_data_refresh_sensor_  = s; }
  void set_auto_temp_switch(switch_::Switch *sw)           { auto_temp_switch_             = sw; }
  void set_auto_temp_offset_number(number::Number *num)    { auto_temp_offset_number_      = num; }
  void set_auto_temp_mode(bool enabled);
  void set_auto_temp_offset(float offset);

 protected:
  void send_command(const char *payload, size_t len);
  void send_command_();
  void service_tx_();
  void begin_tx_(TxKind kind);
  void finish_tx_();
  static const char *tx_kind_name_(TxKind kind);
  void send_status_request();
  void send_operational_data_request(bool second_page = false);

  void parse_packet(const char *raw, size_t len);
  bool validate_checksum_and_extract_payload_(const char *raw, size_t len, char *payload, size_t payload_size, size_t &payload_len);
  bool parse_status_response(const char *buf, size_t len);  // false if the reply is invalid
  void parse_operational_data(const char *buf, size_t len);
  void handle_op_data_not_ready_(const char *buf);
  void service_op_data_handshake_();
  void service_command_confirm_();

  uint8_t calc_checksum(const char *data, size_t len);
  size_t  hex_to_bytes(const char *hex, uint8_t *out, size_t max_out);

  uint8_t                     fan_mode_to_wire() const;
  static uint8_t              climate_mode_to_wire(climate::ClimateMode mode);
  static climate::ClimateMode wire_to_climate_mode(uint8_t wire_val);

  static const size_t RX_BUF_SIZE = 256;
  char    rx_buf_[RX_BUF_SIZE];
  size_t  rx_len_{0};
  RxState rx_state_{RxState::WAITING_FOR_SOF};

  uint32_t op_data_interval_minutes_{0};
  uint32_t last_op_data_ms_{0};     // op_data_cycle_ms_ of the last successful op-data
  uint32_t op_data_cycle_ms_{0};    // millis() of the update() that requested op-data
  bool op_data_ever_received_{false};
  bool op_data_pending_{false};     // op-data start waiting for the bus
  bool op_data_requested_{false};  // set in update(); cleared when status response chains op_data
  bool rx_overflowed_{false};
  uint32_t op_data_started_ms_{0};  // millis() of the last page-1 op-data request
  uint32_t rsr2_retries_{0};        // RSR2 echoes this cycle (for logging only)

  // Op-data handshake timing (diagnostics + optional echo pacing).
  uint32_t op_data_echo_delay_ms_{500};  // wait before echoing RSR2; 0 = echo immediately
  bool     op_data_active_{false};     // page-1 sent, RSR1 not yet received
  bool     op_data_echo_scheduled_{false};
  uint32_t op_data_rsr2_rx_ms_{0};     // echo delay counts from here (latest RSR2, or a lost reply)
  uint32_t op_data_last_reply_ms_{0};  // millis() of the latest RSR2 actually received
  uint32_t op_data_last_tx_ms_{0};     // millis() of the latest RSR1/RSR2 request
  uint32_t op_data_last_progress_ms_{0};
  uint32_t op_data_reply_min_ms_{0};   // request → reply latency, this cycle
  uint32_t op_data_reply_max_ms_{0};

  bool status_received_{false};  // HA commands are dropped until the first status reply
  uint32_t last_status_applied_ms_{0};  // update() skips its poll if this is recent

  // Command fields HA changed (CMD_FIELD_*). The rest are sent as FF ("leave
  // unchanged") so HA can't revert a panel change it hasn't polled yet; the
  // setpoint can't be left out and is always sent.
  static const uint8_t CMD_FIELD_POWER = 1 << 0;
  static const uint8_t CMD_FIELD_MODE  = 1 << 1;
  static const uint8_t CMD_FIELD_FAN   = 1 << 2;
  uint8_t cmd_fields_{0};           // for the queued command
  uint8_t cmd_inflight_fields_{0};  // carried by the command awaiting its ack

  uint32_t cmd_sent_ms_{0};           // millis() of the latest HA command
  bool     cmd_retry_left_{false};    // resend the command once if it gets no ack
  bool     status_retry_left_{false}; // re-poll once if a status poll gets no reply
  uint32_t status_sent_ms_{0};        // millis() of the latest status poll
  bool     cmd_confirm_pending_{false};  // status poll due CMD_CONFIRM_DELAY_MS after it

  // Request scheduling (see service_tx_()).
  TxKind   inflight_{TxKind::NONE};   // request awaiting its reply
  uint32_t inflight_ms_{0};
  uint32_t bus_idle_ms_{0};           // millis() the last request completed
  bool     command_pending_{false};   // HA command waiting for the bus
  bool     status_pending_{false};    // status poll waiting for the bus
  std::string raw_command_;           // send_raw_command() body; sent instead of the HA state

  void publish_refresh_timestamp_(sensor::Sensor *s);

#ifdef USE_TIME
  time::RealTimeClock *time_{nullptr};
#endif
  sensor::Sensor *indoor_temperature_sensor_    {nullptr};
  sensor::Sensor *outdoor_temperature_sensor_   {nullptr};
  sensor::Sensor *return_air_temperature_sensor_{nullptr};
  sensor::Sensor *compressor_frequency_sensor_     {nullptr};
  sensor::Sensor *indoor_fan_speed_sensor_         {nullptr};
  sensor::Sensor *outdoor_fan_speed_sensor_        {nullptr};
  sensor::Sensor *indoor_operation_hours_sensor_   {nullptr};
  sensor::Sensor *compressor_running_hours_sensor_ {nullptr};
  sensor::Sensor *required_frequency_sensor_       {nullptr};
  sensor::Sensor *answer_frequency_sensor_         {nullptr};
  sensor::Sensor *indoor_eev_opening_sensor_       {nullptr};
  binary_sensor::BinarySensor *defrost_binary_sensor_{nullptr};
  sensor::Sensor *last_status_refresh_sensor_      {nullptr};
  sensor::Sensor *last_op_data_refresh_sensor_  {nullptr};
  switch_::Switch *auto_temp_switch_            {nullptr};
  number::Number *auto_temp_offset_number_      {nullptr};
  bool auto_temp_mode_{false};
  float auto_temp_offset_{0.0f};
};

class RcEx3OpDataButton : public button::Button {
 public:
  void set_parent(RcEx3Climate *parent) { parent_ = parent; }

 protected:
  void press_action() override {
    if (parent_ != nullptr)
      parent_->request_op_data();
  }
  RcEx3Climate *parent_{nullptr};
};

class RcEx3StatusButton : public button::Button {
 public:
  void set_parent(RcEx3Climate *parent) { parent_ = parent; }

 protected:
  void press_action() override {
    if (parent_ != nullptr)
      parent_->request_status();
  }
  RcEx3Climate *parent_{nullptr};
};

class RcEx3AutoTempSwitch : public switch_::Switch {
 public:
  void set_parent(RcEx3Climate *parent) { parent_ = parent; }

 protected:
  void write_state(bool state) override {
    if (parent_ != nullptr)
      parent_->set_auto_temp_mode(state);
  }
  RcEx3Climate *parent_{nullptr};
};

class RcEx3AutoTempOffsetNumber : public number::Number {
 public:
  void set_parent(RcEx3Climate *parent) { parent_ = parent; }

 protected:
  void control(float value) override {
    if (parent_ != nullptr)
      parent_->set_auto_temp_offset(value);
  }
  RcEx3Climate *parent_{nullptr};
};

}  // namespace rc_ex3
}  // namespace esphome
