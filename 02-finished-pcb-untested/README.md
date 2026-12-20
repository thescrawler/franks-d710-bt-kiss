# Franks Finished Build — Replacement PCB & Firmware (Not Yet Ordered / Untested)

> ## ⚠️ STATUS: NOT YET ORDERED — NOT YET BUILT OR BENCH-TESTED
> Rev A exists as design files only. The board passed computer checks (spacing, connectivity, and the circuit read back from the Gerbers matches the schematic), but **no board has been made, and firmware 1.1 has not yet been compiled with the real ESP32 tools or run on an ESP32.** Treat everything here as a design to verify, not a proven build.
> The unit that is actually running today is the [working prototype](../01-prototype-working/).

![Franks Rev A assembled board](images/Franks_rev_A_assembled.png)

## What it is

One board that replaces the prototype's ESP32 dev board, DB9 board, jumper wires and null-modem adapter.

- **Size:** 3.7 × 2.3 in (95 × 58 mm), 2 layers, 63 parts.
- **Processor:** ESP32-WROOM-32E (Bluetooth Classic + BLE).
- **RS-232:** SP3232EEN, 3.3 V.
- **Power:** truck **12 V** input on a screw terminal, with a 1 A fuse, surge clamp (SMBJ33CA), reverse-polarity protection and an LMR51610 buck converter. It keeps running down to roughly 4.5 V during cranking.
- **Radio connector:** **male DB9** with jack screws, plugs straight into the Kenwood **PG-5G** cable. No null-modem adapter.
- **USB-C + CH340C:** for loading firmware and the USB settings console only. Not in the radio data path.
- **Lights:** PWR, LINK, BT, RX, TX, FLT. **Buttons:** RESET and BOOT.
- **Firmware 1.1:** Android (Bluetooth Classic) and iPhone (BLE KISS) with no switch, automatic KISS restore after a radio restart, Bluetooth restart after a drop, pairing window, battery guard for always-on 12 V.

Default DB9 wiring: **pin 2 in from the radio, pin 3 out to the radio, pin 5 ground, pins 7–8 looped** (R13).

## Files

| Path | What |
|---|---|
| [`hardware/gerbers/`](hardware/gerbers/) | Gerber and drill files for PCB fabrication |
| [`hardware/BOM.csv`](hardware/BOM.csv) | JLCPCB assembly BOM (v2) |
| [`hardware/CPL.csv`](hardware/CPL.csv) | JLCPCB pick-and-place / placement file (v2) |
| [`hardware/case/`](hardware/case/) | 3D-printable case: bottom with feet + lid (STL, millimeters) |
| [`hardware/design-source/`](hardware/design-source/) | Scripts that generated the board, Gerbers, case and design package, KiCad-style netlist, firmware logic tests |
| [`firmware/franks_fw/`](firmware/franks_fw/) | Firmware 1.1 source (Arduino sketch) |
| [`docs/Franks_rev_A_design_package.pdf`](docs/Franks_rev_A_design_package.pdf) | Schematic (4 sheets), board top/bottom drawings, full parts list, cost estimate, bring-up tests |
| [`PARTS_LIST.md`](PARTS_LIST.md) | Parts list with LCSC numbers |

Use the **v2** BOM and CPL files in this repo. An earlier placement file had several parts rotated wrong.

## Ordering (JLCPCB)

1. Upload the files in `hardware/gerbers/` as the PCB.
2. Choose **PCB assembly**, top side, and upload `hardware/BOM.csv` and `hardware/CPL.csv`.
3. Check JLCPCB's parts placement preview **part by part** — every chip, diode, LED and connector must face the right way — before paying.
4. After payment JLCPCB asks for approval of the production file and the parts placement. Check both pictures against the preview.
5. Quote from December 16, 2026: 5 fully assembled boards on the Standard line **$132.44**, plus about $29.57 shipping, before any coupon or duty. Prices and stock change; check current stock for every line.
6. Assembly decision: JLCPCB solders everything, including the DB9 and the 12 V terminal.

Hand assembly is possible but most parts are SMD (0603 passives, SOIC, SOT-23, WROOM module).

## Case

![Case with feet](images/Franks_case_feet_preview.png)

- `hardware/case/Franks_case_bottom_with_feet.stl` and `hardware/case/Franks_case_lid.stl`. About 4.0 × 2.5 in, about 1.5 in tall closed. Lid snaps on.
- Four feet, 1/2 in tall, each 1 × 3/4 in, for VHB tape. Keeps the antenna about 0.87 in off metal.
- Print the bottom **feet-down with supports touching the build plate only**. The lid needs no supports.
- Material: **PETG or ASA**. No PLA (hot dash), and no carbon-fiber or metal-filled filament (blocks Bluetooth).
- Four screws per case: #4 × 1/4 in or M3 × 6 mm, for plastic. Wire the 12 V terminal before closing the lid.
- The case has not been printed yet. Print one and try it with a real board first.

## Flashing firmware 1.1

Works on a finished Rev A board (USB-C) or on a plain original-ESP32 dev board for a bench test.

1. Install the **Arduino IDE**. In **File > Preferences > Additional boards manager URLs** add:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
2. **Tools > Board > Boards Manager**: install **esp32 by Espressif Systems, version 2.0.15** (not a newer core).
3. Open `firmware/franks_fw/franks_fw.ino`. The folder must keep all four files together (`franks_fw.ino`, `byte_ring.h`, `kiss_restore.h`, `phone_ble.h`).
4. **Tools > Board > ESP32 Dev Module**, **Partition Scheme > Huge APP (3MB No OTA/1MB SPIFFS)**, and pick the COM port.
5. Click **Upload**. If it sits at "Connecting...", hold **BOOT** until writing starts. Done when it says "Hard resetting via RTS pin...".
6. Serial Monitor at **115200 baud**, line ending **New Line**. Press reset. It prints `Franks starting ... Firmware 1.1`. Type `show` to list settings (default `name=Franks 2.0 baud=9600`).

USB commands: `help`, `show`, `check`, `pair`, `name`, `baud`, `kiss on/off`, `gap ms`, `idle seconds`, `onreset on/off`, `fresh on/off`, `ios on/off`, `ioslock on/off`, `escc on/off`.

## Hook-up

1. Radio: **Menu 929 = 9600** (power-cycle after changing), **Menu 930** = data band, **TNC** = **PACKET12**.
2. Plug the PG-5G into the COM jack on the back of the **control head**, and screw the DB9 end onto Franks. No adapters.
3. Wire fused 12 V to the screw terminal: **+12V** and **GND**, with a **1 A fuse** close to where the power is tapped.
4. PWR comes on and LINK blinks fast: ready to pair.
5. Keep the antenna end (away from the DB9) at least about 0.6 in from metal.

If the cable is short, use a **straight-through** male-to-female DB9 extension, **not** a null modem.

## Phone setup

Only one phone can use Franks at a time. Pairing is open for 5 minutes on a new board, 2 minutes after power is removed and restored, or 2 minutes after holding BOOT for 3 seconds.

**Android:** pair **Franks 2.0** in Bluetooth settings, then pick it in the app (Bluetooth SPP / TNC KISS). Turn **off** any "send KISS initialization on connect" option; Franks handles KISS.

**iPhone:** stay out of the iPhone's Bluetooth settings. In a BLE KISS app (aprs.fi, RadioMail, APRSSwift) open the TNC selection, pick **Franks 2.0**, and tap **Pair**.

## Lights and button

| Light | Meaning |
|---|---|
| PWR | 3.3 V is good |
| LINK | Phone connected. Fast blink = open for pairing |
| BT / RX / TX | Bluetooth data / data from radio / data to radio |
| FLT | Radio refused KISS. Blinking = Bluetooth link stuck and about to restart |

BOOT: tap = check KISS now. Hold 3 seconds = open pairing for 2 minutes. Do not hold BOOT while powering up.

## Solder jumpers and options

- **JP5** closed = automatic KISS off.
- **JP6 / JP7**: only used if the older Franks Dual prototype firmware is loaded.
- **TX/RX swap:** to swap DB9 pins 2 and 3, move R9/R10 to the R11/R12 positions.
- **R13** (7–8 loop) must be removed before fitting R15 or R17 (RTS drive options).

## Bring-up tests (from the design package)

- Power, no radio: feed 12 V, expect 3.3 V. Swap the leads, expect nothing and no damage. Dip to 6 V, expect no reset.
- Loopback: join DB9 pins 2 and 3 and type from the phone. Every character comes back once.
- Radio: plug straight into the PG-5G with no adapter. If nothing comes back, move R9 and R10 to the swap pads.
- Walk away: out of range and back 10 times, no resets.
- Radio restart: power-cycle the 710 ten times. KISS must return by itself each time.
- On air: send an APRS message and get the ACK.
- iPhone reconnect: pair, wait more than 2 minutes, close the app, reopen it, stay connected at least 2 minutes.

## Known behavior

- If the radio answers `KISS` with ON in text, it is not in KISS yet, so Franks sends RESTART. `onreset off` changes this.
- Battery guard: sleeps under 11.8 V after 10 minutes with no phone, wakes above 12.3 V. Off by itself on a plain ESP32.
- The board restarts itself about 1 second after a phone drops, on purpose.
- 710 bug: `TC 0` + carriage return inside a packet knocks the head out of TNC mode. Workaround built in but off (`escc on`).
