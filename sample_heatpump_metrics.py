#!/usr/bin/env python3
"""
Poll selected Kaysun heat pump Modbus registers and publish flat JSON metrics to MQTT.

Topic default: AAU/Groenhoej/HeatPump/metrics
"""

from __future__ import annotations

import json
import logging
import os
import signal
import sys
import time
from dataclasses import dataclass
from typing import Dict, FrozenSet, Optional

from dotenv import load_dotenv
import paho.mqtt.client as mqtt
from pymodbus.client import ModbusSerialClient
from pymodbus.exceptions import ModbusException


@dataclass(frozen=True)
class MetricDef:
    key: str
    address: int
    scale: float = 1.0
    scale_as_multiplier: bool = False
    kpa_to_bar: bool = False
    valid_odu_types: Optional[FrozenSet[int]] = None
    invalid_value: Optional[int] = None
    enum_map: Optional[Dict[int, str]] = None


ODU_TYPE_NORMAL_HEAT_PUMP = 0
ODU_TYPE_ONLY_COOL = 1
ODU_TYPE_FREE_COOLING = 2

ODU_TYPE_MAP = {
    ODU_TYPE_NORMAL_HEAT_PUMP: "normal_heat_pump",
    ODU_TYPE_ONLY_COOL: "only_cool",
    ODU_TYPE_FREE_COOLING: "free_cooling",
}


def build_metrics(unit_address: int) -> list[MetricDef]:
    def u100(base: int) -> int:
        return base + (unit_address * 100)

    def u200(base: int) -> int:
        return base + (unit_address * 200)

    return [
        MetricDef("running_mode", u100(240), enum_map={1: "off", 2: "cooling", 3: "heating", 4: "dhw"}),
        MetricDef(
            "silent_mode",
            u100(241),
            enum_map={1: "standard", 2: "silent", 3: "super_silent", 4: "night_1", 5: "night_2", 6: "night_3", 7: "night_4"},
        ),
        MetricDef("water_temp_in_c", u100(244), invalid_value=255),
        MetricDef("water_temp_out_c", u100(245), invalid_value=255),
        MetricDef("water_temp_total_out_c", u100(246), invalid_value=255),
        MetricDef("outdoor_temp_c", u100(247), invalid_value=255),
        MetricDef("compressor_speed_hz", u100(248)),
        MetricDef("compressor_1_current_a", u100(249)),
        MetricDef("fan_1_speed", u100(250)),
        MetricDef("fan_2_speed", u100(251)),
        MetricDef("fan_3_speed", u100(252)),
        MetricDef("water_pump_on", u100(261), enum_map={0: "off", 1: "on"}),
        MetricDef("refrigerant_pressure_bar", u100(271), scale=10.0, scale_as_multiplier=True, kpa_to_bar=True, invalid_value=0),
        MetricDef("compressor_2_current_a", u100(280)),
        MetricDef("defrost_active", u100(282), enum_map={0: "off", 1: "on"}),
        MetricDef(
            "paf_pressure_bar",
            u100(290),
            scale=10.0,
            scale_as_multiplier=True,
            kpa_to_bar=True,
            valid_odu_types=frozenset({ODU_TYPE_ONLY_COOL, ODU_TYPE_FREE_COOLING}),
        ),
        MetricDef(
            "condenser_pressure_bar",
            u100(294),
            scale=10.0,
            scale_as_multiplier=True,
            kpa_to_bar=True,
            valid_odu_types=frozenset({ODU_TYPE_FREE_COOLING}),
            invalid_value=0,
        ),
        MetricDef("invert_pump_running_percent", u200(2300), invalid_value=255),
        MetricDef("dsh_temp_c", u200(2301), invalid_value=255),
        MetricDef("ssh_temp_c", u200(2302), invalid_value=255),
        MetricDef("csh_temp_c", u200(2303), invalid_value=255),
    ]


def env_str(name: str, default: str) -> str:
    return os.getenv(name, default)


def env_int(name: str, default: int) -> int:
    return int(os.getenv(name, str(default)))


def env_float(name: str, default: float) -> float:
    return float(os.getenv(name, str(default)))


def env_bool(name: str, default: bool = False) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


def read_register(client: ModbusSerialClient, function: str, address: int) -> int:
    if function == "holding":
        result = client.read_holding_registers(address=address, count=1)
    elif function == "input":
        result = client.read_input_registers(address=address, count=1)
    else:
        raise ValueError(f"Unsupported MODBUS_FUNCTION: {function}")

    if result.isError():
        raise ModbusException(str(result))

    return int(result.registers[0])


def decode_metric(raw: int, definition: MetricDef):
    if definition.invalid_value is not None and raw == definition.invalid_value:
        return None

    if definition.enum_map:
        return definition.enum_map.get(raw, f"unknown_{raw}")

    value = raw

    if definition.scale != 1.0:
        if definition.scale_as_multiplier:
            value = value * definition.scale
        else:
            value = value / definition.scale

    if definition.kpa_to_bar:
        value = value / 100.0

    if isinstance(value, float):
        return round(value, 3)

    return value


def pressure_debug_base_key(metric_key: str) -> str:
    if metric_key.endswith("_bar"):
        return metric_key[:-4]
    return metric_key


def build_clients():
    modbus = ModbusSerialClient(
        port=env_str("MODBUS_PORT", "/dev/ttyUSB0"),
        baudrate=env_int("MODBUS_BAUDRATE", 9600),
        bytesize=env_int("MODBUS_BYTESIZE", 8),
        parity=env_str("MODBUS_PARITY", "N"),
        stopbits=env_int("MODBUS_STOPBITS", 1),
        timeout=env_float("MODBUS_TIMEOUT", 1.0),
    )

    mqtt_client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=env_str("MQTT_CLIENT_ID", "kaysun-metrics"),
        protocol=mqtt.MQTTv311,
    )

    username = os.getenv("MQTT_USERNAME")
    password = os.getenv("MQTT_PASSWORD")
    if username:
        mqtt_client.username_pw_set(username, password)

    if env_bool("MQTT_TLS", False):
        mqtt_client.tls_set()

    return modbus, mqtt_client


def main() -> int:
    load_dotenv()

    logging.basicConfig(
        level=logging.DEBUG if env_bool("DEBUG", False) else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    slave_id = env_int("MODBUS_SLAVE_ID", 1)
    function = env_str("MODBUS_FUNCTION", "holding").strip().lower()
    unit_address = env_int("UNIT_ADDRESS", 0)

    interval = env_float("POLL_INTERVAL_SEC", 10.0)
    mqtt_host = env_str("MQTT_HOST", "127.0.0.1")
    mqtt_port = env_int("MQTT_PORT", 1883)
    mqtt_topic = env_str("MQTT_TOPIC", "AAU/Groenhoej/HeatPump/metrics")
    mqtt_qos = env_int("MQTT_QOS", 0)
    mqtt_retain = env_bool("MQTT_RETAIN", False)
    pressure_debug_fields = env_bool("PRESSURE_DEBUG_FIELDS", False)

    metrics = build_metrics(unit_address)
    odu_type_address = 287 + (unit_address * 100)
    modbus, mqtt_client = build_clients()

    stop = False

    def _handle_stop(_sig, _frame):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGINT, _handle_stop)
    signal.signal(signal.SIGTERM, _handle_stop)

    logging.info(
        "Starting metrics sampler: slave=%s unit=%s function=%s poll=%.1fs topic=%s",
        slave_id,
        unit_address,
        function,
        interval,
        mqtt_topic,
    )

    mqtt_client.connect_async(mqtt_host, mqtt_port, keepalive=60)
    mqtt_client.loop_start()

    try:
        while not stop:
            if not modbus.connected:
                if not modbus.connect():
                    logging.warning("Modbus connect failed; retrying in %.1fs", interval)
                    time.sleep(interval)
                    continue
                logging.info("Modbus connected on %s", env_str("MODBUS_PORT", "/dev/ttyUSB0"))

            modbus.unit_id = slave_id
            payload: Dict[str, object] = {}
            payload["_timestamp"] = int(time.time())

            odu_type_raw: Optional[int] = None
            try:
                odu_type_raw = read_register(modbus, function, odu_type_address)
                payload["odu_type"] = ODU_TYPE_MAP.get(odu_type_raw, f"unknown_{odu_type_raw}")
            except Exception as exc:
                logging.warning("Read failed for odu_type at %d: %s", odu_type_address, exc)
                payload["odu_type"] = None

            for metric in metrics:
                if metric.valid_odu_types is not None and (
                    odu_type_raw is None or odu_type_raw not in metric.valid_odu_types
                ):
                    payload[metric.key] = None
                    if pressure_debug_fields and metric.kpa_to_bar:
                        base = pressure_debug_base_key(metric.key)
                        payload[f"{base}_raw"] = None
                        payload[f"{base}_kpa"] = None
                    continue
                try:
                    raw = read_register(modbus, function, metric.address)
                    payload[metric.key] = decode_metric(raw, metric)
                    if pressure_debug_fields and metric.kpa_to_bar:
                        base = pressure_debug_base_key(metric.key)
                        if metric.invalid_value is not None and raw == metric.invalid_value:
                            payload[f"{base}_raw"] = None
                            payload[f"{base}_kpa"] = None
                        else:
                            kpa = raw * metric.scale if metric.scale_as_multiplier else raw / metric.scale
                            payload[f"{base}_raw"] = raw
                            payload[f"{base}_kpa"] = round(float(kpa), 3)
                except Exception as exc:
                    logging.warning("Read failed for %s at %d: %s", metric.key, metric.address, exc)
                    payload[metric.key] = None
                    if pressure_debug_fields and metric.kpa_to_bar:
                        base = pressure_debug_base_key(metric.key)
                        payload[f"{base}_raw"] = None
                        payload[f"{base}_kpa"] = None

            body = json.dumps(payload, separators=(",", ":"), ensure_ascii=True)
            info = mqtt_client.publish(mqtt_topic, body, qos=mqtt_qos, retain=mqtt_retain)
            if info.rc != mqtt.MQTT_ERR_SUCCESS:
                logging.warning("MQTT publish rc=%s", info.rc)
            else:
                logging.info("Published %d metrics to %s", len(metrics), mqtt_topic)

            time.sleep(interval)

    except KeyboardInterrupt:
        pass
    finally:
        try:
            modbus.close()
        except Exception:
            pass
        try:
            mqtt_client.loop_stop()
            mqtt_client.disconnect()
        except Exception:
            pass

    logging.info("Stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
