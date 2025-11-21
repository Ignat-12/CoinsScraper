from cmc_requests import (
    CmcRequestManager,
    CmcResponseParser,
)
from repository import (
    CmcApiRepository,
    ExcelPortfolioRepository,
)


class Application:
    def __init__(self):
        self.loader = CmcApiRepository(
            request_manager=CmcRequestManager(),
            response_parser=CmcResponseParser()
        )

        self.saver = ExcelPortfolioRepository("My coins.xlsx")

    def run(self):
        try:
            print("Loading portfolio ids...")
            pids = self.loader.load_portfolio_ids()

            print(f"Found {len(pids)} portfolios")

            portfolios = []
            for pid in pids:
                print(f"Loading portfolio {pid}...")
                portfolio = self.loader.load_portfolio(pid)
                portfolios.append(portfolio)

            print("Saving to Excel...")
            self.saver.save(portfolios)

            print("Done!")
        finally:
            print("Closing session…")
            self.loader.request_manager.session.close()