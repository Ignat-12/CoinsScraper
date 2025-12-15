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
        async with AsyncClient() as client:
            auth_manager = CmcAuthManagerAsync()
            is_authorized = await auth_manager.login(email, password, client)
            if not is_authorized:
                print("Authorization error!")
                sys.exit(1)

            loader = CmcApiRepositoryAsync(
                request_manager_async=CmcRequestManagerAsync(client),
                response_parser = CmcResponseParser()
            )

            print("Loading portfolios...")
            portfolios = await loader.load_portfolios()
        print("Saving to Excel...")
        self.saver.save(portfolios)

        print("Done!")