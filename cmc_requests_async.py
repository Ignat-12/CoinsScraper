from models import Asset, Portfolio, Transaction


class CmcRequestManagerAsync:
    def __init__(self, client):
        self.base_url = "https://api.coinmarketcap.com/asset"
        self.base_payload = {
            # ID of the currency used to display portfolio values (e.g. USDid: 2781)
            "cryptoUnit": 2781,
            "currentPage": 1,
            "pageSize": 1000,
        }

        self.client = client

    async def get_portfolio_ids(self)->dict:
        url = f"{self.base_url}/v4/portfolio/group/queryAll"
        resp = await self.client.post(url, json={})
        if resp.status_code != 200:
            raise RuntimeError(
                f"CMC get portfolio ids request failed with status {resp.status_code}: {resp.text}"
            )
        return resp.json()

    async def get_portfolio(self, portfolio_id)->dict:
        url = f"{self.base_url}/v3/portfolio/query-summary"
        payload = {
                "portfolioSourceId": portfolio_id,
                "portfolioType": "manual",
                **self.base_payload,
        }

        resp = await self.client.post(url, json=payload)
        if resp.status_code != 200:
            raise RuntimeError(
                f"CMC get portfolio request failed with status {resp.status_code}: {resp.text}"
            )

        return  resp.json()

    async def get_asset_transactions(self, portfolio_id, cryptocurrency_id)->dict:
        url = f"{self.base_url}/v3/portfolio/queryTransactionsByCrypto"
        payload = {
                "portfolioSourceId": portfolio_id,
                "cryptocurrencyId": cryptocurrency_id,
                **self.base_payload,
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
        return [portfolio["portfolioSourceId"] for portfolio in json_response["data"][1:]]

    @staticmethod
    def pars_portfolio(json_response: dict)->Portfolio:
        portfolio_json = json_response["data"]["manualSummary"][0]

        assets = []
        for asset in portfolio_json["list"]:
            assets.append(Asset(**asset))

        return Portfolio(
            portfolio_id=portfolio_json["portfolioSourceId"],
            portfolio_name=portfolio_json["portfolioName"],
            own_wallet=portfolio_json["ownWallet"],
            assets=assets
        )

    @staticmethod
    def pars_asset_transactions(transactions_json: dict)->list[Transaction]:
        return [
            Transaction(
                transaction_type=transaction["transactionType"],
                price=transaction["price"],
                amount=transaction["amount"],
            )
            for transaction in transactions_json["data"]["list"]
        ]
