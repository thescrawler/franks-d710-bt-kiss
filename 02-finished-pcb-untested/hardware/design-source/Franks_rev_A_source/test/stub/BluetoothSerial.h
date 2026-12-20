#include "Arduino.h"
typedef uint8_t esp_bd_addr_t[6];
enum esp_spp_cb_event_t{ESP_SPP_SRV_OPEN_EVT,ESP_SPP_CLOSE_EVT};
union esp_spp_cb_param_t{struct{uint32_t handle;esp_bd_addr_t rem_bda;}srv_open;struct{uint32_t handle;}close;};
struct BluetoothSerial{void register_callback(void(*)(esp_spp_cb_event_t,esp_spp_cb_param_t*));bool begin(String);int available();int read();size_t write(const uint8_t*,size_t);bool disconnect();};
