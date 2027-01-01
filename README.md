# app-c-zephyr

LED, button and serial demo in C on Zephyr RTOS for the NUCLEO-F767ZI, running under the Lyra A/B bootloader.

It behaves like the C FreeRTOS demo, so you can compare the two systems on the same board. It is a freestanding Zephyr application: Zephyr and its SDK are in the build container, and no west workspace is needed.

## Features

- C on Zephyr v4.4.2 with Zephyr SDK 1.0.1
- Health, Comms, Button and LED threads
- Pins, clocks and flash partitions set in a devicetree overlay
- Runs from either bootloader slot; the build also writes a bootloader image
- Seven LED patterns on LD1 and LD2; LD3 shows faults and failed health checks
- User button B1: a short press changes the pattern, a two-second press restores the defaults
- HWLINK serial protocol at 115200 or 921600 baud: status, LED control, baud rate, reset and entry to the bootloader
- After start-up only the health check feeds the watchdog; it confirms a new image after five seconds
- Faults, assertions and stack overflows are recorded in RAM that survives a reset
- Build fails above 128 KB of flash or 64 KB of RAM

## Status

A debug log recorded from a board is in the [overview](docs/overview.md). It shows version 0.1.0 starting on trial under BOOT and confirming itself after five seconds. No other bench results are recorded, and no test result for this version is stored in the repository.

Known gaps:

- There is no `make boot-contract` here. The slot and metadata addresses are in `src/boot/boot_contract.h` and `boards/nucleo_f767zi.overlay`; change them together with the bootloader.

## Requirements

- A NUCLEO-F767ZI board that already runs the Lyra [bootloader](https://github.com/soccentric-lyra/bootloader)
- A Linux host with Docker (usable without `sudo`), GNU Make, Git and Python 3
- A checkout of `bootloader` next to this repository, for the signing and upload tools
- `pyserial` and `cryptography` for Python, used by those tools
- Network access for the first build, which creates the container image

## Quick start

```bash
git clone https://github.com/soccentric-lyra/bootloader.git
git clone https://github.com/soccentric-lyra/app-c-zephyr.git
python3 -m pip install -r bootloader/tools/requirements.txt
cd app-c-zephyr
make setup    # check Docker; installs it if it is missing
make build
```

Connect the board over USB, then sign the image and upload it through the bootloader:

```bash
make flash PORT=/dev/ttyACM0
```

Leave out `PORT` to let the tool find the board. The build writes `build/zephyr-app.elf`, `.bin`, `.hex` and `.map`, and the bootloader image `build/zephyr-app.img`.

## Usage

### Serial ports

| Port | Setting | Content |
|---|---|---|
| ST-LINK virtual COM port (USART3) | 115200 8N1 | HWLINK, a binary protocol used by the host tools |
| PG14, Arduino pin D1 (USART6) | 115200 8N1 | Readable debug log; needs a USB serial adapter |

`make serial` opens the ST-LINK port, so it does not show the debug log.

### Signing

`make flash` uses the bootloader's published development key. Anyone can sign with that key, so use it on the bench only. For a product, build the bootloader with your own key and pass `SIGN_KEY=/path/to/key.pem`.

### Settings

| Variable | Default | Purpose |
|---|---|---|
| `PORT` | found automatically | Serial port for `make flash` |
| `BOOTCTL` | `../bootloader/tools/bootctl.py` | Upload tool; the signing tool is taken from the same checkout |
| `SIGN_KEY` | development key | Key that signs the image |
| `SECURITY_COUNTER` | `3` | Anti-rollback value; must not be lower than that of the confirmed image on the board |
| `STM32_IMAGE` | `stm32-dev-zephyr:latest` | Container image |

To test rollback, build with the Kconfig option `CONFIG_ZDEMO_FAIL_HEALTH`. The health check then fails on a trial start and the bootloader returns to the previous image.

## Commands

| Command | Purpose |
|---|---|
| `make build` | Build the firmware |
| `make rebuild` | Clean, then build |
| `make flash` | Build, sign, upload and activate |
| `make erase-all` | Erase the whole flash, bootloader included; asks first |
| `make reset` | Reset the board |
| `make probe` | Detect the ST-LINK and the chip |
| `make debug` | Build, load the ELF and open GDB at reset |
| `make gdbserver` | Start OpenOCD with GDB on port 3333 |
| `make serial` | Open the ST-LINK serial port |
| `make menuconfig` | Change Zephyr options interactively |
| `make lint` | Run clang-tidy; `make lint-strict` fails on any finding |
| `make size` | Show the firmware size |
| `make image` | Build the container image again |
| `make help` | List the main targets |

`make debug` writes the program without the bootloader's image records. Run `make flash` afterwards to return to a normal installation.

On Windows with Docker Desktop, commands that need the ST-LINK over USB do not work in the container. `make flash PORT=COM3` runs on the host, so it does not have this limit.

## Testing

```bash
make test   # HWLINK and LED pattern tests, built for native_sim
```

The ztest suite runs in the container on the host CPU. It does not need a board.

## Repository layout

| Path | Contents |
|---|---|
| `src/main.c` | Start-up sequence |
| `src/app/` | Shared configuration and thread handles |
| `src/board/` | LED and button code |
| `src/boot/` | Boot contract, hand-over, identity and confirmation |
| `src/comms/` | HWLINK framing, USART3 transport and flatcc arena |
| `src/system/` | Health, watchdog, faults, reset cause and debug log |
| `src/generated/` | Generated FlatBuffers headers; do not edit |
| `boards/` | Devicetree overlay for the board |
| `protocol/` | HWLINK message schema |
| `tests/hwlink/` | ztest suite |
| `docker/`, `scripts/`, `ci/` | Build containers, build and test scripts, release packaging |

## How it fits

![How app-c-zephyr fits in](docs/diagrams/system.drawio.svg)

It runs under `bootloader`, whose tools sign and upload the image, and `bootloader-gui` clones, builds and flashes it. `validation-gui` can also control the demo over HWLINK; the two desktop tool links are not drawn.

## Documentation

- [Getting started](docs/getting-started.md)
- [Overview](docs/overview.md)
- [HWLINK schema](protocol/README.md)
- [Build container](docker/README.md)
- [Changelog](CHANGELOG.md)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems as described in [SECURITY.md](SECURITY.md), not in a public issue.

## License

Dual licensed: AGPL-3.0-only ([LICENSE](LICENSE)) or a [proprietary license](LICENSE-PROPRIETARY.md). Third-party code keeps its own license.
