# 8-bit unsigned custom CPU emulator
# Word size: 1 byte (0x00 - 0xFF)
# Registers: 16 general purpose (R0-R15)
# Architecture: 2-byte instructions (opcode + argument)

import time
import random
import sys
import os

version = "1.1.0"

try:
    bootFile = sys.argv[1]
except IndexError:
    bootFile = input() or "boot.asm"

with open(bootFile, "rb") as file:
    boot = list(file.read())

memory    = [0x00]  * 256
registers = [0x00]  * 16
flags     = [False] * 3

disks = {
    0x00: "",
    0x01: "disk1.bin",
    0x02: "disk2.bin",
    0x03: "disk3.bin",
    0x04: "disk4.bin",
    0x05: "serial1.txt",
    0x06: "serial2.txt",
    0x07: "serial3.txt",
    0x08: "serial4.txt",
    0x09: "serial0.txt",
    0x0A: "shared0.bin",
    0x0B: "shared0.bin",
    0x0C: "shared1.bin",
    0x0D: "shared1.bin",
    0x0E: "output1",
    0x0F: "output2",
    0x10: "system.log"
}

_strg_dev = disks[0]
_strg_crsr = 0

definitions = {

}

_stk_rtn   = []

_stk_point = 255
_stk_pnt   = [0x00] * 256

sel_reg   = 0

PC = 0
_CLOCK_PRD = 100 # Sim Clock Hz - Note it is the PERIOD, and not WAIT TIME; so define num of Hz/s.

settings = {
    # THE FORBIDDEN REALM
    "debugMode": False # Once baked into the silicon of the CPU dev boards, here it is. EXTRA VERBOSE!
}

def read_storage(address):
    try:
        with open(_strg_dev, "rb") as f:
            f.seek(address)
            byte = f.read(1)
            return byte[0] if byte else 0x00
    except FileNotFoundError:
        flags[0] = True
        return 0x00

def write_storage(address, value):
    try:
        with open(_strg_dev, "r+b") as f:
            f.seek(address)
            f.write(bytes([value]))
    except FileNotFoundError:
        with open(_strg_dev, "wb") as f:
            f.write(bytes(256))
        write_storage(address, value)

def isEven(int):                  return int % 2 == 0
def verbose(string):              print(str(string)+"\n" if settings["debugMode"] else "",end="")
def ensure_bootable(item):        return isEven(len(item)) and len(item)>2
def ensure(boolOp, OutputFlag=2): flags[OutputFlag] = boolOp == True
def read_memory(address):         return 0x01 if address >= len(memory) else memory[address]
def read_boot(address):           return 0x01 if address >= len(boot) else boot[address]
def auto_flag(result):
    flags[0] = result > 0xFF
    flags[1] = (result & 0xFF) % 2 == 0
    flags[2] = (result & 0xFF) == 0
    return result & 0xFF

while True:
    if not ensure_bootable(boot): break

    opcode = read_boot(PC)
    arg    = read_boot(PC + 1)

    verbose(opcode)
    verbose(arg)

    match opcode:
        case 0x00:   # HLT
            break
        case 0x01:   # NOP
            pass
        case 0x02:   # CLC
            flags[0] = False
        case 0x03:   # CLZ
            flags[2] = False
        case 0x04:   # DEFN
            definitions[arg] = PC
        case 0x05:   # RETN
            PC = _stk_rtn.pop()
        case 0x06:   # RAND
            flags[2] = random.choice([True,False])
        case 0x07:   # RANA
            registers[sel_reg] = (registers[sel_reg] << 1) & 0xFF | random.randint(0, 1)
        case 0x08:   # None
            pass
        case 0x09:   # None
            pass
        case 0x0A:   # None
            pass
        case 0x0B:   # CLKA
            _CLOCK_PRD += arg
        case 0x0C:   # CLKS
            _CLOCK_PRD -= arg
        case 0x0D:   # CLKR
            _CLOCK_PRD = 100
        case 0x0E:   # CLKD
            _CLOCK_PRD -= 1
        case 0x0F:   # CLKI
            _CLOCK_PRD += 1
        case 0x10:   # SET
            sel_reg = arg & 0x0F
        case 0x11:   # SETI
            sel_reg = (sel_reg + 1) % 16
            flags[0] = (sel_reg == 0)
        case 0x12:   # SETD
            sel_reg = (sel_reg - 1) % 16
            flags[0] = (sel_reg == 15)
        case 0x13:   # SETW
            registers[sel_reg] = arg
        case 0x14:   # SETC
            ensure(sel_reg > 0x0F)
            if sel_reg > 0x0F:
                pass
            registers[sel_reg] = registers[arg]
        case 0x15:   # SETM
            ensure(len(memory) >= sel_reg)
            if len(memory) >= sel_reg:
                pass
            memory[arg] = registers[sel_reg]
        case 0x16:   # SETR
            ensure(sel_reg >= len(memory))
            if sel_reg >= len(memory):
                pass
            registers[sel_reg] = memory[arg]
        case 0x17:   # CALL
            _stk_rtn.append(PC)
            PC = definitions[arg] - 2
        case 0x18:   # SETN
            registers[sel_reg] = memory[registers[sel_reg]]
        case 0x19:   # None
            pass
        case 0x1A:   # None
            pass
        case 0x1B:   # None
            pass
        case 0x1C:   # None
            pass
        case 0x1D:   # None
            pass
        case 0x1E:   # PUSH
            _stk_pnt[_stk_point] = registers[sel_reg]
            _stk_point -= 1
            flags[0] = (_stk_point < 0)
        case 0x1F:   # POP
            _stk_point += 1
            registers[sel_reg] = _stk_pnt[_stk_point]
            flags[0] = (_stk_point > 255)
        case 0x20:   # None
            pass
        case 0x21:   # None
            pass
        case 0x22:   # None
            pass
        case 0x23:   # None
            pass
        case 0x24:   # None
            pass
        case 0x25:   # None
            pass
        case 0x26:   # None
            pass
        case 0x27:   # None
            pass
        case 0x28:   # None
            pass
        case 0x29:   # None
            pass
        case 0x2A:   # None
            pass
        case 0x2B:   # None
            pass
        case 0x2C:   # None
            pass
        case 0x2D:   # None
            pass
        case 0x2E:   # None
            pass
        case 0x2F:   # None
            pass
        case 0x30:   # ADD
            registers[sel_reg] = auto_flag(registers[sel_reg] + arg)
        case 0x31:   # SUB
            registers[sel_reg] = auto_flag(registers[sel_reg] - arg)
        case 0x32:   # MUL
            registers[sel_reg] = auto_flag(registers[sel_reg] * arg)
        case 0x33:   # DIV
            registers[sel_reg] = auto_flag(registers[sel_reg] // arg)
        case 0x34:   # MOD
            registers[sel_reg] = auto_flag(registers[sel_reg] % arg)
        case 0x35:   # None
            pass
        case 0x36:   # None
            pass
        case 0x37:   # None
            pass
        case 0x38:   # None
            pass
        case 0x39:   # None
            pass
        case 0x3A:   # None
            pass
        case 0x3B:   # None
            pass
        case 0x3C:   # None
            pass
        case 0x3D:   # None
            pass
        case 0x3E:   # None
            pass
        case 0x3F:   # None
            pass
        case 0x40:   # INC
            registers[sel_reg] = auto_flag(registers[sel_reg] + 1)
        case 0x41:   # DEC
            registers[sel_reg] = auto_flag(registers[sel_reg] - 1)
        case 0x42:   # CMP
            flags[2] = arg == registers[sel_reg]
        case 0x43:   # CMPR
            flags[2] = registers[arg] == registers[sel_reg]
        case 0x44:   # None
            pass
        case 0x45:   # None
            pass
        case 0x46:   # None
            pass
        case 0x47:   # None
            pass
        case 0x48:   # None
            pass
        case 0x49:   # None
            pass
        case 0x4A:   # None
            pass
        case 0x4B:   # None
            pass
        case 0x4C:   # None
            pass
        case 0x4D:   # None
            pass
        case 0x4E:   # None
            pass
        case 0x4F:   # None
            pass
        case 0x50:   # None
            pass
        case 0x51:   # None
            pass
        case 0x52:   # None
            pass
        case 0x53:   # None
            pass
        case 0x54:   # None
            pass
        case 0x55:   # None
            pass
        case 0x56:   # None
            pass
        case 0x57:   # None
            pass
        case 0x58:   # None
            pass
        case 0x59:   # None
            pass
        case 0x5A:   # None
            pass
        case 0x5B:   # None
            pass
        case 0x5C:   # None
            pass
        case 0x5D:   # None
            pass
        case 0x5E:   # None
            pass
        case 0x5F:   # None
            pass
        case 0x60:   # APPZ
            registers[sel_reg] += flags[2]
        case 0x61:   # APPC
            registers[sel_reg] += flags[0]
        case 0x62:   # APPP
            registers[sel_reg] += flags[1]
        case 0x63:   # ONEZ
            flags[2] = True
        case 0x64:   # ONEC
            flags[0] = True
        case 0x65:   # INVZ
            flags[2] = not flags[2]
        case 0x66:   # INVC
            flags[0] = not flags[0]
        case 0x67:   # None
            pass
        case 0x68:   # None
            pass
        case 0x69:   # None
            pass
        case 0x6A:   # None
            pass
        case 0x6B:   # None
            pass
        case 0x6C:   # None
            pass
        case 0x6D:   # None
            pass
        case 0x6E:   # None
            pass
        case 0x6F:   # DEP
            registers[sel_reg] = registers[sel_reg] >> 1
        case 0x70:   # JMP
            PC = arg - 2
        case 0x71:   # JNE
            if not flags[2]: PC = arg - 2
        case 0x72:   # JZ
            if flags[2]: PC = arg - 2
        case 0x73:   # JNC
            if not flags[0]: PC = arg - 2
        case 0x74:   # JC
            if flags[0]: PC = arg - 2
        case 0x75:   # JNP
            if not flags[1]: PC = arg - 2
        case 0x76:   # JP
            if flags[1]: PC = arg - 2
        case 0x77:   # JMPR
            PC = registers[sel_reg] - 2
        case 0x78:   # JNER
            if not flags[2]: PC = registers[sel_reg] - 2
        case 0x79:   # JZR
            if flags[2]: PC = registers[sel_reg] - 2
        case 0x7A:   # JNCR
            if not flags[0]: PC = registers[sel_reg] - 2
        case 0x7B:   # JCR
            if flags[0]: PC = registers[sel_reg] - 2
        case 0x7C:   # JNPR
            if not flags[1]: PC = registers[sel_reg] - 2
        case 0x7D:   # JPR
            if flags[1]: PC = registers[sel_reg] - 2
        case 0x7E:   # None
            pass
        case 0x7F:   # None
            pass
        case 0x80:   # AND
            registers[sel_reg] = auto_flag(registers[sel_reg] & registers[arg])
        case 0x81:   # OR
            registers[sel_reg] = auto_flag(registers[sel_reg] | registers[arg])
        case 0x82:   # XOR
            registers[sel_reg] = auto_flag(registers[sel_reg] ^ registers[arg])
        case 0x83:   # NOT
            registers[sel_reg] = auto_flag(~registers[sel_reg])
        case 0x84:   # SHL
            registers[sel_reg] = auto_flag(registers[sel_reg] << arg+1)
        case 0x85:   # SHR
            registers[sel_reg] = auto_flag(registers[sel_reg] >> arg+1)
        case 0x86:   # BOOL
            if registers[sel_reg] != 0x00:
                registers[sel_reg] = 1
        case 0x87:   # BIT
            flags[2] = bool((registers[sel_reg] >> arg) & 1)
        case 0x88:   # None
            pass
        case 0x89:   # None
            pass
        case 0x8A:   # None
            pass
        case 0x8B:   # None
            pass
        case 0x8C:   # None
            pass
        case 0x8D:   # None
            pass
        case 0x8E:   # None
            pass
        case 0x8F:   # None
            pass
        case 0x90:   # None
            pass
        case 0x91:   # None
            pass
        case 0x92:   # None
            pass
        case 0x93:   # None
            pass
        case 0x94:   # None
            pass
        case 0x95:   # None
            pass
        case 0x96:   # None
            pass
        case 0x97:   # None
            pass
        case 0x98:   # None
            pass
        case 0x99:   # None
            pass
        case 0x9A:   # None
            pass
        case 0x9B:   # None
            pass
        case 0x9C:   # None
            pass
        case 0x9D:   # None
            pass
        case 0x9E:   # None
            pass
        case 0x9F:   # None
            pass
        case 0xA0:   # None
            pass
        case 0xA1:   # None
            pass
        case 0xA2:   # None
            pass
        case 0xA3:   # None
            pass
        case 0xA4:   # None
            pass
        case 0xA5:   # None
            pass
        case 0xA6:   # None
            pass
        case 0xA7:   # None
            pass
        case 0xA8:   # None
            pass
        case 0xA9:   # None
            pass
        case 0xAA:   # None
            pass
        case 0xAB:   # None
            pass
        case 0xAC:   # None
            pass
        case 0xAD:   # None
            pass
        case 0xAE:   # None
            pass
        case 0xAF:   # None
            pass
        case 0xB0:   # None
            pass
        case 0xB1:   # None
            pass
        case 0xB2:   # None
            pass
        case 0xB3:   # None
            pass
        case 0xB4:   # None
            pass
        case 0xB5:   # None
            pass
        case 0xB6:   # None
            pass
        case 0xB7:   # None
            pass
        case 0xB8:   # None
            pass
        case 0xB9:   # None
            pass
        case 0xBA:   # None
            pass
        case 0xBB:   # None
            pass
        case 0xBC:   # None
            pass
        case 0xBD:   # None
            pass
        case 0xBE:   # None
            pass
        case 0xBF:   # None
            pass
        case 0xC0:   # None
            pass
        case 0xC1:   # None
            pass
        case 0xC2:   # None
            pass
        case 0xC3:   # None
            pass
        case 0xC4:   # None
            pass
        case 0xC5:   # None
            pass
        case 0xC6:   # None
            pass
        case 0xC7:   # None
            pass
        case 0xC8:   # None
            pass
        case 0xC9:   # None
            pass
        case 0xCA:   # None
            pass
        case 0xCB:   # None
            pass
        case 0xCC:   # None
            pass
        case 0xCD:   # None
            pass
        case 0xCE:   # None
            pass
        case 0xCF:   # None
            pass
        case 0xD0:   # None
            pass
        case 0xD1:   # None
            pass
        case 0xD2:   # None
            pass
        case 0xD3:   # None
            pass
        case 0xD4:   # None
            pass
        case 0xD5:   # None
            pass
        case 0xD6:   # None
            pass
        case 0xD7:   # None
            pass
        case 0xD8:   # None
            pass
        case 0xD9:   # None
            pass
        case 0xDA:   # None
            pass
        case 0xDB:   # None
            pass
        case 0xDC:   # None
            pass
        case 0xDE:   # None
            pass
        case 0xDF:   # None
            pass
        case 0xE0:   # SWAP
            _strg_dev = disks[arg]
            _strg_crsr = 0
        case 0xE1:   # READ
            registers[sel_reg] = read_storage(arg)
        case 0xE2:   # WRIT
            write_storage(arg, registers[sel_reg])
        case 0xE3:   # SIZE
            try:
                registers[sel_reg] = os.path.getsize(_strg_dev) & 0xFF
            except FileNotFoundError:
                flags[0] = True
                registers[sel_reg] = 0x00
        case 0xE4:   # SEEK
            _strg_crsr = arg
        case 0xE5:   # RNXT
            registers[sel_reg] = read_storage(_strg_crsr)
            _strg_crsr = (_strg_crsr + 1) & 0xFF
        case 0xE6:   # WNXT
            write_storage(_strg_crsr, registers[sel_reg])
            _strg_crsr = (_strg_crsr + 1) & 0xFF
        case 0xE7:   # REPV
            registers[sel_reg] = read_storage(_strg_crsr)
            _strg_crsr = (_strg_crsr - 1) & 0xFF
        case 0xE8:   # WRPV
            write_storage(_strg_crsr, registers[sel_reg])
            _strg_crsr = (_strg_crsr - 1) & 0xFF
        case 0xE9:   # DCHK
            flags[2] = os.path.exists(_strg_dev)
        case 0xEA:   # SEKL
            registers[sel_reg] = _strg_crsr
        case 0xEB:   # SEKN
            _strg_crsr = (_strg_crsr + 1) & 0xFF
        case 0xEC:   # SEKP
            _strg_crsr = (_strg_crsr - 1) & 0xFF
        case 0xED:   # SEKB
            _strg_crsr = 0
        case 0xEE:   # SEKE
            try:
                _strg_crsr = os.path.getsize(_strg_dev) - 1
            except FileNotFoundError:
                flags[0] = True
        case 0xEF:   # RDON
            flags[2] = not os.access(_strg_dev, os.W_OK)
        case 0xF0:   # OUT
            # TODO Make it print out custom character map
            print(chr(registers[sel_reg]), end="", flush=True)
        case 0xF1:   # OUTH
            print(hex(registers[sel_reg]), end="", flush=True)
        case 0xF2:   # OUTD
            print(registers[sel_reg], end="", flush=True)
        case 0xF3:   # OUTA
            print(chr(registers[sel_reg]), end="", flush=True)
        case 0xF4:   # NWL
            print("", end="\n", flush=True)
        case 0xF5:   # INP
            try:
                val = int(input(), 0)
                if val > 0xFF:
                    flags[0] = True  # carry = truncated
                memory[arg] = val & 0xFF
            except ValueError:
                flags[0] = True
        case 0xF6:   # INPC
            val = input()
            if len(val) > 0:
                memory[arg] = ord(val[0]) & 0xFF
            else: flags[0] = True
        case 0xF7:   # None
            pass
        case 0xF8:   # None
            pass
        case 0xF9:   # None
            pass
        case 0xFA:   # None
            pass
        case 0xFB:   # None
            pass
        case 0xFC:   # None
            pass
        case 0xFD:   # None
            pass
        case 0xFE:   # None
            pass
        case 0xFF:   # None
            pass
        case _:
            verbose(f"Unknown Operation Occured; {hex(opcode)} ? {hex(arg)}   (PC={PC})")

    time.sleep(1/_CLOCK_PRD)
    PC += 2