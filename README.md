# Franks — Bluetooth KISS bridge for the Kenwood TM-D710GA

**Franks** is a homemade Bluetooth bridge that lets a phone talk to the built-in TNC in a **Kenwood TM-D710GA** (the "710"). It connects the phone over Bluetooth to the **COM jack on the back of the radio's control head**, so APRS apps such as APRSdroid, Radio Atlas, aprs.fi, RadioMail or APRSSwift can send and receive KISS packets through the 710's own TNC.

No Bluetooth KISS bridge is sold for the 710's COM/DB9 connection, so Franks was built from an ESP32 and an RS-232 (DB9) board. It works completely offline: it is a local Bluetooth-to-serial bridge and never uses Wi-Fi, the internet or a phone's cell connection.

```
Phone (APRS app)  <-- Bluetooth -->  Franks (ESP32 + RS-232)  <-- RS-232 -->  TM-D710GA control head COM  -->  built-in TNC
```

## Two builds — pick the right folder

| | [**01 — Prototype (working)**](01-prototype-working/) | [**02 — Finished PCB build (not yet ordered / untested)**](02-finished-pcb-untested/) |
|---|---|---|
| What it is | The hand-built **ESP32 dev board + DB9 RS-232 board (HW-044)** with jumper wires, a null-modem adapter and the Kenwood PG-5G cable. This is the unit running in the truck today. | **Rev A**: one custom PCB that replaces the ESP32, DB9 board, jumper wires and null-modem adapter. Runs from the truck's 12 V, has a male DB9 that plugs straight into the PG-5G, USB-C for flashing, and a 3D-printed case. |
| Status | **Working.** In daily use in the truck. It is still a temperamental build: it can come apart at the jumper wires, Bluetooth sometimes needs help reconnecting, and KISS has to be turned back on by hand after the radio power-cycles (depending on firmware version). | **NOT YET ORDERED. NOT YET BUILT OR BENCH-TESTED.** The board passed computer checks only, and firmware 1.1 has not yet been run on an ESP32. |
| Phone support | Android (Bluetooth Classic) on the firmware believed to be in the truck; separate iPhone (BLE) builds exist | Android **and** iPhone, no switch, first phone to connect gets it |
| Auto KISS after radio restart | Only in the later 0.3.1 / 0.3.2 test builds | Yes, built in |
| Power | USB (5 V) into the ESP32 board | Truck 12 V (fused, protected) |
| Folder contents | Build instructions, parts list, firmware 0.2 / 0.3 / 0.3.1 / 0.3.2, wiring drawings | Ordering, assembly and flashing instructions, parts list / JLCPCB BOM + CPL, firmware 1.1, Gerbers, case STLs, design package |

## Name

Franks is named after Frankenstein's monster — an ugly-bastard build that works — shortened to Franks after the Monster Hunter International character.

## License

MIT. See [LICENSE](LICENSE). Build and use at your own risk; neither build is a commercial product.
