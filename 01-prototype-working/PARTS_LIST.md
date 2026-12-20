# Parts List — Franks Prototype (Working Bench Build)

Parts as documented for the working ESP32 + DB9 prototype. Common ham/electronics suppliers carry all of them.

| Qty | Part | Notes |
|---|---|---|
| 1 | ESP32 dev board, original ESP32 (**ESP32-D0WD-V3**, USB-C) | Must be an original ESP32. ESP32-C3 / S3 / C6 do **not** have Bluetooth Classic and will not work with Android SPP apps. |
| 1 | **HW-044** RS-232 board (MAX3232, female DB9) | Powered from the ESP32 **3V3** pin into its **VIN** pin |
| 1 | DB9 null-modem adapter, **male to male** | Crosses the female HW-044 DB9 to the female PG-5G DB9 |
| 1 | Kenwood **PG-5G** programming/serial cable | 8-pin plug to the COM jack on the back of the control head, female DB9 at the other end |
| 1 | Jumper wire, GPIO27 to GND | Transmit enable for the Franks Dual firmware |
| 1 | Bridge/jumper across DB9 pins 7–8 | Fixed flow-control loop |
| — | Jumper wires (Dupont) for 3V3, GND, GPIO17, GPIO16 | Keep them short; they are the weak point for vibration |
| 1 | USB data cable + 5 V USB power source | Data cable needed for flashing |
| 1 | Non-metallic enclosure (optional) | Keep the ESP32 antenna end away from metal |

An earlier attempt used an **HC-06** Bluetooth module with the same blue MAX3232 board. It passed a bench loopback but had problems and is **not** the working unit.

The earlier DIY Rev 0.1 reference design (direct mini-DIN-8 pigtail, no DB9 stack) has its own parts list in [`firmware/diy-rev-0.1-reference/hardware/bom.csv`](firmware/diy-rev-0.1-reference/hardware/bom.csv).
