# Proxmox LXC Modbus RTU Reader (USB-RS485)

## 1) Pass USB serial device into LXC
On the Proxmox host, identify adapter:

```bash
ls -l /dev/ttyUSB*
ls -l /dev/serial/by-id/
```

For container ID `101` example:

```bash
pct stop 101
pct set 101 -mp0 /dev/ttyUSB0,mp=/dev/ttyUSB0
pct set 101 -features nesting=1
pct start 101
```

Inside container verify:

```bash
ls -l /dev/ttyUSB0
```

## 2) Install Python deps inside container

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3) Run reader

```bash
python read_modbus_rtu.py \
  --port /dev/ttyUSB0 \
  --baudrate 9600 \
  --parity N \
  --stopbits 1 \
  --slave-id 1 \
  --register 0 \
  --count 4 \
  --function holding \
  --interval 2 \
  --hex
```

- `--function holding` = FC03
- `--function input` = FC04

## Notes
- If you get timeout/CRC errors, verify baud/parity/stop bits and A/B wiring.
- RS485 adapters often need proper GND reference between devices.
- For stable device naming, prefer `/dev/serial/by-id/...` instead of `/dev/ttyUSB0`.

## MQTT metrics sampler (`sample_heatpump_metrics.py`)

This repository also contains a sampler that polls selected Kaysun registers and publishes JSON to MQTT.

Run:

```bash
python sample_heatpump_metrics.py
```

Common environment variables:

- `MODBUS_PORT`, `MODBUS_BAUDRATE`, `MODBUS_PARITY`, `MODBUS_STOPBITS`, `MODBUS_TIMEOUT`
- `MODBUS_SLAVE_ID`, `UNIT_ADDRESS`, `MODBUS_FUNCTION` (`holding`/`input`)
- `MQTT_HOST`, `MQTT_PORT`, `MQTT_TOPIC`, `MQTT_QOS`, `MQTT_RETAIN`
- `MQTT_USERNAME`, `MQTT_PASSWORD`, `MQTT_TLS`
- `POLL_INTERVAL_SEC`, `DEBUG`
- `PRESSURE_DEBUG_FIELDS` (optional, default `false`)

Pressure metrics published by the sampler:

- `refrigerant_pressure_bar` (register 271)
- `paf_pressure_bar` (register 290)
- `condenser_pressure_bar` (register 294)

Model validity for these pressure registers:

- Register `271` (`refrigerant_pressure_bar`): valid on heat pump and only-cool/free-cooling models.
- Register `290` (`paf_pressure_bar`): valid only on only-cool/free-cooling models.
- Register `294` (`condenser_pressure_bar`): valid only on free-cooling models.
- The sampler reads register `287` (`odu_type`) and sets unsupported pressure metrics to `null`.

Pressure conversion behavior:

- Register scaling is applied first (for these pressure registers, raw is multiplied by 10 to get kPa).
- Then kPa is converted to bar (`bar = kPa / 100`).
- Equivalent direct formula for these registers: `bar = raw * 0.1`.
- Example: raw `180` -> `1800 kPa` -> `18.0 bar`.

When `PRESSURE_DEBUG_FIELDS=true`, the payload also includes for each pressure metric:

- `<metric_base>_raw` (raw register value)
- `<metric_base>_kpa` (scaled kPa before bar conversion)

Example for `refrigerant_pressure_bar`:

- `refrigerant_pressure_raw`
- `refrigerant_pressure_kpa`
- `refrigerant_pressure_bar`
