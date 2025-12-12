from abc import ABC, abstractmethod
from asyncio import gather

from pandas import DataFrame, ExcelWriter

from cmc_requests_async import (
    CmcRequestManagerAsync,
    CmcResponseParser,
)
from models import Asset, Portfolio



class PortfolioLoaderRepository(ABC):
    @abstractmethod
    def load_portfolio_ids(self)->list[str]: ...

    @abstractmethod
    def load_portfolio(self, pid: str)->Portfolio: ...

    @abstractmethod
    def load_portfolios(self)->list[Portfolio]: ...


class PortfolioSaverRepository(ABC):
    @abstractmethod
    def save(self, portfolios: list[Portfolio]): ...

class CmcApiRepositoryAsync(PortfolioLoaderRepository):
    def __init__(self, request_manager_async: CmcRequestManagerAsync, response_parser: CmcResponseParser):
        self.request_manager = request_manager_async
        self.parser = response_parser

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
        resp = await self.request_manager.get_asset_transactions(pid, asset.cryptocurrency_id)
        asset.set_transactions(self.parser.pars_asset_transactions(resp))

    async def load_portfolios(self) ->list[Portfolio]:
        pids = await self.load_portfolio_ids()

        portfolios = await gather(
            *(
                self.load_portfolio(pid)
                for pid in pids
            )
        )
        return portfolios


class ExcelPortfolioRepository(PortfolioSaverRepository):
    def __init__(self, file_name: str):
        self.file_name = file_name

    def save(self, portfolios: list[Portfolio]):
        with ExcelWriter(self.file_name, engine="openpyxl", mode="w") as writer:
            for portfolio in portfolios:
                rows = []
                for asset in portfolio.assets:
                    rows.append({
                        "Portfolio Name": portfolio.portfolio_name,
                        "Cryptocurrency ID": asset.cryptocurrency_id,
                        "Amount": asset.amount,
                        "Holdings Value": asset.crypto_holdings,
                        "PL %": asset.pl_percent_value,
                        "PL Value": asset.pl_value,
                        "Current Price": asset.current_price,
                        "Yesterday Change Percent": asset.yesterday_change_percent,
                        "One Hour Change Percent": asset.one_hour_change_percent,
                        "Seven Days Change Percent": asset.seven_days_change_percent,
                        "Holdings Percent": asset.holdings_percent,
                        "Asset Name": asset.name,
                        "Symbol": asset.symbol,
                        "Slag": asset.slug,
                        "lastUpdated": asset.last_updated,
                        "Total Fee": asset.total_fee,
                        "Total Buy Spent": asset.total_buy_spent,
                        "Buy Avg Price": asset.avg_buy_price,
                        "Fixed Profit": asset.fixed_profit,
                    })
                df = DataFrame(rows)
                df.to_excel(writer, sheet_name=portfolio.portfolio_name[:30], index=False)
