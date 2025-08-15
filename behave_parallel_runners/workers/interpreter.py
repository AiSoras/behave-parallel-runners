from typing import Callable
from concurrent.interpreters import create, Interpreter

from behave.configuration import Configuration

from . import Worker


class InterpreterWorker(Worker):

    _interpreter: None | Interpreter

    def __init__(self, config: Configuration, index: int):
        super().__init__(config, index)
        self._interpreter = create()

    def do(self, work: Callable, *args, **kwargs) -> None:
        self._interpreter.call(work, *args, **kwargs)

    def done(self) -> bool:
        return not self._interpreter.is_running()

    def shutdown(self) -> None:
        self._interpreter.close()
