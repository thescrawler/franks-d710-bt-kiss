#pragma once
#if ESP_ARDUINO_VERSION_MAJOR>=3
struct esp_task_wdt_config_t{uint32_t timeout_ms,idle_core_mask;bool trigger_panic;};int esp_task_wdt_reconfigure(const esp_task_wdt_config_t*);int esp_task_wdt_init(const esp_task_wdt_config_t*);
#else
int esp_task_wdt_init(uint32_t,bool);
#endif
int esp_task_wdt_add(void*);int esp_task_wdt_reset();
