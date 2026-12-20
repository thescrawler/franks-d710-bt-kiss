#pragma once
enum a{ESP_BT_CONNECTABLE};enum b{ESP_BT_NON_DISCOVERABLE,ESP_BT_GENERAL_DISCOVERABLE};
int esp_bt_gap_set_scan_mode(a,b);int esp_bt_gap_get_bond_device_num();int esp_bt_gap_get_bond_device_list(int*,esp_bd_addr_t*);int esp_bt_gap_remove_bond_device(esp_bd_addr_t);
