#include <stdio.h>

const uint8_t RAW_EPSIZE = 32;

layer_state_t layer_state_set_user(layer_state_t state) {
  int highest_layer = get_highest_layer(state);

  uint8_t response[RAW_EPSIZE];
  memset(response, 0, RAW_EPSIZE);
  raw_hid_send((uint8_t *)response, RAW_EPSIZE);

  return state;
}
