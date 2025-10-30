from collections.abc import Generator
import hid
from loguru import logger

from qmk_notifier.config import HidConfig

HID_ENCODING = "ascii"


def get_raw_hid_interface(hid_config: HidConfig) -> hid.Device | None:
    device_interfaces = hid.enumerate(hid_config.vendor_id, hid_config.product_id)
    raw_hid_interfaces = [
        i
        for i in device_interfaces
        if i["usage_page"] == hid_config.usage_page
        and i["usage"] == hid_config.usage_id
    ]

    if len(raw_hid_interfaces) == 0:
        return None

    interface = hid.Device(path=raw_hid_interfaces[0]["path"])

    return interface


def listen_hid_messages(hid_config: HidConfig, device: hid.Device) -> Generator[str]:
    while True:
        raw_out: list[int] = device.read(hid_config.report_length)
        try:
            parsed_out: str = bytes(raw_out).decode(HID_ENCODING)
            parsed_out = parsed_out.rstrip("\x00").rstrip("\n")
            yield parsed_out
        except UnicodeDecodeError:
            logger.warning("UnicodeDecodeError found")
