import hid

from qmk_notifier.handlers import QMKEventHandler
from qmk_notifier.hid import get_raw_hid_interface, listen_hid_messages
from qmk_notifier.config import CONFIG

from rich import print as rprint

from qmk_notifier.types import MESSAGE_ABRV_TYPE_MAP, MESSAGE_SEPARATOR_CHAR

LINE_TEXT = "[blue]" + ("---" * 8) + "[/]"


def main() -> None:
    interface: hid.Device | None = get_raw_hid_interface(
        hid_config=CONFIG.hid,
    )
    if interface is None:
        rprint("[red]No device found[/]")
        return

    qmk_event_handler = QMKEventHandler(
        app_cfg=CONFIG,
    )

    rprint(LINE_TEXT)
    rprint(f"[bold]Manufacturer:[/] {interface.manufacturer}")
    rprint(f"[bold]Product:[/] {interface.product}")
    rprint(LINE_TEXT + "\n")

    for raw_msg in listen_hid_messages(hid_config=CONFIG.hid, device=interface):
        msg_handled = False
        for message_abrv, message_type in MESSAGE_ABRV_TYPE_MAP.items():
            msg_prefix = f"{message_abrv}{MESSAGE_SEPARATOR_CHAR}"
            if raw_msg.startswith(msg_prefix):
                msg_value = raw_msg[len(msg_prefix) :]
                rprint(f"[blue]Message received[/blue] => {message_type} ({msg_value})")
                qmk_event_handler.process_some_message(
                    msg_type=message_type,
                    msg_value=msg_value,
                )
                msg_handled = True
                break
        if not msg_handled:
            rprint(f"[warning]Unhandled message: {raw_msg}")
