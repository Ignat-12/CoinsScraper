from abc import ABC, abstractmethod

from pandas import ExcelWriter, DataFrame

from cmc_requests import (
    CmcResponseParser,
    CmcRequestManager,
)
from models import Portfolio, Transaction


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

class CmcApiRepository(PortfolioLoaderRepository):
    def __init__(self, request_manager: CmcRequestManager, response_parser: CmcResponseParser):
        self.request_manager = request_manager
        self.parser = response_parser

    def load_portfolio_ids(self) ->list[str]:
        ids_json = self.request_manager.get_list_of_portfolios()
        portfolio_ids = self.parser.pars_list_of_portfolios(ids_json)
        return portfolio_ids

    def load_portfolio(self, pid: str)->Portfolio:
        portfolio_json = self.request_manager.get_portfolio_assets(pid)
        portfolio = self.parser.pars_portfolio_assets(portfolio_json)
        for asset in portfolio.assets:
            asset.set_transactions(self._load_transaction(portfolio.portfolioId,asset.cryptocurrencyId))
        return  portfolio

    def _load_transaction(self, pid: str, cid: int)->list[Transaction]:
        resp = self.request_manager.get_asset_transactions(pid, cid)
        return self.parser.pars_asset_transactions(resp)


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
