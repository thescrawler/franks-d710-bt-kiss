#pragma once
enum esp_bt_discovery_mode_t { ESP_BT_NON_DISCOVERABLE, ESP_BT_GENERAL_DISCOVERABLE };
constexpr int ESP_BT_CONNECTABLE=1, ESP_OK=0;
inline int discoveryMode=-1;
inline int esp_bt_gap_set_scan_mode(int,esp_bt_discovery_mode_t d){discoveryMode=d;return ESP_OK;}
