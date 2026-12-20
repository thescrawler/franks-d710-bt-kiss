# Prototype firmware

Firmware packages for the hand-built ESP32 + DB9 prototype. Each folder is the original release package (source, prebuilt images, build notes, START-HERE).

| Folder | Version | Notes |
|---|---|---|
| `0.2-dual-bench/` | Franks Dual 0.2 | iPhone BLE or Android Classic picked by a GPIO33 jumper at boot. Three-wire and five-wire images. |
| `0.3-fixed-mode/` | 0.3 | Separate Android and iPhone images, no boot jumper. Most likely what is on the truck unit (shows as Franks-710-Classic, KISS set by hand). |
| `0.3.1-android-autokiss/` | 0.3.1 | Android, automatic KISS restore. Test build. |
| `0.3.2-android-reconnect/` | 0.3.2 | Android, reconnect recovery, app-only update at 0x10000. Test build. |
| `diy-rev-0.1-reference/` | DIY 0.1 | Early reference bridge and DIY guide. Reference only. |

The exact firmware currently flashed on the truck unit has not been verified. Back up the flash before changing it.

Build: Arduino-ESP32 core **2.0.15**, board **ESP32 Dev Module**. See each folder's `source/BUILD.txt`.

Note: in `0.3-fixed-mode/START-HERE.txt` and `0.3.1-android-autokiss/START-HERE.txt`, a personal first name was removed for publication. The checksum for the 0.3.1 START-HERE was updated to match; all firmware images are unchanged and match their original checksums.
