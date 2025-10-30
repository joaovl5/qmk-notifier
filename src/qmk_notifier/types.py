from enum import StrEnum
from typing import Any, Final, Protocol
from pydantic import BaseModel


class LayerData(BaseModel):
    id: int
    name: str | None = None


class QMKHandlerProtocol(Protocol):
    @classmethod
    def handle_layer_change(cls, data: LayerData) -> Any | None: ...


class MessageType(StrEnum):
    LAYER_CHANGE = "LAYER_CHANGE"


MESSAGE_SEPARATOR_CHAR: Final[str] = ":"

# separate dict for storing message types in short form (abbreviated) given HID's report length constraint
MESSAGE_ABRV_TYPE_MAP: Final[dict[str, MessageType]] = {
    "layer": MessageType.LAYER_CHANGE,
}
