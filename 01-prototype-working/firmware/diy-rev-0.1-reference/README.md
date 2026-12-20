# Franks · DIY revision 0.1

A transparent Bluetooth Classic SPP-to-RS-232 bridge for the **TM-D710GA control-head COM jack**.
Use the Kenwood's built-in TNC with Android. Franks is not a TNC, an audio interface, a phone app,
or a USB programmer. There's no mic connection and no power taken from the radio.

## Status
**DIY reference design. Not a tested release, not a PCB fabrication package.** The separate HC-06/HW-044
prototype paired, passed a serial loopback via its DB9, and the bench crossover established the correct
data paths to the COM plug. The ESP32 version and live radio/App test have not been bench-proven.
Nothing here promises iOS, other Kenwood models, or unattended operation.

## Build it with modules first
- Use an **original ESP32-WROOM-32E development board** with onboard USB power, not a C3 or S3.
  The sketch uses Bluetooth Classic SPP. Use its USB connector for power and programming; choose a
  USB-C-equipped original ESP32 board if you want USB-C. This does not put USB data on the COM plug.
- Use a **3.3 V MAX3232E RS-232 breakout** with TX, RX and ground. The signal labels on existing
  breakout boards vary. Determine **logic input DIN1** and **logic output ROUT1** from the chip,
  not from what the header calls TX/RX. Use a full-signal breakout if testing real RTS/CTS.
- Use a known **mini-DIN-8 male pigtail**, 5 V USB power, and a normally open switch from **GPIO27 to GND**.
  No DB9 or null modem is needed when making a direct pigtail. Do not connect 12 V to either board.
- ESP32 **GPIO17 TX → DIN1**; **ROUT1 → GPIO16 RX**. Radio COM **3 TXD → RIN1**;
  **DOUT1 → radio COM 5 RXD**; **COM 4 → common ground**. Never connect the ESP32's GPIO directly
  to the RS-232 pins. The CSV identifies the MAX3232E chip legs. Keep the pigtail colors out of the spec:
  test your cable by pin number. Plug and jack images are mirror views when looking into both mating faces.
- Optional real flow control: **COM 1 RTS → RIN2 → ROUT2 → GPIO26 CTS**;
  **GPIO25 RTS → DIN2 → DOUT2 → COM 2 CTS**. Fit both paths before setting FRANKS_HW_FLOW to 1.
  Start at 0 for a three-wire prototype; do not leave a connected output facing another output or
  assume a radio-side RTS-to-CTS loop is required. If data stalls, test full flow control deliberately.
  Leave COM pins 6–8 disconnected. Default three-wire operation on this radio is not yet verified.

## Firmware
Open firmware/Franks/Franks.ino in Arduino IDE using the Espressif Arduino-ESP32 3.3.x core, target
ESP32 Dev Module with an original ESP32 and a Classic SPP-capable build. Default: 9600 8N1.
Press the GPIO27 switch for a 90-second discoverability window. Pair Franks-710 in Android and
connect from the app. Discoverability is not access control; pairing/reconnection behavior remains
a hardware test item. The bridge sends no startup commands to the radio; the phone owns the TNC session.
The sketch is a byte bridge, not a production security design. Disconnected traffic is not buffered for replay.
For packet use, leave Menu 500 COM OUTPUT off; APRSdroid uses the phone's GPS. The GA can output its own GPS as NMEA, but simultaneous operation with KISS and phone-app handling are out of scope. The separate GPS jack is not required.
The software is offered under MIT; see LICENSE. The original hardware tables and documentation can
likewise be copied, changed, and shared under that license.

## One-box circuit
Use hardware/connections.csv as the editable net schedule and hardware/bom.csv as the parts list.
For a custom USB-C PCB, use a 5 V sink with independent 5.1 kΩ CC1/CC2 pull-downs, USB ESD and
input protection, and a 3.3 V regulator with margin for ESP32 burst current; size the regulator and
layout against its data sheet. Reference the ESP32 module hardware design for antenna keep-out,
EN/BOOT, decoupling and a programming header. An enclosed dev board is the first release target.
Fit an enclosure with a pigtail clamp; do not claim automotive temperature or EMC performance.
For a TI MAX3232E at 3.3 V, use the five 100 nF capacitors in the TI typical circuit and the net
schedule; the reference circuit is not a substitute for an assembled and verified custom PCB.

## Prove it in this order
1. **Cable, unpowered:** Verify COM 5 continuity to DOUT1, COM 3 to RIN1, COM 4 to common ground;
   check for accidental shorts among those nets. If using a breakout's DB9, verify its physical path,
   not the label. Don't copy the 2/3 swap into a direct pigtail: the pin-to-pin schedule already does it.
2. **Isolated serial loopback:** At the disconnected RS-232 end, temporarily join DOUT1 to RIN1.
   Pair the phone and send TEST in a Bluetooth terminal with local echo off. It must come back unchanged.
   Remove the loop and confirm no return. Include a binary round-trip before claiming KISS compatibility.
3. **Radio, receive first:** Connect to the 710GA head COM port. Menu 929 at 9600; choose the packet
   data band in menu 930; use PACKET12 for 1200-baud on-air packet. An ASCII command prompt is a useful
   first link check if the TNC is not already in KISS. In APRSdroid select TNC (KISS), Bluetooth SPP.
   A reported GA setup used KISS ON and RESTART on separate lines with 500 ms initialization delay.
   That is a starting point, not a verified result for Franks; do not inject these commands in the bridge.
4. **End-to-end:** Confirm a real received packet; then verify an authorized two-way packet exchange,
   B-side voice in normal use, and a WoAD packet session if desired. Confirm no stale bytes after
   disconnect or ignition cycling. If using it in a truck, check receive noise with the adapter powered.
   Only label configurations that actually passed.

## References
- Kenwood: panel COM pinout and settings, https://kasc.kenwood.com/files/prod/2681/5/TM-D710GE_GA_Instruction_Manual_CD-ROM_V1.01.pdf
- TI: MAX3232E typical circuit, https://www.ti.com/lit/ds/symlink/max3232e.pdf
- Espressif: Classic SPP library, https://github.com/espressif/arduino-esp32/tree/master/libraries/BluetoothSerial
- Espressif: module datasheet, https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf
- Owner report: https://kenwood-radios.groups.io/g/TM-D710-and-TM-V71/topic/aprsdroid_710ga_packet12/104735660

## Validation record

Host tests passed for both flow-control configurations, binary data, partial writes, disconnection between loop iterations, and the pairing timer. These are API stubs, not an ESP32 build or RF test. The ESP32 toolchain was unavailable after the package download failed; no flash image is supplied. Run tests/run.sh on a Linux host with g++, then compile in Arduino IDE and follow the live checklist.
