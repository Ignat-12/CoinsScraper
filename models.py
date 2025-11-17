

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
        buyAvgPrice,
        totalBuySpent,
        fixedProfit: float = None,
        transactions: list[Transaction] = None,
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
        self.buyAvgPrice = buyAvgPrice
        self.totalBuySpent = totalBuySpent
        self.fixedProfit = fixedProfit
        self.transactions = transactions or []

    def set_transactions(self, transactions: list[Transaction]):
        self.transactions = transactions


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