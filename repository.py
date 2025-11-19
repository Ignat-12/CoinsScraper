from abc import ABC, abstractmethod

from cmc_requests import (
    CmcResponseParser,
    CmcRequestManager,
    ExcelPortfolioStorage,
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
    def save_portfolio(self, portfolio: Portfolio): ...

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
