# Vehicle state snapshot

`vehicle_state` publishes `vehicle_interfaces/msg/VehicleState` on
`state/vehicle` at `publish_rate_hz` (default 2 Hz). Each source is checked
against ROS time using `source_timeout_sec` (default 1 s). The snapshot header
is its publication time; embedded messages keep their original source stamps.
Invalid or expired sources retain their last value for diagnostics. Consumers
must check the corresponding `*_valid` flag before using a value.

| Field | Source | Validity |
| --- | --- | --- |
| navigation, navigation_quality | `navigation/odometry`, `navigation/quality` | Both fresh, NED frames, `base_link` child, quality valid |
| actuator | `actuators/feedback` | Fresh `base_link` feedback with source valid flag |
| ballast | `ballast/state` | Fresh `base_link` feedback with source valid flag |
| mechanism | `io/mcu_a/mechanism` | Fresh `base_link` positions, nonempty and finite |
| battery | `io/mcu_a/battery` | Fresh, present, finite voltage, current, charge percentage and temperature |
| power_json, safety_io_json | `io/mcu_b/power`, `io/mcu_b/safety_io` | Valid JSON with confirmed protocol, body and fresh `receipt_stamp_sec` |

MCU B timestamps are receipt times, not sensor acquisition times. A valid
source indicates usable current data, not a safe operating condition. This
node does not publish `mode/readiness`, make safety decisions, or infer missing
hardware feedback. Consumers requiring tighter source synchronization or
additional physical validation must apply those checks independently.
