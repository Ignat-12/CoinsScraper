import json
from abc import ABC, abstractmethod
from os import getenv, path

from dotenv import load_dotenv
from requests import Session

from models import Transaction, Asset, Portfolio

load_dotenv()

class CmcRequest(ABC):
    @abstractmethod
    def send(self):
        pass

class CmcPortfoliosRequest(CmcRequest):
    def __init__(self):
        pass

class CmcRequestManager:
    def __init__(self):
        headers = {
            "platform": "web",
            "Cookie": getenv("CMC_COOKIES"),
            "Content-Type": "application/json",
        }
        self.session = Session()
        self.session.headers.update(headers)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.session.close()

    def get_list_of_portfolios(self)->dict:
        url = "https://api.coinmarketcap.com/asset/v4/portfolio/group/queryAll"
        payload = "{}"
        return self.session.post(url, payload).json()

    def get_portfolio_assets(self, portfolio_id):
        url = "https://api.coinmarketcap.com/asset/v3/portfolio/query-summary"
        payload = json.dumps(
            {
                "portfolioSourceId": portfolio_id,
                "portfolioType": "manual",
                # ID of the currency used to display portfolio values (e.g. USDid: 2781)
                "cryptoUnit": 2781,
                "currentPage": 1,
                "pageSize": 1000,
            }
        )

        portfolio = self.session.post(url, payload).json()
        portfolio["portfolioId"] = portfolio_id
        return portfolio

    def get_asset_transactions(self, portfolio_id, cryptocurrency_id):
        url = "https://api.coinmarketcap.com/asset/v3/portfolio/queryTransactionsByCrypto"
        payload = json.dumps(
            {
                "portfolioSourceId": portfolio_id,
                "cryptocurrencyId": cryptocurrency_id,
                # ID of the currency used to display portfolio values (e.g. USDid: 2781)
                "cryptoUnit": 2781,
                "currentPage": 1,
                "pageSize": 1000,
            }
        )

        return self.session.post(url, payload).json()


class CmcResponseParser:
    @staticmethod
    def pars_list_of_portfolios(json_response: dict)->list[str]:
        portfolios = [portfolio["portfolioSourceId"] for portfolio in json_response["data"][1:]]
        print(portfolios)
        return portfolios

    @staticmethod
    def pars_portfolio_assets(json_response: dict)->Portfolio:
        portfolio_json = json_response["data"]["manualSummary"][0]

        assets = []
        for asset in portfolio_json["list"]:
            # delete buyAvgPrice because CMC don`t use sell transaction on calculation
            del asset["buyAvgPrice"]
            assets.append(Asset(**asset))

        portfolio = Portfolio(
            portfolioId=json_response["portfolioId"],
            portfolioName=portfolio_json["portfolioName"],
            ownWallet=portfolio_json["ownWallet"],
            assets=assets
        )
        return portfolio

    @staticmethod
    def pars_asset_transactions(transactions_json: dict)->list[Transaction]:
        list_of_transactions = [Transaction(**transaction) for transaction in transactions_json["data"]["list"]]
        return list_of_transactions
