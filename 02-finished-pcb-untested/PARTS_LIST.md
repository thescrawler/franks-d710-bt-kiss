# Parts List — Franks Finished Build (Rev A PCB) — NOT YET ORDERED / UNTESTED

63 parts per board. Copied from the Rev A design package parts list and the JLCPCB BOM v2. Every line has a JLCPCB/LCSC part number; all were matched on JLCPCB's order page on December 16, 2026. Stock and prices change daily.

JLCPCB files: BOM [hardware/BOM.csv](hardware/BOM.csv), placement [hardware/CPL.csv](hardware/CPL.csv) (both v2).

| Ref | Part | LCSC | Qty | Type |
|---|---|---|---|---|
| J1 | WJ500V-5.08-2P | C8465 | 1 | Extended |
| F1 | 0437001.WR | C99537 | 1 | Extended |
| D1 | SMBJ33CA | C83325 | 1 | Extended |
| D2, D3 | SS210 100V 2A | C14996 | 2 | Basic |
| C1 | RVT1J101M1010 | C28241 | 1 | Extended |
| C2, C3 | 1210B225K101CT | C338133 | 2 | Extended |
| C4 | CL21B104KCFNNNE | C28233 | 1 | Extended |
| U1 | LMR51610XDBVR | C20539658 | 1 | Extended |
| C5, C8, C10, C12, C13, C14, C15, C16, C17 | X7R 0603 100 nF 50 V | C14663 | 9 | Basic |
| L1 | SWPA6045S220MT | C83454 | 1 | Extended |
| C6, C7, C9 | X5R 1206 22 uF 25 V | C12891 | 3 | Basic |
| R1 | 69.8k 1% 0603 | C137689 | 1 | Extended |
| R2 | 22.1k 1% 0603 | C2960862 | 1 | Extended |
| R3 | 100k 1% 0603 | C25803 | 1 | Basic |
| R4, R5, R6, R7, R8, R27, R28 | 10k 1% 0603 | C25804 | 7 | Basic |
| U2 | ESP32-WROOM-32E-N4 | C701341 | 1 | Extended |
| C11 | X5R 0603 1 uF 50 V | C15849 | 1 | Basic |
| SW1, SW2 | TS-1187A-B-A-B | C318884 | 2 | Basic |
| R18, R19, R20, R21, R22, R23, R24 | 1k 1% 0603 | C21190 | 7 | Basic |
| LED1, LED2, LED3, LED4, LED5 | 0603 green LED | C965804 | 5 | Basic |
| LED6 | 0603 red LED | C2286 | 1 | Basic |
| U3 | SP3232EEN-L/TR | C9378 | 1 | Extended |
| R9, R10 | 100 1% 0603 | C22775 | 2 | Basic |
| R13 | 0 1% 0603 | C21189 | 1 | Basic |
| R14 | 4.7k 1% 0603 | C23162 | 1 | Basic |
| J2 | DS1037-09MNAKT74-0CC | C75750 | 1 | Extended |
| J3 | TYPE-C-31-M-12 (USB-C) | C165948 | 1 | Extended |
| R25, R26 | 5.1k 1% 0603 | C23186 | 2 | Basic |
| D4 | USBLC6-2SC6 | C7519 | 1 | Extended |
| U4 | CH340C | C7464026 | 1 | Extended |
| Q1, Q2 | MMBT3904 | C20526 | 2 | Basic |

**Not fitted:** R11, R12, R15, R16, R17. JP5, JP6 and JP7 are bare copper solder jumpers.

## Other parts

| Qty | Part | Notes |
|---|---|---|
| 1 | Kenwood PG-5G cable | Control-head COM jack to female DB9; plugs straight into the male DB9 on the board |
| 1 | 1 A inline fuse + holder | In the +12 V wire, close to where it taps the truck power |
| 1 | 3D-printed case (PETG or ASA) | STLs in hardware/case/; not printed yet |
| 4 | #4 x 1/4 in or M3 x 6 mm screws for plastic | Case |
| - | VHB tape | Holds the case feet down |
| 1 | Straight-through DB9 extension, male to female (only if the cable is short) | Not a null modem |
