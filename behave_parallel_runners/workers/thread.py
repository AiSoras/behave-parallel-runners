from typing import Callable
from threading import Thread

from . import Worker


class ThreadWorker(Worker):

    _thread: None | Thread

    def do(self, work: Callable, *args, **kwargs) -> None:
        self._thread = Thread(
            target=work, args=args, kwargs=kwargs, name=str(self), daemon=True
        )
        self._thread.start()

    def done(self) -> bool:
        return not hasattr(self, "_thread") or not self._thread.is_alive()
