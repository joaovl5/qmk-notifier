import importlib
import importlib.util

from loguru import logger

from qmk_notifier.config import AppConfig, HandlersConfig
from qmk_notifier.types import LayerData, MessageType, QMKHandlerProtocol


def get_qmk_handlers(settings: HandlersConfig) -> list[type[QMKHandlerProtocol]]:
    handlers: list[type[QMKHandlerProtocol]] = []
    handlers_dir = settings.directory

    if not handlers_dir.exists() or not handlers_dir.is_dir():
        logger.warning(
            f"Handler directory does not exist or is not a directory: {handlers_dir}"
        )
        return handlers

    for file_path in handlers_dir.glob("*.py"):
        if file_path.name == "__init__.py":
            continue
        module_name = f"handlers.{file_path.stem}"

        try:
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                # Get the HANDLER variable if it exists
                if hasattr(module, "HANDLER"):
                    handlers.append(module.HANDLER)
                else:
                    logger.warning(
                        f"Handler module {module_name} does not have a 'HANDLER' variable set."
                    )
        except Exception as e:
            logger.error(f"Failed to import {file_path.name}: {e}")
            raise

    return handlers


class QMKEventHandler:
    def __init__(
        self,
        app_cfg: AppConfig,
    ) -> None:
        self.cfg: AppConfig = app_cfg
        self.handlers: list[type[QMKHandlerProtocol]] = get_qmk_handlers(
            settings=self.cfg.handlers,
        )
        self.last_layer_num: int = -1

    def process_some_message(self, msg_type: MessageType, msg_value: str) -> None:
        match msg_type:
            case MessageType.LAYER_CHANGE:
                self.process_layer_change(
                    layer_num=int(msg_value),
                )

    def process_layer_change(self, layer_num: int) -> None:
        # logic for deduplicating messages
        if layer_num == self.last_layer_num:
            return
        self.last_layer_num = layer_num

        layer_data = self.cfg.find_layer_by_id(layer_num) or LayerData(id=layer_num)
        for Handler in self.handlers:
            _ = Handler.handle_layer_change(
                data=layer_data,
            )
