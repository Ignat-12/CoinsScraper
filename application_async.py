import asyncio
from os import getenv

from dotenv import load_dotenv

from cmc_auth_manager_async import CmcAuthManagerAsync
from cmc_requests_async import (
    CmcRequestManagerAsync,
    CmcResponseParser,
)
from repository_async import (
    CmcApiRepositoryAsync,
    ExcelPortfolioRepository,
)

load_dotenv()

class ApplicationAsync:
    def __init__(self):
        self.saver = ExcelPortfolioRepository("My coins.xlsx")

    def run (self):
        asyncio.run(self._run_async())

    async def _run_async(self):
        email = getenv("CMC_EMAIL")
        password = getenv("CMC_PASSWORD")
        auth_manager = CmcAuthManagerAsync()
        client = await auth_manager.login(email, password)

        loader = CmcApiRepositoryAsync(
            request_manager_async=CmcRequestManagerAsync(client),
            response_parser = CmcResponseParser()
        )

        async with loader as _:
            print("Loading portfolio ids...")
            pids = await loader.load_portfolio_ids()

            print(f"Found {len(pids)} portfolios")

            portfolios = await asyncio.gather(
                *(
                    loader.load_portfolio(pid)
                    for pid in pids
                )
            )

        print("Saving to Excel...")
        self.saver.save(portfolios)

        print("Done!")