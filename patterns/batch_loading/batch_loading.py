import asyncio
from collections.abc import Awaitable, Callable, Mapping

############ source.py
# @to_implement Fetch distinct keys. Omit missing keys.
FetchMany = Callable[[list], Awaitable[Mapping]]

############ loader.py
class Loader:
    def __init__(self):
        self.pending = {}

    def read(self, key):
        if key not in self.pending:
            self.pending[key] = asyncio.get_running_loop().create_future()
        return asyncio.shield(self.pending[key])

    async def flush(self, fetch_many: FetchMany):
        if not self.pending:
            return
        batch, self.pending = self.pending, {}
        try:
            rows = await fetch_many(list(batch))
        except asyncio.CancelledError:
            for ticket in batch.values():
                ticket.cancel()
            raise
        except Exception as error:
            for ticket in batch.values():
                ticket.set_exception(error)
        else:
            for key, ticket in batch.items():
                ticket.set_result(rows.get(key))
