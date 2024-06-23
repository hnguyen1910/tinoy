from time import time
from typing import Coroutine

async def timed(coro:Coroutine) -> tuple:
        """Time the execution of a coroutine."""

        start = time()
        result = await coro
        end = time()

        return (result, f"{(end - start) * 1000:.2f}ms")