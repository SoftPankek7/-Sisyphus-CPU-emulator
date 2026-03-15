# Sisyphus CPU Emulator

The emulator for a custom CPU - using a custom architecture.
For documentation, please [click here](https://www.github.com/softpankek7/Sisyphus-CPU-emulator-Documentation) & download the ODS file (for LibreOffice).

## Features

- Emulates the full Sisyphus custom CPU instruction set
- Cycle-accurate execution model
- Support for custom memory-mapped I/O
- Readable internal state output (registers, flags, memory)
- Fully standalone — no external dependencies beyond the C standard library

## Building

**Prerequisites:** Python 3.10+ (Needed for match/case)
```bash
git clone https://github.com/softpankek7/Sisyphus-CPU-emulator.git
cd Sisyphus-CPU-emulator
```

## Usage
```bash
./emulator <binary.sasm>
```

**Example:**
```bash
./emulator exampleProg.sasm
```

Refer to the [documentation](https://www.github.com/softpankek7/Sisyphus-CPU-emulator-Documentation) for the full instruction set reference and assembly syntax.

## To-Do

- [ ] Expand instruction set
- [ ] Add a debugger/step mode
- [ ] Add IRQs
- [ ] Make gosub tools work
- [ ] Make emulating storage better
- [x] Write a companion assembler
