

class Transaction:
    def __init__(
        self,
        transactionType,
        amount,
        price,
        inputPrice,
        **kwargs,
    ):
        self.transactionType = transactionType
        self.amount = amount
        self.price = price
        self.inputPrice = inputPrice


class Asset:
    def __init__(
        self,
        cryptocurrencyId,
        amount,
        cryptoHoldings,
        plPercentValue,
        plValue,
        currentPrice,
        yesterdayChangePercent,
        oneHourChangePercent,
        sevenDaysChangePercent,
        holdingsPercent,
        name,
        symbol,
        slug,
        lastUpdated,
        totalFee,
        totalBuySpent,
        buyAvgPrice: float = None,
        fixedProfit: float = None,
        transactions: list[Transaction] = None,
        **kwargs,
    ):
        self.cryptocurrencyId = cryptocurrencyId
        self.amount = amount
        self.cryptoHoldings = cryptoHoldings
        self.plPercentValue = plPercentValue
        self.plValue = plValue
        self.currentPrice = currentPrice
        self.yesterdayChangePercent = yesterdayChangePercent
        self.oneHourChangePercent = oneHourChangePercent
        self.sevenDaysChangePercent = sevenDaysChangePercent
        self.holdingsPercent = holdingsPercent
        self.name = name
        self.symbol = symbol
        self.slug = slug
        self.lastUpdated = lastUpdated
        self.totalFee = totalFee
        self.totalBuySpent = totalBuySpent
        self._buyAvgPrice = buyAvgPrice
        self._fixedProfit = fixedProfit
        self.transactions = transactions or []

    def set_transactions(self, transactions: list[Transaction]):
        self.transactions = transactions

    @property
    def buyAvgPrice(self) -> float | None:
        if self._buyAvgPrice is not None:
            return self._buyAvgPrice

        if not self.transactions:
            return None

        self._buyAvgPrice = self._calc_avg_buy_price()
        return self._buyAvgPrice

    def _calc_avg_buy_price(self)->float:
        avg_buy_price = 0
        coins = 0
        value = 0
        for transaction in reversed(self.transactions):
            if transaction.transactionType == "buy":
                coins = coins + transaction.amount
                value = value + transaction.amount * transaction.price
                avg_buy_price = value / coins
            elif transaction.transactionType == "sell":
                coins = coins - transaction.amount
                value = avg_buy_price * coins
        return avg_buy_price

    @property
    def fixedProfit(self)->float | None:
        if self._fixedProfit is not None:
            return self._fixedProfit

        if not self.transactions:
            return None

        self._fixedProfit = self._calc_fixed_profit()
        return self._fixedProfit

    def _calc_fixed_profit(self)->float:
        avg_buy_price = 0
        coins = 0
        value = 0
        fixed_profit = 0
        for transaction in reversed(self.transactions):
            if transaction.transactionType == "buy":
                coins = coins + transaction.amount
                value = value + transaction.amount * transaction.price
                avg_buy_price = value / coins
            elif transaction.transactionType == "sell":
                coins = coins - transaction.amount
                value = avg_buy_price * coins
                fixed_profit = fixed_profit + (
                        transaction.amount * transaction.price - transaction.amount * avg_buy_price
                )
        return fixed_profit


class Portfolio:
    def __init__(
        self,
        portfolioId,
        portfolioName,
        ownWallet,
        assets: list[Asset] = None
    ):
        self.portfolioId = portfolioId
        self.portfolioName = portfolioName
        self.ownWallet = ownWallet
        self.assets = assets or []

    def append_asset(self, asset: Asset):
        self.assets.append(asset)