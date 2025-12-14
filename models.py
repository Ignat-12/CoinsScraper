import re
from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class Transaction:
    transaction_type: str
    amount: float
    price: float


@dataclass(kw_only=True)
class Asset:
    cryptocurrency_id: int
    amount: float
    crypto_holdings: float
    pl_percent_value: float
    pl_value: float
    current_price: float
    yesterday_change_percent: float
    one_hour_change_percent: float
    seven_days_change_percent: float
    holdings_percent: float
    name: str
    symbol: str
    slug: str
    last_updated: str
    total_fee: float
    total_buy_spent: float
    _avg_buy_price: float | None = None
    _fixed_profit: float | None = None
    transactions: list[Transaction] | None = None

    def __init__(self, *args, **kwargs):
        for key, value in kwargs.items():
            name = re.sub(r'(?<!^)(?=[A-Z])', '_', key).lower()
            setattr(self, name, value)

    def set_transactions(self, transactions: list[Transaction]):
        self.transactions = transactions

    @property
    def avg_buy_price(self) -> float | None:
        if self._avg_buy_price is not None:
            return self._avg_buy_price

        if not self.transactions:
            return None

        self._avg_buy_price = _calc_avg_buy_price(self.transactions)
        return self._avg_buy_price

    @property
    def fixed_profit(self) -> float | None:
        if self._fixed_profit is not None:
            return self._fixed_profit

        if not self.transactions:
            return None

        self._fixed_profit = _calc_fixed_profit(self.transactions)
        return self._fixed_profit


def _calc_avg_buy_price(transactions: list[Transaction]) -> float:
    avg_buy_price = 0
    coins = 0
    value = 0
    for transaction in reversed(transactions):
        if transaction.transaction_type == "buy":
            coins = coins + transaction.amount
            value = value + transaction.amount * transaction.price
            avg_buy_price = value / coins
        elif transaction.transaction_type == "sell":
            coins = coins - transaction.amount
            value = avg_buy_price * coins
    return avg_buy_price


def _calc_fixed_profit(transactions: list[Transaction]) -> float:
    avg_buy_price = 0
    coins = 0
    value = 0
    fixed_profit = 0
    for transaction in reversed(transactions):
        if transaction.transaction_type == "buy":
            coins = coins + transaction.amount
            value = value + transaction.amount * transaction.price
            avg_buy_price = value / coins
        elif transaction.transaction_type == "sell":
            coins = coins - transaction.amount
            value = avg_buy_price * coins
            fixed_profit = fixed_profit + (
                    transaction.amount * transaction.price - transaction.amount * avg_buy_price
            )
    return fixed_profit


@dataclass(kw_only=True)
class Portfolio:
    portfolio_id: str
    portfolio_name: str
    own_wallet: bool
    assets: list[Asset] | None = None
