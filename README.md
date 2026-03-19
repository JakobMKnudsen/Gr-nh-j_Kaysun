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
