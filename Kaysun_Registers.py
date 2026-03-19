"""
Wired controller registers from manual pages 53-56.

Addresses covered: 0..9, 100..162, unit-scoped 200..299 (+ UnitAddress*100), and unit-scoped 2300..2303 (+ UnitAddress*200)
"""

from enum import Enum, IntFlag


class ModeSet(IntFlag):
    COOL = 1
    HEAT = 2
    DHW = 4
    OFF = 8


class ModelType(Enum):
    ONLY_COOL_FREE_COOLING = "only_cool_free_cooling"
    HEAT_PUMP_R32 = "heat_pump_r32"
    HEAT_PUMP_R290 = "heat_pump_r290"


class ClimateMode(Enum):
    COOL = "cool"
    HEAT = "heat"


class Toggle(Enum):
    DISABLE = 0
    ENABLE = 1


class UnitSystem(Enum):
    METRIC = 0
    INCH = 1


class SilentMode(Enum):
    STANDARD = 1
    SILENT = 2
    NIGHT_SILENT_1 = 3
    NIGHT_SILENT_2 = 4
    NIGHT_SILENT_3 = 5
    NIGHT_SILENT_4 = 6
    SUPER_SILENT = 7


class GlycolType(Enum):
    ETHYLENE = 0
    PROPYLENE = 1


class WaterCoilControlMode(Enum):
    AUTOMATIC = 0
    MANUAL_1 = 1
    MANUAL_2 = 2


class E9DetectionMethod(Enum):
    NO_RAKE_FLOW_BEFORE_WATER_PUMP_ON = 1
    DETECT_RAKE_FLOW_BEFORE_WATER_PUMP_ON = 2


class RunningMode(Enum):
    TURN_OFF = 1
    COOLING = 2
    HEATING = 3
    DHW = 4


class CurrentSilentMode(Enum):
    STANDARD = 1
    SILENT = 2
    SUPER_SILENT = 3
    NIGHT_SILENT_1 = 4
    NIGHT_SILENT_2 = 5
    NIGHT_SILENT_3 = 6
    NIGHT_SILENT_4 = 7


class PumpGroupStatus(Enum):
    MULTI_PUMP = 1
    SINGLE_PUMP = 0


class OduType(Enum):
    NORMAL_HEAT_PUMP = 0
    ONLY_COOL = 1
    FREE_COOLING = 2


REGISTERS = {
    0: {
        "name": "modeset",
        "enum": ModeSet,
        "allowed_values": [ModeSet.COOL, ModeSet.HEAT, ModeSet.DHW, ModeSet.OFF],
        "notes": [
            "DHW is only effective for DHW models and single-pump systems.",
            "Invalid when remote control of outside unit is ON.",
            "Only Cool/Free Cooling models can only be set to COOL or OFF.",
        ],
    },
    1: {
        "name": "set_two_temperature_a",
        "unit": "C",
        "limits": {
            ClimateMode.COOL.value: {
                ModelType.ONLY_COOL_FREE_COOLING.value: "max(-8, TSafe) .. 20",
                ModelType.HEAT_PUMP_R32.value: "-10 .. 25",
                ModelType.HEAT_PUMP_R290.value: "-5 .. 25",
            },
            ClimateMode.HEAT.value: {
                ModelType.ONLY_COOL_FREE_COOLING.value: "25 .. 55",
                f"{ModelType.HEAT_PUMP_R32.value}_normal": "25 .. 60",
                f"{ModelType.HEAT_PUMP_R32.value}_high_temp": "25 .. 65",
                f"{ModelType.HEAT_PUMP_R290.value}_normal": "25 .. 75",
                f"{ModelType.HEAT_PUMP_R290.value}_high_temp": "25 .. 85",
            },
        },
    },
    2: {
        "name": "set_two_temperature_b",
        "unit": "C",
        "limits": {
            ClimateMode.COOL.value: {
                ModelType.ONLY_COOL_FREE_COOLING.value: "max(-8, TSafe) .. 20",
                ModelType.HEAT_PUMP_R32.value: "-10 .. 25",
                ModelType.HEAT_PUMP_R290.value: "-5 .. 25",
            },
            ClimateMode.HEAT.value: {
                ModelType.ONLY_COOL_FREE_COOLING.value: "25 .. 55",
                f"{ModelType.HEAT_PUMP_R32.value}_normal": "25 .. 60",
                f"{ModelType.HEAT_PUMP_R32.value}_high_temp": "25 .. 65",
                f"{ModelType.HEAT_PUMP_R290.value}_normal": "25 .. 75",
                f"{ModelType.HEAT_PUMP_R290.value}_high_temp": "25 .. 85",
            },
        },
    },
    3: {
        "name": "offset_temperature",
        "aliases": ["OFFSET-C", "OFFSET-H"],
        "unit": "C",
        "limits": {
            ClimateMode.COOL.value: "0 .. 15",
            ClimateMode.HEAT.value: "0 .. 30",
        },
    },
    4: {
        "name": "water_set_temperature",
        "unit": "C",
        "limits": {
            "master_transmitter": "T5sMin .. T5sMax",
            f"{ModelType.HEAT_PUMP_R32.value}_normal": "30 .. 60",
            f"{ModelType.HEAT_PUMP_R32.value}_high_temp": "30 .. 70",
            f"{ModelType.HEAT_PUMP_R290.value}_normal": "20 .. 70",
            f"{ModelType.HEAT_PUMP_R290.value}_high_temp": "20 .. 80",
        },
        "notes": [
            "Available for single pump.",
            "Invalid for models without DHW function.",
        ],
    },
    5: {
        "name": "water_offset_temperature",
        "notes": ["Reserved set 0."],
    },
    6: {
        "name": "clear_lock_errors",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "0: invalid/no action.",
            "1: clear fault and clear all lock errors.",
            "Other values are invalid.",
        ],
    },
    7: {
        "name": "snow_blowing_switch",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    8: {
        "name": "reserved",
        "notes": ["Reserved."],
    },
    9: {
        "name": "unit_conversions",
        "enum": UnitSystem,
        "allowed_values": [UnitSystem.METRIC, UnitSystem.INCH],
    },
    100: {
        "name": "silent_mode",
        "enum": SilentMode,
        "allowed_values": [
            SilentMode.STANDARD,
            SilentMode.SILENT,
            SilentMode.NIGHT_SILENT_1,
            SilentMode.NIGHT_SILENT_2,
            SilentMode.NIGHT_SILENT_3,
            SilentMode.NIGHT_SILENT_4,
            SilentMode.SUPER_SILENT,
        ],
    },
    101: {
        "name": "double_setpoint_enable",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": ["Dual target temperature setting enable."],
    },
    102: {
        "name": "setpoint_cool_1",
        "unit": "C",
        "notes": ["First target temperature in cooling."],
        "limits": {
            ClimateMode.COOL.value: {
                ModelType.ONLY_COOL_FREE_COOLING.value: "max(-8, TSafe) .. 20",
                ModelType.HEAT_PUMP_R32.value: "-10 .. 25",
                ModelType.HEAT_PUMP_R290.value: "-5 .. 25",
            },
        },
    },
    103: {
        "name": "setpoint_cool_2",
        "unit": "C",
        "notes": ["Second target temperature in cooling."],
        "limits": {
            ClimateMode.COOL.value: {
                ModelType.ONLY_COOL_FREE_COOLING.value: "max(-8, TSafe) .. 20",
                ModelType.HEAT_PUMP_R32.value: "-10 .. 25",
                ModelType.HEAT_PUMP_R290.value: "-5 .. 25",
            },
        },
    },
    104: {
        "name": "setpoint_heat_1",
        "unit": "C",
        "notes": ["First target temperature in heating."],
        "limits": {
            ClimateMode.HEAT.value: {
                ModelType.ONLY_COOL_FREE_COOLING.value: "25 .. 55",
                f"{ModelType.HEAT_PUMP_R32.value}_normal": "25 .. 60",
                f"{ModelType.HEAT_PUMP_R32.value}_high_temp": "25 .. 65",
                f"{ModelType.HEAT_PUMP_R290.value}_normal": "25 .. 75",
                f"{ModelType.HEAT_PUMP_R290.value}_high_temp": "25 .. 85",
            },
        },
    },
    105: {
        "name": "setpoint_heat_2",
        "unit": "C",
        "notes": ["Second target temperature in heating."],
        "limits": {
            ClimateMode.HEAT.value: {
                ModelType.ONLY_COOL_FREE_COOLING.value: "25 .. 55",
                f"{ModelType.HEAT_PUMP_R32.value}_normal": "25 .. 60",
                f"{ModelType.HEAT_PUMP_R32.value}_high_temp": "25 .. 65",
                f"{ModelType.HEAT_PUMP_R290.value}_normal": "25 .. 75",
                f"{ModelType.HEAT_PUMP_R290.value}_high_temp": "25 .. 85",
            },
        },
    },
    106: {
        "name": "cool_mode_enable",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": ["Temperature compensation function setting in cooling."],
    },
    107: {
        "name": "t4_cool_1",
        "unit": "C",
        "notes": ["Temperature compensation point 1 in cooling mode."],
        "limits": "15 .. 30",
    },
    108: {
        "name": "t4_cool_2",
        "unit": "C",
        "notes": ["Temperature compensation point 2 in cooling mode."],
        "limits": "35 .. 45",
    },
    109: {
        "name": "offset_c",
        "unit": "C",
        "notes": ["Temperature compensation value in cooling."],
        "limits": "0 .. 15",
    },
    110: {
        "name": "heat_mode_enable",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": ["Temperature compensation function setting in heating."],
    },
    111: {
        "name": "t4_heat_1",
        "unit": "C",
        "notes": ["Temperature compensation point 1 in heating mode."],
        "limits": "-25 .. 15",
    },
    112: {
        "name": "t4_heat_2",
        "unit": "C",
        "notes": ["Temperature compensation point 2 in heating mode."],
        "limits": "15 .. 30",
    },
    113: {
        "name": "offset_h",
        "unit": "C",
        "notes": ["Temperature compensation value in heating."],
        "limits": "0 .. 30",
    },
    114: {
        "name": "forced_heat2_open",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Available for single pump.",
            "Before Electric Auxiliary Heating 2 is enabled, forced activation is not allowed.",
        ],
    },
    115: {
        "name": "dhw_switch",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": ["Water heating switch.", "Available for single pump."],
    },
    116: {
        "name": "two_cool_diff",
        "unit": "C",
        "notes": ["Differential temperature of unit outlet water in cooling."],
        "limits": "1 .. 5",
    },
    117: {
        "name": "two_heat_diff",
        "unit": "C",
        "notes": ["Differential temperature of unit outlet water in heating."],
        "limits": "1 .. 5",
    },
    118: {
        "name": "dt5_on",
        "unit": "C",
        "notes": [
            "Differential temperature of unit outlet water in water heating.",
            "The model without DHW function is invalid.",
        ],
        "limits": "2 .. 10",
    },
    119: {
        "name": "dt1s5",
        "unit": "C",
        "notes": ["Temperature difference of heat exchange in water heating."],
        "limits": "5 .. 20",
    },
    120: {
        "name": "tim_cap_adj",
        "unit": "s",
        "notes": ["Capacity adjustment period."],
        "limits": "60 .. 360",
        "step": 20,
    },
    121: {
        "name": "tw_cool_diff_tw_heat_diff",
        "unit": "C",
        "notes": ["Differential temperature of total outlet water."],
        "limits": {
            ClimateMode.COOL.value: "1 .. 5",
            ClimateMode.HEAT.value: "1 .. 5",
        },
    },
    122: {
        "name": "ratio_cool_first",
        "unit": "%",
        "notes": ["Initial startup ratio in cooling."],
        "limits": "5 .. 100",
        "step": 5,
    },
    123: {
        "name": "ratio_heat_first",
        "unit": "%",
        "notes": ["Initial startup ratio in heating."],
        "limits": "5 .. 100",
        "step": 5,
    },
    124: {
        "name": "t_diff_pro",
        "unit": "C",
        "notes": ["Protection of temperature difference between inlet and outlet water."],
        "limits": {
            "normal": "8 .. 15",
            "high_temperature": "8 .. 25",
        },
    },
    125: {
        "name": "t_frost",
        "unit": "min",
        "notes": ["Defrost period."],
        "limits": "20 .. 120",
        "step": 5,
    },
    126: {
        "name": "t_defrost_in",
        "unit": "C",
        "notes": ["Entry temperature of defrosting."],
        "limits": "-5 .. 5",
    },
    127: {
        "name": "t_frost_out",
        "unit": "C",
        "notes": ["Exit temperature of defrosting."],
        "limits": "-10 .. 10",
    },
    128: {
        "name": "heat1_enable",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": ["Auxiliary electric heater 1."],
    },
    129: {
        "name": "temp_auxheat1_on",
        "unit": "C",
        "notes": [
            "Available ambient temperature of auxiliary electric heater.",
            "Unavailable for Only Cool & Free Cooling.",
            "Pipe-assisted electric heating available ambient temperature needs to be <= HEAT1 heat pump stop working ambient temperature.",
        ],
        "limits": {
            "standard": "0 .. 10",
            "pipe_assisted_electric_heating": "-15 .. 10",
        },
    },
    130: {
        "name": "tw_heat1_on",
        "unit": "C",
        "notes": [
            "Opening water temperature of auxiliary electric heater.",
            "Turn-on water temperature must be lower than turn-off water temperature.",
            "Marked not valid for heat pump models in table note.",
        ],
        "limits": {
            "heat_pump": "0 .. 59",
        },
    },
    131: {
        "name": "tw_heat1_off",
        "unit": "C",
        "notes": [
            "Closing water temperature of auxiliary electric heater.",
            "Turn-off water temperature must be higher than turn-on water temperature.",
            "Marked not valid for heat pump models in table note.",
        ],
        "limits": {
            "heat_pump": "1 .. 60",
        },
    },
    132: {
        "name": "heat2_enable",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Auxiliary electric heater of water tank enabled/disabled.",
            "Available for single pump.",
            "Invalid for models without DHW function.",
        ],
    },
    133: {
        "name": "t_heat2_delay",
        "unit": "min",
        "notes": [
            "Delay opening time of auxiliary electric heater of water tank.",
            "Available for single pump.",
            "Invalid for models without DHW function.",
        ],
        "limits": "60 .. 240",
        "step": 5,
    },
    134: {
        "name": "dt5_heat2_off",
        "unit": "C",
        "notes": [
            "Hysteresis when auxiliary electric heater of water tank stops.",
            "Available for single pump.",
            "Invalid for models without DHW function.",
        ],
        "limits": "2 .. 10",
    },
    135: {
        "name": "t4_heat2_on",
        "unit": "C",
        "notes": [
            "Available ambient temperature of auxiliary electric heater of water tank.",
            "Available for single pump.",
            "Invalid for models without DHW function.",
            "Ambient temperature with electrically assisted heating available should be above HEAT2 heat pump stop working ambient temperature.",
        ],
        "limits": {
            "standard": "-5 .. 20",
            "with_electric_assist": "-15 .. 20",
        },
    },
    136: {
        "name": "switch_on_the_pump",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Startup of inverter water pump.",
            "Available for single pump.",
        ],
    },
    137: {
        "name": "ratio_pump",
        "unit": "%",
        "notes": [
            "Startup percentage of inverter water pump.",
            "Available for single pump.",
            "Startup percentage setting is not allowed until Enable is turned on.",
        ],
        "limits": "30 .. 100",
        "step": 5,
    },
    138: {
        "name": "modbus_enable",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Modbus write enable switch.",
            "Write operation valid/invalid controlled by this setting.",
        ],
    },
    139: {
        "name": "glycol_type",
        "enum": GlycolType,
        "allowed_values": [GlycolType.ETHYLENE, GlycolType.PROPYLENE],
        "notes": ["Available for Only Cool & Free Cooling."],
    },
    140: {
        "name": "percent_of_glycol",
        "unit": "%",
        "limits": "0 .. 50",
        "step": 5,
        "notes": ["Available for Only Cool & Free Cooling."],
    },
    141: {
        "name": "delta_paf",
        "unit": "mPa",
        "limits": "0 .. 20",
        "step": 5,
        "notes": [
            "Actual value * 100.",
            "5 corresponds to 0.05 mPa.",
            "PSI uses actual values 0, 5, 15, 20, 30.",
            "Available for Only Cool & Free Cooling.",
            "Heat pump models are marked not valid.",
        ],
    },
    142: {
        "name": "water_coil_control",
        "enum": WaterCoilControlMode,
        "allowed_values": [
            WaterCoilControlMode.AUTOMATIC,
            WaterCoilControlMode.MANUAL_1,
            WaterCoilControlMode.MANUAL_2,
        ],
        "notes": ["Available for Free Cooling."],
    },
    143: {
        "name": "dtws",
        "unit": "C",
        "limits": "1 .. 3",
        "notes": ["Available for Free Cooling."],
    },
    144: {
        "name": "dtmix",
        "unit": "C",
        "limits": "1 .. 3",
        "notes": ["Available for Free Cooling."],
    },
    145: {
        "name": "fcoffset",
        "unit": "C",
        "limits": "1 .. 15",
        "notes": ["Available for Free Cooling."],
    },
    146: {
        "name": "fchy",
        "unit": "C",
        "limits": "1 .. 3",
        "notes": ["Available for Free Cooling."],
    },
    147: {
        "name": "twi_o_abnormal",
        "unit": "C",
        "limits": "1 .. 5",
    },
    148: {
        "name": "low_outlet_waterf_control",
        "unit": "C",
        "limits": {
            ModelType.HEAT_PUMP_R32.value: "-10 .. 25",
            ModelType.HEAT_PUMP_R290.value: "-5 .. 25",
        },
    },
    149: {
        "name": "energy_saving_switch",
        "unit": "%",
        "limits": "40 .. 100",
        "step": 10,
        "notes": ["100 means energy saving mode is off."],
    },
    150: {
        "name": "set_e9_time",
        "unit": "s",
        "limits": "2 .. 20",
    },
    151: {
        "name": "e9_detection_method",
        "enum": E9DetectionMethod,
        "allowed_values": [
            E9DetectionMethod.NO_RAKE_FLOW_BEFORE_WATER_PUMP_ON,
            E9DetectionMethod.DETECT_RAKE_FLOW_BEFORE_WATER_PUMP_ON,
        ],
        "notes": [
            "1: Rake flow is not detected before water pump is turned on.",
            "2: Detecting rake flow before water pumps are turned on.",
        ],
    },
    152: {
        "name": "invert_pump_min_ratio",
        "unit": "%",
        "notes": [
            "Adjustment range of 5 %.",
            "Multi-pump DHW models are effective.",
            "Upper bound depends on invert_pump_max_ratio: 40 .. min(100, max_ratio).",
        ],
    },
    153: {
        "name": "invert_pump_max_ratio",
        "unit": "%",
        "notes": [
            "Adjustment range of 5 %.",
            "Multi-pump DHW models are effective.",
            "Lower bound depends on invert_pump_min_ratio: max(70, min_ratio) .. 100.",
        ],
    },
    154: {
        "name": "pump_on_time",
        "unit": "min",
        "limits": "5 .. 60",
        "step": 5,
    },
    155: {
        "name": "pump_off_time",
        "unit": "min",
        "limits": "0 .. 60",
        "step": 5,
    },
    156: {
        "name": "tw_cool_diff",
        "unit": "C",
        "limits": "1 .. 5",
        "notes": [
            "Cool mode differential temperature of total outlet water.",
            "Normal heat pump models: effective for main unit only when setting mode is heating.",
        ],
    },
    157: {
        "name": "tw_heat_diff",
        "unit": "C",
        "limits": "1 .. 5",
        "notes": [
            "Heat mode differential temperature of total outlet water.",
            "Unavailable for Only Cool & Free Cooling.",
            "Normal heat pump models: effective for main unit only when setting mode is heating.",
        ],
    },
    158: {
        "name": "dtw_heat1_on",
        "unit": "C",
        "notes": ["Electric heater 1 activation differential temperature."],
        "limits": "1 .. 10",
    },
    159: {
        "name": "electric_heater_delayed_activation",
        "unit": "min",
        "limits": "15 .. 120",
        "step": 5,
    },
    160: {
        "name": "t4_heatpump_off1",
        "unit": "C",
        "notes": [
            "Ambient temperature for heat pump shutdown (HEAT1).",
            "HEAT1 heat pump stop working ambient temperature should be <= pipe-assisted electric heating available ambient temperature.",
        ],
        "limits": "-30 .. 10",
    },
    161: {
        "name": "forced_heat1_open",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": ["Forced activation of pipeline electric heating."],
    },
    162: {
        "name": "t4_heatpump_off2",
        "unit": "C",
        "notes": [
            "Ambient temperature for heat pump shutdown (HEAT2).",
            "HEAT2 heat pump stop working ambient temperature should be < water tank electric auxiliary heat available ambient temperature.",
        ],
        "limits": "-30 .. 10",
    },
}


UNIT_SCOPED_REGISTERS = {
    # Address formula: <base> + (UnitAddress * 100)
    200: {
        "name": "reserved",
        "unit_scope": "selected_unit",
        "notes": ["Reserved."],
    },
    201: {
        "name": "heat2_enable_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Auxiliary electric heater HEAT2 of selected unit enabled.",
            "Multi-pump DHW models are valid.",
        ],
    },
    202: {
        "name": "forced_heat2_on_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Auxiliary electric heater HEAT2 forced ON for selected unit.",
            "Multi-pump DHW models are valid.",
            "Setting HEAT2 switch state is not allowed until HEAT2 is valid.",
            "Automatic zeroing occurs after line-control command to external unit.",
        ],
    },
    203: {
        "name": "t_heat2_delay_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "min",
        "limits": "60 .. 240",
        "step": 5,
        "notes": [
            "Delay opening time of auxiliary electric heater HEAT2 of selected unit.",
            "Multi-pump DHW models are valid.",
        ],
    },
    204: {
        "name": "dt5_heat2_off_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "limits": "2 .. 10",
        "notes": [
            "Hysteresis when auxiliary electric heater HEAT2 of selected unit stops.",
            "Multi-pump DHW models are valid.",
        ],
    },
    205: {
        "name": "t4_heat2_on_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "limits": "-15 .. 20",
        "notes": [
            "Available ambient temperature of auxiliary electric heater HEAT2 of selected unit.",
            "Multi-pump DHW models are valid.",
            "Ambient temperature with electrically assisted heating available should be above HEAT2 heat pump stop working ambient temperature.",
        ],
    },
    206: {
        "name": "dhw_switch_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Water heating function of selected unit enabled/disabled.",
            "Multi-pump DHW models are valid.",
            "After turning on hot water heating, DHW mode 0 is automatically set to off.",
        ],
    },
    207: {
        "name": "dhw_mode_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Water heating function switch of selected unit.",
            "Multi-pump DHW models are valid.",
            "This register cannot be written before water heating function is enabled.",
        ],
    },
    208: {
        "name": "dhw_first_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Water heating priority of selected unit.",
            "Multi-pump DHW models are valid.",
        ],
    },
    209: {
        "name": "cool_max_time_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "min",
        "limits": "30 .. 1440",
        "step": 30,
        "notes": [
            "Maximum cooling time in water heating mode of selected unit.",
            "Multi-pump DHW models are valid.",
        ],
    },
    210: {
        "name": "cool_min_time_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "min",
        "limits": "30 .. 1440",
        "step": 30,
        "notes": [
            "Minimum cooling time in water heating mode of selected unit.",
            "Multi-pump DHW models are valid.",
        ],
    },
    211: {
        "name": "heat_max_time_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "min",
        "limits": "30 .. 1440",
        "step": 30,
        "notes": [
            "Maximum heating time in water heating mode of selected unit.",
            "Multi-pump DHW models are valid.",
        ],
    },
    212: {
        "name": "heat_min_time_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "min",
        "limits": "30 .. 1440",
        "step": 30,
        "notes": [
            "Minimum heating time in water heating mode of selected unit.",
            "Multi-pump DHW models are valid.",
        ],
    },
    213: {
        "name": "dhw_max_time_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "min",
        "limits": "30 .. 1440",
        "step": 30,
        "notes": [
            "Maximum water heating time in water heating mode of selected unit.",
            "Multi-pump DHW models are valid.",
        ],
    },
    214: {
        "name": "dhw_min_time_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "min",
        "limits": "30 .. 1440",
        "step": 30,
        "notes": [
            "Minimum water heating time in water heating mode of selected unit.",
            "Multi-pump DHW models are valid.",
        ],
    },
    215: {
        "name": "switch_on_pump_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Startup of inverter water pump of selected unit.",
            "Multi-pump effective.",
        ],
    },
    216: {
        "name": "ratio_pump_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "%",
        "limits": "30 .. 100",
        "step": 5,
        "notes": [
            "Startup percentage of inverter water pump of selected unit.",
            "Multi-pump effective.",
        ],
    },
    217: {
        "name": "t5s_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "notes": ["Water set temperature of selected unit.", "Multi-pump DHW models are valid."],
        "limits": {
            f"{ModelType.HEAT_PUMP_R32.value}_normal": "30 .. 60",
            f"{ModelType.HEAT_PUMP_R32.value}_high_temp": "30 .. 70",
            f"{ModelType.HEAT_PUMP_R290.value}_normal": "20 .. 70",
            f"{ModelType.HEAT_PUMP_R290.value}_high_temp": "20 .. 80",
            "minimum": "-80",
        },
    },
    240: {
        "name": "running_mode_selected_unit",
        "unit_scope": "selected_unit",
        "enum": RunningMode,
        "allowed_values": [
            RunningMode.TURN_OFF,
            RunningMode.COOLING,
            RunningMode.HEATING,
            RunningMode.DHW,
        ],
    },
    241: {
        "name": "current_silent_mode_selected_unit",
        "unit_scope": "selected_unit",
        "enum": CurrentSilentMode,
        "allowed_values": [
            CurrentSilentMode.STANDARD,
            CurrentSilentMode.SILENT,
            CurrentSilentMode.SUPER_SILENT,
            CurrentSilentMode.NIGHT_SILENT_1,
            CurrentSilentMode.NIGHT_SILENT_2,
            CurrentSilentMode.NIGHT_SILENT_3,
            CurrentSilentMode.NIGHT_SILENT_4,
        ],
    },
    242: {
        "name": "dhw_set_temperature_t5s_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "notes": [
            "Set temperature for heating water.",
            "Single pump system: all outdoor units share same value.",
            "Multi-pump system: each outdoor unit has independent set value.",
        ],
    },
    243: {
        "name": "dhw_set_temperature_b_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Reserved set 0.", "Data content marked reserved."],
    },
    244: {
        "name": "twi_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
        "notes": ["Unit inlet water temperature.", "255 indicates invalid data."],
    },
    245: {
        "name": "two_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
        "notes": ["Unit outlet water temperature.", "255 indicates invalid data."],
    },
    246: {
        "name": "tw_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
        "notes": [
            "Total outlet water temperature.",
            "Only data from main unit 0 is valid.",
            "255 indicates invalid data.",
        ],
    },
    247: {
        "name": "t4_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
        "notes": [
            "Outdoor ambient temperature.",
            "Only data from main unit 0 is valid.",
            "255 indicates invalid data.",
        ],
    },
    248: {
        "name": "compressor_speed_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "Hz",
    },
    249: {
        "name": "compressor_1_current_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "A",
    },
    250: {
        "name": "fan1_speed_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Actual rotation speed."],
    },
    251: {
        "name": "fan2_speed_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Actual rotation speed."],
    },
    252: {
        "name": "fan3_speed_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Actual rotation speed."],
    },
    253: {
        "name": "exva_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Actual rotation speed."],
    },
    254: {
        "name": "exvb_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Actual rotation speed."],
    },
    255: {
        "name": "exvc_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Actual rotation speed."],
    },
    256: {
        "name": "sv4_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    257: {
        "name": "sv5_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    258: {
        "name": "sv8a_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    259: {
        "name": "sv8b_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    260: {
        "name": "four_way_valve_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    261: {
        "name": "water_pump_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    262: {
        "name": "sv1_state_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    263: {
        "name": "sv2_state_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    264: {
        "name": "heat1_state_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": ["Only data from main unit 0 is valid."],
    },
    265: {
        "name": "heat2_state_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "Non-heating water heater models are not equipped with this feature; data is invalid.",
        ],
    },
    266: {
        "name": "tp1_discharge_temperature_1_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    267: {
        "name": "th_suction_temperature_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    268: {
        "name": "t3_temperature_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
        "notes": ["Minimum of T3A and T3B values."],
    },
    269: {
        "name": "tz_temperature_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    270: {
        "name": "t5_temperature_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
        "notes": [
            "Non-heating water heater models are not equipped with this feature; data is invalid.",
        ],
    },
    271: {
        "name": "pressure_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "kPa",
        "scale": 10,
        "invalid_value": 0,
        "notes": [
            "Heat pump models: P pressure.",
            "Only Cool & Free Cooling models: EVA pressure.",
        ],
    },
    272: {
        "name": "mainboard_error_or_protect_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Modbus fault code analysis."],
    },
    273: {
        "name": "mainboard_last_error_or_protect_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Modbus fault code analysis."],
    },
    274: {
        "name": "hmi_software_version_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["Modbus fault code analysis entry."],
    },
    275: {
        "name": "tp2_discharge_temperature_2_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    276: {
        "name": "t5s_min_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
        "notes": [
            "Non-heating water heater models are not equipped with this feature; data is invalid.",
        ],
    },
    277: {
        "name": "t6a_temperature_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    278: {
        "name": "wire_control_error_selected_unit",
        "unit_scope": "selected_unit",
        "notes": ["List of outdoor unit fault codes."],
    },
    279: {
        "name": "sv6_state_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    280: {
        "name": "compressor_2_current_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "A",
    },
    281: {
        "name": "unit_capacity_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "kW",
    },
    282: {
        "name": "defrost_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    283: {
        "name": "anti_freezing_electric_heater_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
    },
    284: {
        "name": "remote_control_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": ["External unit address reading valid for No. 0."],
    },
    285: {
        "name": "fct_working_state_selected_unit",
        "unit_scope": "selected_unit",
        "enum": Toggle,
        "allowed_values": [Toggle.DISABLE, Toggle.ENABLE],
        "notes": [
            "External unit address reading valid for No. 0.",
            "Valid only if the main unit enters FCT2/FCT3.",
        ],
    },
    286: {
        "name": "pump_group_status_selected_unit",
        "unit_scope": "selected_unit",
        "enum": PumpGroupStatus,
        "allowed_values": [PumpGroupStatus.MULTI_PUMP, PumpGroupStatus.SINGLE_PUMP],
    },
    287: {
        "name": "odu_type_selected_unit",
        "unit_scope": "selected_unit",
        "enum": OduType,
        "allowed_values": [OduType.NORMAL_HEAT_PUMP, OduType.ONLY_COOL, OduType.FREE_COOLING],
    },
    288: {
        "name": "t5s_max_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "notes": [
            "Non-heating water heater models are not equipped with this feature; data is invalid.",
        ],
    },
    289: {
        "name": "tsafe_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "notes": ["Valid for Only Cool/Free Cooling models."],
    },
    290: {
        "name": "paf_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "kPa",
        "scale": 10,
        "notes": [
            "Valid for Only Cool/Free Cooling models.",
            "Invalid for heat pump model.",
        ],
    },
    291: {
        "name": "taf1_inlet_bphe_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    292: {
        "name": "mainboard_software_version_selected_unit",
        "unit_scope": "selected_unit",
        "notes": [
            "Current main board program version number.",
            "Old heat pump model may not provide this value.",
            "If value is 0, it indicates external unit does not have this data.",
        ],
    },
    293: {
        "name": "mainboard_eeprom_version_selected_unit",
        "unit_scope": "selected_unit",
        "notes": [
            "Current main control board EEPROM program version number.",
            "Old heat pump model may not provide this value.",
            "If value is 0, it indicates external unit does not have this data.",
        ],
    },
    294: {
        "name": "cond_pressure_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "kPa",
        "scale": 10,
        "invalid_value": 0,
        "notes": [
            "Valid for Free Cooling models.",
            "Old heat pump model may not provide this value.",
        ],
    },
    295: {
        "name": "t6b_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    296: {
        "name": "taf2_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    297: {
        "name": "tfin1_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    298: {
        "name": "tfin2_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    299: {
        "name": "tfin3_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
        "notes": ["Table marks this as reserved."],
    },
}


UNIT_SCOPED_REGISTERS_X200 = {
    # Address formula: <base> + (UnitAddress * 200)
    2300: {
        "name": "invert_pump_running_percent_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "%",
        "limits": "0 .. 100",
    },
    2301: {
        "name": "dsh_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    2302: {
        "name": "ssh_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
    2303: {
        "name": "csh_temp_selected_unit",
        "unit_scope": "selected_unit",
        "unit": "C",
        "invalid_value": 255,
    },
}


UNIT_SCOPED_ADDRESS_RULE = {
    "formula": "address = base + (unit_address * 100)",
    "alternate_formula": "address = base + (unit_address * 200)",
    "unit_address_range": "0..15",
    "write_note": "For FC06/FC16 writes beyond allowed scope, exception code is returned.",
    "host0_note": "Unit address 0 corresponds to host 0.",
}
