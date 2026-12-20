# FRANKS DUAL · 0.2 BENCH
**TM-D710GA head COM → 3.3 V RS-232 converter → NULLLAB original ESP32 → iPhone BLE KISS or Android Classic SPP.** Same built-in Kenwood TNC; no HF modem, phone audio, Nano, HC-06, or network needed for this path.

## What to build
- **Use one of your existing NULLLAB ESP32-D0WD-V3 4 MB USB-C boards.** Not an ESP32-C3/S3/C6.
- **Reuse the blue HW-044 first** if it runs at 3.3 V and the chip/pin traces match the guide. Power HW-044 VCC from this ESP32’s **3V3**, not from the Nano, USB 5 V, or the truck’s 12 V. Confirm the 3.3 V rail and converter idle outputs with a meter before connecting ESP32 logic.
- **My permanent layout:** ESP32 Dev board + 3.3 V MAX3232E breakout that exposes both transmit and receive pairs + a direct, strain-relieved mini-DIN-8 pigtail. USB-C and the selector/arm switches accessible on the wall of a non-metallic enclosure. Keep the ESP32 antenna end clear of the board’s ground plane, wire bundles, and metal. Direct cable replaces the whole DB9/gender-changer/null-modem stack. No need to buy anything before trying the existing blue module.
- Connect only to **COM on the back of the head**. Not PC/DATA on the body and not the separate GPS connector. Never feed RS-232 into the GPIO pins or supply power through the mini-DIN.
- On the proven DB9 stack, leave the DB9 crossover as it was bench-verified. Swap the Nano/HC-06 out for the ESP32 on the TTL side. The unpowered continuity checks below verify direction, not the stamped labels or cable colors.

| ESP32 | MAX3232E lane / pins | Kenwood head COM |
|---|---|---|
| GPIO17 UART TX | DIN1 #11 → DOUT1 #14 | **5 RXD**, input to radio |
| GPIO16 UART RX | ROUT1 #12 ← RIN1 #13 | **3 TXD**, output from radio |
| GND | GND #15 | **4 GND** |
| 3V3 | VCC #16 | No radio connection |
| GPIO26 CTS *(five-wire only)* | ROUT2 #9 ← RIN2 #8 | **1 RTS**, output from radio |
| GPIO25 RTS *(five-wire only)* | DIN2 #10 → DOUT2 #7 | **2 CTS**, input to radio |

Chip numbers assume the verified MAX3232-family 16-pin layout. Check the actual marking; DOUT/ROUT are not interchangeable. COM pins 6–8 are unused. The direct pigtail already crosses data by function; do **not** also fit a null modem. Kenwood's connector diagram looks into the head jack; the face of the mating male plug is mirrored. Verify plug pin numbers by continuity with power disconnected.

## Which image
- **Franks_Dual_3wire.bin** for the current TX/RX/GND blue-board prototype. Operation with the radio's flow pins open is unproven.
- **Franks_Dual_5wire.bin** only when both RTS and CTS paths are present. If the three-wire unit passes loopback but the head is silent or data stalls, use the five-wire arrangement instead of guessing at RTS/CTS shorts.
- Flash a spare Dev board first. Don't replace the current HC-06 setup while testing.

For Windows, extract the ZIP, open PowerShell in the extracted folder, plug in the spare ESP32 with a USB data cable and use the actual port from Device Manager:
```
py -m pip install esptool==4.5.1
py -m esptool --chip esp32 --port COM7 --baud 115200 write_flash 0x0 Franks_Dual_3wire.bin
```
For the 5-wire hardware use Franks_Dual_5wire.bin instead. If it sticks at Connecting, hold BOOT until writing starts. Nothing is flashed on the Kenwood. Each image includes bootloader, partition table, initial OTA data and app.

## Controls
- GPIO33 open at reset = **iPhone BLE** (Franks-710). GPIO33 to GND at reset = **Android Classic SPP** (Franks-710-Classic).
- GPIO32 to GND at reset = **USB commissioning** at 115200 8N1 with PC flow control off. Overrides GPIO33. Remove jumper and reset the ESP32 to return to phone mode.
- GPIO27 open = phone/PC cannot send data to the radio through Franks. GPIO27 to GND = allow it to send. Fit a real switch marked TX ENABLE; leave off except when you need it. This gates adapter input to the TNC, not the radio's own controls and not bytes already handed to the radio.
- Firmware selects one interface at boot. Disconnect when done. BLE pairing/access control is not implemented; don't leave transmit enabled on an unattended or shared bench. This is not a secured commercial product.

## First test
1. With the radio cable disconnected, loop converter **DOUT1 to RIN1** only. For a five-wire bench loop also jumper **DOUT2 to RIN2** on the isolated converter. With TX ENABLE on, send a short test string from a terminal with local echo off; expect exact echo. Remove jumpers before attaching the radio. If possible also echo binary KISS bytes such as C0 00 DB DC DB DD C0 with a BLE utility that subscribes to characteristic 00000003 and writes 00000002 (full UUIDs in source); no ASCII conversion.
2. Wire, power off, continuity-check the three data/ground nets and, if fitted, both flow nets. Power the bridge without the radio connected and confirm 3.3 V between VCC and GND. Confirm no jumper is left in the radio-end connector.
3. At the 710GA, pick **Menu 929 = 9600** and cycle the radio if changing its COM rate. **Menu 930 = desired packet band** (A if you want B for voice). Press TNC to **PACKET12**; 1200 over RF is not 9600 on COM. Leave **Menu 500 COM OUTPUT (GPS) off** for this pass. No data test requires the mic jack.
4. **Put the 710 into KISS.** Reboot only Franks into USB commissioning; terminal 115200 8N1, CR line ending, no local echo unless needed. With TX ENABLE on, press Enter. If you actually see the Kenwood command prompt, send `KISS ON`, then `RESTART`, each ending in CR. If you already have valid binary KISS traffic, skip the commands. A blank terminal is not proof of KISS; verify flow/wiring or known incoming packets. Turn TX ENABLE off, remove the USB-mode jumper and reset only Franks. This bridge never enters KISS for you; check the radio after any power cycle.
5. **iPhone:** in [APRSSwift](https://apps.apple.com/us/app/aprsswift/id6791003285), choose **Bluetooth TNC → Franks-710** with Bluetooth on. Don't pair in iOS Settings and don't use the separate B.B. Link Configurator; there is no wireless handset on the radio end. Disable phone Wi-Fi/cell data and automatic beacons for the test, leave Bluetooth on. Confirm a known incoming RF packet before enabling the adapter's TX switch for a supervised two-way exchange. Confirm the iPhone can receive when locked/reconnect if that's part of the job.
6. **Android:** select hardware SPP mode, reset, and pair **Franks-710-Classic** in Android Bluetooth settings, then choose **TNC (KISS) / Bluetooth SPP** in APRSdroid. If the radio is already in KISS, leave TNC init blank. If it is at the ASCII prompt, either use the USB commissioning path or configure APRSdroid to send the two commands. Avoid duplicate automatic beaconing during tests.
7. Check an actual received packet and a two-way message/ACK. Then try disconnect, reconnect, and 710 power cycle independently. In a truck, check the receive noise floor with the box and charger off/on. A connected phone proves only the Bluetooth leg.

## What is and is not proven
The firmware implements the BLE KISS service that APRSSwift supports (same profile as Mobilinkd/B.B. Link), as well as the Android Classic mode. It does not copy B.B. Link's D74-specific pairing logic. ESP32 build and binary packaging verified; delivery remains a private bench build. Actual 710GA packet I/O, CTS/RTS behavior, RF noise, iPhone app discovery/locked operation and reconnection require a physical test. A station needs configured radio and phone permissions; do not assume the plan transmits on anyone else's behalf.

## Primary references
- [Kenwood TM-D710GA/GE manual, PACKET-1](https://kasc.kenwood.com/files/prod/2681/5/TM-D710GE_GA_Instruction_Manual_CD-ROM_V1.01.pdf#page=39); see PACKET-2 for menus and PACKET-4 for the KISS command.
- [APRSSwift App Store listing](https://apps.apple.com/us/app/aprsswift/id6791003285)
- [KISS-over-BLE specification](https://github.com/hessu/aprs-specs)
- [Mobilinkd GATT directions](https://github.com/mobilinkd/webconfig/blob/master/docs/PROTOCOL.md)
- [TI MAX3232E pinout and circuit](https://www.ti.com/lit/ds/symlink/max3232e.pdf)
