# Firmware 1.1 — finished PCB build (not yet run on hardware)

Source: `franks_fw/` (Arduino sketch `franks_fw.ino` plus `byte_ring.h`, `kiss_restore.h`, `phone_ble.h`). Keep the four files together in a folder named `franks_fw`.

- Written for the Rev A board, and runs on a plain original-ESP32 dev board too (the serial pins match the prototype).
- Arduino IDE: **esp32 by Espressif 2.0.15**, board **ESP32 Dev Module**, partition **Huge APP (3MB No OTA/1MB SPIFFS)**.
- Bluetooth name: **Franks 2.0**. Android (Classic SPP) and iPhone (BLE KISS), first phone to connect gets it.
- Startup print includes `Firmware 1.1`.

Status: compiles cleanly with Arduino-ESP32 2.0.15 (checked December 19, 2026). It has **not** been loaded on an ESP32 or tested with a radio yet. No prebuilt .bin is included.

Flashing steps: see [../README.md](../README.md).
