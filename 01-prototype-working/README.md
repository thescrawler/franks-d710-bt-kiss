# Franks Prototype — Working Bench Build (Currently Running)

> **Status: WORKING.** This is the hand-built ESP32 + DB9 Franks that is installed and running in the truck today.
> It works, but it is the "ugly bastard" build: jumper wires can work loose with vibration, Bluetooth reconnects have been flaky at times, and on the firmware believed to be in the truck, KISS has to be turned back on by hand after the radio is power-cycled.

The one-board replacement that fixes these problems is in [`02-finished-pcb-untested/`](../02-finished-pcb-untested/). It has **not** been ordered or tested yet.

## What it is

| Piece | Role |
|---|---|
| ESP32 dev board (original ESP32, ESP32-D0WD-V3, USB-C) | Bluetooth link to the phone and serial link to the radio |
| HW-044 RS-232 board (MAX3232, **female** DB9) | Converts the ESP32's 3.3 V serial to RS-232 levels |
| DB9 null-modem adapter (**male on both ends**) | Crosses TX/RX between the female HW-044 DB9 and the female DB9 on the radio cable |
| Kenwood PG-5G cable | Female DB9 on one end, 8-pin plug into the **COM jack on the back of the control head** |
| 5 V USB power | Powers the ESP32 through its USB port (in the truck, from the existing USB power behind the dash) |

Connection path:

```
Phone <--Bluetooth--> ESP32 dev board <--TTL--> HW-044 DB9 board (female DB9) <--> null-modem adapter (male-male) <--> PG-5G cable (female DB9 ... 8-pin) --> COM jack, back of TM-D710GA control head
```

Use the **COM** jack on the back of the **control head**. Do not use the PC terminal on the radio body, and do not use the separate GPS jack.

## Wiring

### ESP32 to HW-044 DB9 board

| ESP32 pin | HW-044 pin | Notes |
|---|---|---|
| **3V3** | **VIN** | Powers the RS-232 board from the ESP32's 3.3 V rail. Do not power it from 5 V or 12 V. |
| **GND** | **GND** | Common ground |
| **GPIO17** (TX2) | **TXD** (logic side) | On this HW-044 specimen the labels were checked on the bench |
| **GPIO16** (RX2) | **RXD** (logic side) | |
| **GPIO27** | **GND** | Jumper. In the Franks Dual firmware GPIO27 to ground is **transmit enable** (lets the phone send to the radio). Leave it fitted for two-way use. Firmware 1.1 does not need it. |

Board labels on RS-232 modules vary. If in doubt, identify the signals from the chip: ESP32 TX goes to the transceiver's logic input, and the transceiver's logic output goes to ESP32 RX.

### Radio side

- HW-044 DB9 (female) → null-modem adapter (male-male) → PG-5G cable DB9 (female) → COM jack on the back of the control head.
- **Bridge DB9 pins 7 and 8** on the HW-044 side, once. Through the cable this hands the radio's "ready to send" line back as "go ahead". This is a fixed flow-control loop, not a boot jumper.
- The measured cable + crossed adapter path carries Kenwood COM 1 (RTS) to HW-044 DB9 pin 7 and COM 2 (CTS) to HW-044 DB9 pin 8.

Kenwood control-head COM pins (from the radio's side): **1 RTS out, 2 CTS in, 3 TXD out, 4 GND, 5 RXD in, 6–8 not connected.**

![Kenwood TM-D710GA cable pinout and continuity check](docs/Franks_710GA_Cable_Pinout.png)

More wiring drawings: [Franks Dual bench wiring](docs/Franks_Dual_Bench_Wiring.pdf) and the earlier [DIY build guide Rev 0.1](docs/Franks_DIY_Build_Guide_Rev_0.1.pdf).

### Checks before power (meter, power off)

1. COM 4 (GND) has continuity to the ESP32 GND.
2. Trace the data path end to end and confirm it is crossed **once** in total. The PG-5G is a cross-connection cable and the null modem crosses again, so do not add or remove a crossover without checking.
3. Check that 3V3, the data lines and ground are not shorted together.
4. Power the ESP32 from USB with the radio unplugged and confirm about 3.3 V between the HW-044 supply pin and GND.

## Radio settings (TM-D710GA)

1. **Menu 929 = 9600** (COM port speed). If you change it, turn the radio off and on.
2. **Menu 930** = the band you want for packet data.
3. Tune that band to **144.390 MHz** for APRS in North America.
4. Press **TNC** until the display shows **PACKET12**. The 710 powers up in the mode it was turned off in.
5. Leave **Menu 500 (COM output / GPS)** off for packet use; the phone app uses the phone's GPS.

## Firmware

All prototype firmware is in [`firmware/`](firmware/). Every package includes the source, the prebuilt `.bin`, build notes and its own START-HERE.

| Folder | Version | Bluetooth name | What it does | Status |
|---|---|---|---|---|
| [`0.2-dual-bench`](firmware/0.2-dual-bench/) | Franks Dual 0.2 | Franks-710 (iPhone BLE) / Franks-710-Classic (Android), picked by GPIO33 jumper at boot | Byte bridge, iPhone + Android, TX enable on GPIO27 | Last flash confirmed in the build record (three-wire image) |
| [`0.3-fixed-mode`](firmware/0.3-fixed-mode/) | 0.3 | Franks-710-Classic (Android image) or Franks-710 (iPhone image) | Separate Android and iPhone images, no boot jumper needed | **Most likely the version in the truck**: the truck unit shows as *Franks-710-Classic* and KISS is still turned on by hand |
| [`0.3.1-android-autokiss`](firmware/0.3.1-android-autokiss/) | 0.3.1 | Franks-710-Classic | Android, adds automatic KISS restore after a radio restart | Test build, not confirmed on the radio |
| [`0.3.2-android-reconnect`](firmware/0.3.2-android-reconnect/) | 0.3.2 | Franks-710-Classic | Android, adds reconnect recovery (app-only update) | Test build, not confirmed on the radio |
| [`diy-rev-0.1-reference`](firmware/diy-rev-0.1-reference/) | DIY 0.1 | Franks-710 | Early simple Android SPP bridge reference | Reference only, not a tested release |

**Which firmware is on the truck unit right now has not been verified.** Keep a backup of the flash before changing it:

```
py -m esptool --chip esp32 --port COMx --baud 115200 read_flash 0 0x400000 franks_backup.bin
```

The newer **firmware 1.1** (Android + iPhone, auto KISS, reconnect recovery) was written for the finished PCB but uses the same serial pins, so it can also be tried on this prototype. See [`02-finished-pcb-untested/firmware/`](../02-finished-pcb-untested/firmware/). It has not been loaded on an ESP32 yet.

### Flashing a prebuilt image (Windows)

1. Install Python, then `py -m pip install esptool==4.5.1`.
2. Plug the ESP32 in with a USB **data** cable and find its COM port in Device Manager.
3. From the extracted firmware folder, write the full image at address 0x0, for example:
   ```
   py -m esptool --chip esp32 --port COMx --baud 115200 write_flash 0x0 .\Franks_03_Android_3wire.bin
   ```
   0.3.2 is an app-only update and is written at **0x10000** instead. Follow the START-HERE in each folder.
4. If it stops at "Connecting...", hold **BOOT** until writing starts.
5. Wait for "Hash of data verified". Nothing is flashed on the Kenwood.

To build from source: Arduino CLI or Arduino IDE with **Arduino-ESP32 core 2.0.15**, board **ESP32 Dev Module**. See `source/BUILD.txt` in each folder.

## Setup and first use (Android)

1. Power the ESP32 from USB. Pair **Franks-710-Classic** in the Android Bluetooth settings.
2. In APRSdroid (or Radio Atlas): **Connection protocol: TNC (KISS)**, **Connection type: Bluetooth SPP**, then pick Franks.
3. **Put the radio into KISS.** On the firmware in the truck this is done by hand: open a Bluetooth serial terminal to Franks and, at the Kenwood `cmd:` prompt, send `KISS ON`, then `RESTART`, each followed by a carriage return. APRSdroid can also send these as TNC initialization commands. If the radio is already in KISS, leave the init field blank.
4. Watch for received packets, then send a short APRS message and look for the ACK.
5. After the radio is power-cycled it comes back **out of KISS**, so repeat step 3 (unless you run a firmware with auto KISS).

iPhone: use the iPhone image/mode (Bluetooth name **Franks-710**, BLE) and pick it from inside a BLE KISS app such as APRSSwift. Do not pair it in the iPhone's Bluetooth settings.

## Known quirks

- **It can come apart.** Jumper wires and loose DB9 connections can work free with truck vibration. Kenwood also warns that the cable can disconnect from the control head with vibration, so lock it.
- **KISS is lost when the radio power-cycles** on 0.2 / 0.3, and has to be turned back on by hand.
- **Bluetooth reconnect:** walking out of range and coming back sometimes needed a reset or unpair/repair. In the Dual firmware, a second connection arriving while the first still looks open can stop data until a power cycle. 0.3.2 and firmware 1.1 target this.
- **Both directions only worked after a set routine** at one point (unpair/repair, terminal, KISS ON, radio reboot). If nothing passes, check the crossover first.
- A known 710 bug: the characters `TC 0` followed by a carriage return inside a packet can knock the control head out of TNC mode.

## Parts

See [PARTS_LIST.md](PARTS_LIST.md).
