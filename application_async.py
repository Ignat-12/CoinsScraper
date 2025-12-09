import asyncio
import sys
from os import getenv

from dotenv import load_dotenv
from httpx import AsyncClient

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
        async with AsyncClient() as client:
            is_authorized = await auth_manager.login(email, password, client)
            if not is_authorized:
                print("Authorization error!")
                sys.exit(1)
            loader = CmcApiRepositoryAsync(
                request_manager_async=CmcRequestManagerAsync(client),
                response_parser = CmcResponseParser()
            )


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