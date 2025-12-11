from models import Asset, Portfolio, Transaction


class CmcRequestManagerAsync:
    def __init__(self, client):
        self.client = client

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
            assets.append(Asset(
                cryptocurrency_id=asset["cryptocurrencyId"],
                amount=asset["amount"],
                crypto_holdings=asset["cryptoHoldings"],
                pl_percent_value=asset["plPercentValue"],
                pl_value=asset["plValue"],
                current_price=asset["currentPrice"],
                yesterday_change_percent=asset["yesterdayChangePercent"],
                one_hour_change_percent=asset["oneHourChangePercent"],
                seven_days_change_percent=asset["sevenDaysChangePercent"],
                holdings_percent=asset["holdingsPercent"],
                name=asset["name"],
                symbol=asset["symbol"],
                slug=asset["slug"],
                last_updated=asset["lastUpdated"],
                total_fee=asset["totalFee"],
                total_buy_spent=asset["totalBuySpent"],
            ))

        portfolio = Portfolio(
            portfolio_id=json_response["portfolioId"],
            portfolio_name=portfolio_json["portfolioName"],
            own_wallet=portfolio_json["ownWallet"],
            assets=assets
        )
        return portfolio

    @staticmethod
    def pars_asset_transactions(transactions_json: dict)->list[Transaction]:
        transactions = [
            Transaction(
                transaction_type=transaction["transactionType"],
                price=transaction["price"],
                amount=transaction["amount"],
            )
            for transaction in transactions_json["data"]["list"]
        ]
        return transactions
