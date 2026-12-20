// SPDX-License-Identifier: MIT
#pragma once
enum Mode { BLE_KISS, CLASSIC_SPP, USB_SETUP };
constexpr Mode selectMode(bool usbGrounded, bool toggleGrounded, bool defaultClassic) {
  return usbGrounded ? USB_SETUP :
     defaultClassic != toggleGrounded ? CLASSIC_SPP : BLE_KISS;
}
