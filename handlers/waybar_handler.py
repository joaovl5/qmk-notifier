import mmap
from pathlib import Path
from loguru import logger
from qmk_notifier.types import LayerData

SHM_PATH = Path("/tmp/qmk_waybar_shm")
SHM_SIZE = 4096


def send_ipc_message(message: str) -> bool:
    try:
        if not SHM_PATH.exists():
            with open(SHM_PATH, "wb") as f:
                _ = f.write(b"\x00" * SHM_SIZE)

        with open(SHM_PATH, "r+b") as f:
            with mmap.mmap(f.fileno(), SHM_SIZE) as mm:
                _ = mm.seek(0)
                _ = mm.write(b"\x00" * SHM_SIZE)

                # Write message
                mm.seek(0)
                encoded_message = message.encode("utf-8")

                if len(encoded_message) >= SHM_SIZE:
                    logger.warning(f"Message truncated to {SHM_SIZE} bytes")
                    encoded_message = encoded_message[: SHM_SIZE - 1]

                _ = mm.write(encoded_message)
                mm.flush()

        return True

    except Exception as e:
        logger.error(f"Error sending to shared memory: {e}")
        return False


class TestHandler:
    @classmethod
    def handle_layer_change(cls, data: LayerData) -> None:
        _ = send_ipc_message(message=f"layer: {data.name or data.id}")


HANDLER = TestHandler
