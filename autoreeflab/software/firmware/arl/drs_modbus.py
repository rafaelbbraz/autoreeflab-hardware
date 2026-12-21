# drs_modbus.py — T217: reading the Mean Well DRS-480-24 UPS power supply over Modbus RTU (RS-485), on the alerts Pico.
# Source: DRS-240/480 manual (cad/c8_energia/datasheets/DRS-240-480-manual.pdf, pp. 37–44 of the manual; read as an
# image in T216): DRS RJ45, DA = pin 7, DB = pin 6, GND_AUX = pin 8; 115 200 bit/s 8N1; address 0x80 + A1A0 (0x83 with
# nothing connected); input registers read with function 4; real value = read × factor (SCALING_FACTOR 0x00C0; the
# manual gives ×0.01 for voltage and current and ×0.1 for temperature). Modbus CRC-16, low byte first.
# The 3.3 V RS-485 transceiver is half-duplex: the direction pin goes to 1 to transmit and back to 0 to listen.

ADDRESS = 0x83
READ_VOUT, READ_IOUT, READ_TEMPERATURE_1 = 0x0060, 0x0061, 0x0062
FAULT_STATUS, CHG_STATUS, SYSTEM_STATUS = 0x0040, 0x00B8, 0x00C1
READ_VBAT, READ_IBAT, READ_BAT_TEMPERATURE = 0x00D3, 0x00D4, 0x00D5
# (register, factor, signed) — the battery current changes direction between charge and discharge
READINGS = {"vbat_V": (READ_VBAT, 0.01, False), "ibat_A": (READ_IBAT, 0.01, True), "tbat_C": (READ_BAT_TEMPERATURE, 0.1, True),
            "vout_V": (READ_VOUT, 0.01, False), "iout_A": (READ_IOUT, 0.01, False)}
FAULT_BITS = {0: "fan", 1: "temperature", 2: "overvoltage", 3: "overload", 4: "short_circuit", 5: "mains_failure",
              6: "output_off", 7: "high_temperature"}


def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def frame(address, function, register, value):
    q = bytes([address, function, register >> 8, register & 0xFF, value >> 8, value & 0xFF])
    c = crc16(q)
    return q + bytes([c & 0xFF, c >> 8])


def response(data, address, function):
    """checks address, function and CRC; returns the list of 16-bit registers (function 3/4)"""
    if len(data) < 5 or crc16(data[:-2]) != data[-2] | (data[-1] << 8):
        raise ValueError("wrong CRC or length")
    if data[0] != address:
        raise ValueError("another address")
    if data[1] == (function | 0x80):
        raise ValueError("Modbus exception %d" % data[2])
    if data[1] != function or data[2] != len(data) - 5:
        raise ValueError("response out of format")
    return [(data[3 + 2 * i] << 8) | data[4 + 2 * i] for i in range(data[2] // 2)]


def signed(v):
    return v - 0x10000 if v & 0x8000 else v


def faults(fault_status):
    return [n for b, n in FAULT_BITS.items() if fault_status & (1 << b)]


class DRS:
    """uart: object with write/read (machine.UART on the Pico); dir_pin: transceiver Pin (None = auto-direction)"""

    def __init__(self, uart, dir_pin=None, address=ADDRESS, sleep=None):
        self.uart, self.dir, self.addr = uart, dir_pin, address
        self.sleep = sleep or (lambda ms: None)

    def _register(self, reg, function=4):
        q = frame(self.addr, function, reg, 1)
        if self.dir is not None:
            self.dir.value(1)
        self.uart.write(q)
        self.sleep(1)                          # 8 bytes at 115 200 bit/s ≈ 0.7 ms
        if self.dir is not None:
            self.dir.value(0)
        self.sleep(6)                          # the manual gives up to 5 ms for the response
        r = self.uart.read(7) or b""
        return response(r, self.addr, function)[0]

    def read(self):
        """dict with vbat_V, ibat_A, tbat_C, vout_V, iout_A and the faults; a key is missing if its register does not answer"""
        out = {}
        for name, (reg, factor, is_signed) in READINGS.items():
            try:
                v = self._register(reg)
                out[name] = round((signed(v) if is_signed else v) * factor, 3)
            except Exception:
                pass
        try:
            out["faults"] = faults(self._register(FAULT_STATUS))
        except Exception:
            pass
        return out
