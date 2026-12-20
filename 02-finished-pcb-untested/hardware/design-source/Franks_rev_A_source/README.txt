Scripts that make the Franks rev A files. Python 3 plus g++.
pcb/: placement, router, Gerber writer and checker. case/: case.py writes the STL files. test/: firmware logic checks.
Franks_netlist.net: KiCad-style netlist.
board.pkl holds the finished routing.

FIRMWARE TESTS (PC only, no ESP32 needed). From the test folder:
g++ -std=c++17 -w sim.cpp -o sim && ./sim
g++ -std=c++17 -w -Istub -I../franks_fw -DPB='"../franks_fw/phone_ble.h"' ble.cpp -o ble && ./ble
sim = 23 KISS checks. ble = 11 iPhone connection checks. franks_fw here is version 1.1.
