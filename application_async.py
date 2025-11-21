import asyncio

from cmc_requests_async import (
    CmcRequestManagerAsync,
    CmcResponseParser,
)
from repository_async import (
    CmcApiRepositoryAsync,
    ExcelPortfolioRepository,
)


class ApplicationAsync:
    def __init__(self):
        self.loader = CmcApiRepositoryAsync(
            request_manager_async=CmcRequestManagerAsync(),
            response_parser=CmcResponseParser()
        )

        self.saver = ExcelPortfolioRepository("My coins.xlsx")

    def run (self):
        asyncio.run(self._run_async())

    async def _run_async(self):
        async with self.loader as _:
            print("Loading portfolio ids...")
            pids = await self.loader.load_portfolio_ids()

            print(f"Found {len(pids)} portfolios")

            portfolios = await asyncio.gather(
                *(
                    self.loader.load_portfolio(pid)
                    for pid in pids
                )
            )

        print("Saving to Excel...")
        self.saver.save(portfolios)

        print("Done!")