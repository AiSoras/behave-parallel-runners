from abc import ABC, abstractmethod
from typing import Callable
from time import monotonic, sleep


from behave.configuration import Configuration

from ..pool import PoolExecutor


class Worker(ABC):

    _config: Configuration
    _index: int

    def __init__(self, config: Configuration, index: int):
        self._config = config
        self._index = index

    def __str__(self):
        return f"{self.__class__.__name__}-{self.index}"

    def __repr__(self) -> str:
        return "self[%s]" % self.__str__()

    @property
    def index(self) -> int:
        return self._index

    @abstractmethod
    def do(self, work: Callable, *args, **kwargs) -> None:
        pass

    @abstractmethod
    def done(self) -> bool:
        pass

    def shutdown(self):
        pass


class WorkerPoolExecutor(PoolExecutor[Worker]):

    def __init__(self, config: Configuration, worker_class: type):
        super().__init__(config, worker_class)

    def done(self) -> bool:
        for worker in self:
            if not worker.done():
                return False
        return True

    def __enter__(self) -> "WorkerPoolExecutor":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        for worker in self._pool:
            worker.shutdown()

    def join(self, timeout: float | None = None) -> bool:
        """Block until all workers are idle (done) or timeout expires.

        Returns True if all workers became done before timeout, else False.
        """
        if timeout is None:
            # Wait indefinitely until all workers report done
            while not self.done():
                sleep(0.01)
            return True

        deadline = monotonic() + timeout
        while not self.done():
            remaining = deadline - monotonic()
            if remaining <= 0:
                return False
            # Sleep a short slice to avoid busy-waiting
            sleep(min(0.01, remaining))
        return True
