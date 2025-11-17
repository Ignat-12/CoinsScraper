import json
from abc import ABC, abstractmethod
from os import getenv, path

from dotenv import load_dotenv
from openpyxl import Workbook,load_workbook
from pandas import ExcelWriter, DataFrame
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
            portfolioId=portfolio_json["portfolioId"],
            portfolioName=portfolio_json["portfolioName"],
            ownWallet=portfolio_json["ownWallet"],
            assets=assets
        )
        return portfolio

    @staticmethod
    def pars_asset_transactions(transactions_json: dict)->list[Transaction]:
        list_of_transactions = [Transaction(**transaction) for transaction in transactions_json["data"]["list"]]
        return list_of_transactions


def avg_buy_price_from_transactions(transactions: dict[dict])->float:
    avg_buy_price = 0
    coins = 0
    value = 0
    for transaction in reversed(transactions):
        if transaction["transactionType"] == "buy":
            coins = coins + transaction["amount"]
            value = value + transaction["amount"] * transaction["price"]
            avg_buy_price = value / coins
        elif transaction["transactionType"] == "sell":
            coins = coins - transaction["amount"]
            value = avg_buy_price * coins
    return avg_buy_price


def fixed_profit_from_transactions(transactions: list[dict])->float:
    avg_buy_price = 0
    coins = 0
    value = 0
    fixed_profit = 0
    for transaction in reversed(transactions):
        if transaction["transactionType"] == "buy":
            coins = coins + transaction["amount"]
            value = value + transaction["amount"] * transaction["price"]
            avg_buy_price = value / coins
        elif transaction["transactionType"] == "sell":
            coins = coins - transaction["amount"]
            value = avg_buy_price * coins
            fixed_profit = fixed_profit + (
                transaction["amount"] * transaction["price"] - transaction["amount"] * avg_buy_price
            )
    return fixed_profit


class PortfolioStorage(ABC):
    @abstractmethod
    def save(self, portfolio: list[Portfolio]):
        pass


class ExcelPortfolioStorage(PortfolioStorage):
    def __init__(self, file_name: str):
        self.file_name = file_name
        self.portfolio_wb = Workbook()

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
                        "Total Fee": asset.totalFee,
                        "Total Buy Spent": asset.totalBuySpent,
                        "Buy Avg Price": asset.buyAvgPrice,
                        "Fixed Profit": asset.fixedProfit,
                    })
                df = DataFrame(rows)
                df.to_excel(writer, sheet_name=portfolio.portfolioName[:30], index=False)

