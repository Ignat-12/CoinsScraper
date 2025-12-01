

from httpx import AsyncClient

from cookies_manager import CmcAuthCookiesManager
from models import Asset, Portfolio, Transaction




class CmcRequestManagerAsync:
    def __init__(self):
        headers = {
            "platform": "web",
            "Content-Type": "application/json",
        }
        self.cookies_manager = CmcAuthCookiesManager()
        self.client = AsyncClient()
        self.client.headers.update(headers)
        self.client.cookies.update(self.cookies_manager.cookies)


    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    async def get_portfolio_ids(self)->dict:
        url = "https://api.coinmarketcap.com/asset/v4/portfolio/group/queryAll"
        payload = {}
        resp = await self.client.post(url, json=payload)
        if resp.status_code != 200:
            raise RuntimeError(
                f"CMC get portfolio ids request failed with status {resp.status_code}: {resp.text}"
            )
        return resp.json()

    async def get_portfolio(self, portfolio_id)->dict:
        url = "https://api.coinmarketcap.com/asset/v3/portfolio/query-summary"
        payload = {
                "portfolioSourceId": portfolio_id,
                "portfolioType": "manual",
                # ID of the currency used to display portfolio values (e.g. USDid: 2781)
                "cryptoUnit": 2781,
                "currentPage": 1,
                "pageSize": 1000,
        }

        resp = await self.client.post(url, json=payload)
        if resp.status_code != 200:
            raise RuntimeError(
                f"CMC get portfolio request failed with status {resp.status_code}: {resp.text}"
            )

        portfolio = resp.json()
        portfolio["portfolioId"] = portfolio_id
        return portfolio

    async def get_asset_transactions(self, portfolio_id, cryptocurrency_id)->dict:
        url = "https://api.coinmarketcap.com/asset/v3/portfolio/queryTransactionsByCrypto"
        payload = {
                "portfolioSourceId": portfolio_id,
                "cryptocurrencyId": cryptocurrency_id,
                # ID of the currency used to display portfolio values (e.g. USDid: 2781)
                "cryptoUnit": 2781,
                "currentPage": 1,
                "pageSize": 1000,
        }

        resp = await self.client.post(url, json=payload)
        if resp.status_code != 200:
            raise RuntimeError(
                f"CMC get asset transactions request failed with status {resp.status_code}: {resp.text}"
            )

        return resp.json()


class CmcResponseParser:
    @staticmethod
    def pars_portfolio_ids(json_response: dict)->list[str]:
        ids = [portfolio["portfolioSourceId"] for portfolio in json_response["data"][1:]]
        return ids

    @staticmethod
    def pars_portfolio(json_response: dict)->Portfolio:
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
        transactions = [Transaction(**transaction) for transaction in transactions_json["data"]["list"]]
        return transactions
