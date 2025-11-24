from abc import ABC, abstractmethod
from asyncio import gather

from pandas import DataFrame, ExcelWriter

from cmc_requests_async import (
    CmcRequestManagerAsync,
    CmcResponseParser,
)
from models import Asset, Portfolio, Transaction


class PortfolioRepository(ABC):
    pass


class PortfolioLoaderRepository(PortfolioRepository):
    @abstractmethod
    def load_portfolio_ids(self)->list[str]: ...
    @abstractmethod
    def load_portfolio(self, pid: str)->Portfolio: ...


class PortfolioSaverRepository(PortfolioRepository):
    @abstractmethod
    def save(self, portfolios: list[Portfolio]): ...

class CmcApiRepositoryAsync(PortfolioLoaderRepository):
    def __init__(self, request_manager_async: CmcRequestManagerAsync, response_parser: CmcResponseParser):
        self.request_manager = request_manager_async
        self.parser = response_parser

    async def __aenter__(self): ...

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.request_manager.__aexit__(exc_type, exc_val, exc_tb)

    async def load_portfolio_ids(self) ->list[str]:
        ids_json = await self.request_manager.get_portfolio_ids()
        portfolio_ids = self.parser.pars_portfolio_ids(ids_json)
        return portfolio_ids

    async def load_portfolio(self, pid: str)->Portfolio:
        portfolio_json = await self.request_manager.get_portfolio(pid)
        portfolio = self.parser.pars_portfolio(portfolio_json)

        await gather(
            *(
                self._load_transactions_for_asset(pid, asset)
                for asset in portfolio.assets
            )
        )
        return  portfolio

    async def _load_transactions_for_asset(self, pid: str, asset: Asset):
        resp = await self.request_manager.get_asset_transactions(pid, asset.cryptocurrencyId)
        asset.set_transactions(self.parser.pars_asset_transactions(resp))


class ExcelPortfolioRepository(PortfolioSaverRepository):
    def __init__(self, file_name: str):
        self.file_name = file_name

    def save(self, portfolios: list[Portfolio]):
        with ExcelWriter(self.file_name, engine="openpyxl", mode="w") as writer:
            for portfolio in portfolios:
                rows = []
                for asset in portfolio.assets:
                    rows.append({
                        "Portfolio Name": portfolio.portfolioName,
                        "Cryptocurrency ID": asset.cryptocurrencyId,
                        "Amount": asset.amount,
                        "Holdings Value": asset.cryptoHoldings,
                        "PL %": asset.plPercentValue,
                        "PL Value": asset.plValue,
                        "Current Price": asset.currentPrice,
                        "Yesterday Change Percent": asset.yesterdayChangePercent,
                        "One Hour Change Percent": asset.oneHourChangePercent,
                        "Seven Days Change Percent": asset.sevenDaysChangePercent,
                        "Holdings Percent": asset.holdingsPercent,
                        "Asset Name": asset.name,
                        "Symbol": asset.symbol,
                        "Slag": asset.slug,
                        "lastUpdated": asset.lastUpdated,
                        "Total Fee": asset.totalFee,
                        "Total Buy Spent": asset.totalBuySpent,
                        "Buy Avg Price": asset.buyAvgPrice,
                        "Fixed Profit": asset.fixedProfit,
                    })
                df = DataFrame(rows)
                df.to_excel(writer, sheet_name=portfolio.portfolioName[:30], index=False)
