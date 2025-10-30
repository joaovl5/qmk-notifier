import os
from pathlib import Path
from typing import ClassVar, Final
from pydantic import BaseModel, DirectoryPath, Field, field_validator
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    TomlConfigSettingsSource,
)

from qmk_notifier.types import LayerData


CONFIG_TOML_LOCATION = Path("./config.toml")


def get_default_handlers_dir() -> Path:
    fpath = Path(__file__)
    dir = fpath.parent.parent.parent / "handlers"
    os.makedirs(dir, exist_ok=True)
    return dir


class HandlersConfig(BaseModel):
    directory: DirectoryPath = Field(
        default_factory=get_default_handlers_dir,
        description="Directory for registering QMK handlers",
    )


class HidConfig(BaseModel):
    vendor_id: int = Field(
        description="HID Device Vendor ID",
    )
    product_id: int = Field(
        description="HID Device Product ID",
    )
    usage_page: int = Field(
        default=0xFF60,
        description="HID Device Usage Page",
    )
    usage_id: int = Field(
        default=0x61,
        description="HID Device Usage ID",
    )
    report_length: int = Field(
        default=32,
        description="Report packet size for HID communication",
    )


class AppConfig(BaseSettings):
    handlers: HandlersConfig = Field(
        default_factory=HandlersConfig,
        description="Settings for QMK event handlers",
    )
    hid: HidConfig = Field(
        description="Settings for HID device",
    )
    layers: list[LayerData] = Field(
        default_factory=list,
        description="Stores QMK Layer information and names",
    )

    @field_validator("layers")
    @classmethod
    def validate_unique_layer_ids(cls, layers: list[LayerData]) -> list[LayerData]:
        """Validate that all layer IDs are unique."""
        layer_ids = [layer.id for layer in layers]
        duplicates = [lid for lid in layer_ids if layer_ids.count(lid) > 1]

        if duplicates:
            duplicate_ids = sorted(set(duplicates))
            raise ValueError(
                f"Layer IDs must be unique. Found duplicate ID(s): {duplicate_ids}"
            )

        return layers

    def find_layer_by_id(self, layer_id: int) -> LayerData | None:
        for x in self.layers:
            if x.id == layer_id:
                return x

    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        toml_file=CONFIG_TOML_LOCATION,
    )

    @classmethod
    def settings_customise_sources(
        cls, settings_cls: type[BaseSettings], *_, **__
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (TomlConfigSettingsSource(settings_cls),)


CONFIG: Final[AppConfig] = AppConfig()  # pyright: ignore[reportCallIssue]
