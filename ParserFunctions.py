from os import path

import openpyxl

import MyRequests


def create_sheet_from_json(portfolio_json: dict, absolute_path):
    for coin in portfolio_json["data"]["manualSummary"][0]["list"]:
        print(coin["symbol"])
    if path.isfile(absolute_path):
        coins_wb = openpyxl.load_workbook(absolute_path)
    else:
        coins_wb = openpyxl.Workbook()
    portfolio_name = portfolio_json["data"]["manualSummary"][0]["portfolioName"]
    coins_wb.create_sheet(portfolio_name)
    table_header = list(portfolio_json["data"]["manualSummary"][0]["list"][0].keys())
    table_header.append("fixedProfit")
    coins_wb[portfolio_name].append(table_header)
    for coin in portfolio_json["data"]["manualSummary"][0]["list"]:
        transactions = MyRequests.get_portfolios_transactions(portfolio_json["portfolioId"], coin["cryptocurrencyId"])
        coin["buyAvgPrice"] = avg_buy_price_from_transactions(transactions)
        fixed_profit = fixed_profit_from_transactions(transactions)
        coin_row = list(coin.values())
        coin_row.append(fixed_profit)
        coins_wb[portfolio_name].append(coin_row)
    coins_wb.save(absolute_path)
    coins_wb.close()


#    coins_wb.active.cell()


def add_coin_properties_to_sheets(absolute_path):
    coin_url_template = "https://coinmarketcap.com/currencies/"
    inner_text_ath = "All-time high"
    inner_text_atl = "All-time low"
    inner_text_rank = "rank"
    # xpath_ath = '//*[@id="__next"]/div[2]/div/div[2]/div/div/div[1]/div[2]/section/div/div[5]/div[2]/div/div[3]/div/div[2]/span/text()'
    # xpath_atl = '//*[@id="__next"]/div[2]/div/div[2]/div/div/div[1]/div[2]/section/div/div[5]/div[2]/div/div[4]/div/div[2]/span/text()'
    xpath_rank = '//*[@id="section-coin-stats"]/div/dl/div[1]/div[2]/div/span/text()[2]'
    coins_wb = openpyxl.load_workbook(absolute_path)
    for portfolios in list(coins_wb)[1 : len(coins_wb.worksheets)]:
        slug_col = list(portfolios.values)[0].index("slug")
        portfolios.cell(row=1, column=portfolios.max_column + 1, value=inner_text_ath)
        ath_col = portfolios.max_column - 1
        portfolios.cell(row=1, column=portfolios.max_column + 1, value=inner_text_atl)
        atl_col = portfolios.max_column - 1
        portfolios.cell(row=1, column=portfolios.max_column + 1, value=inner_text_rank)
        rank_col = portfolios.max_column - 1
        for row in list(portfolios.rows)[1 : portfolios.max_row]:
            print(row[slug_col].value)
            print("hi")
            coin_url = coin_url_template + row[slug_col].value
            row[ath_col].value = MyRequests.get_property_by_xpath(coin_url, inner_text_ath)
            row[atl_col].value = MyRequests.get_property_by_xpath(coin_url, inner_text_atl)
            row[rank_col].value = MyRequests.get_property_by_xpath_2(coin_url, xpath_rank)
    coins_wb.save(absolute_path)
    coins_wb.close()


def clear_workbook(absolute_path):
    if path.isfile(absolute_path):
        wb = openpyxl.load_workbook(absolute_path)
        for ws in wb.worksheets:
            wb.remove_sheet(ws)
        wb.create_sheet("First sheet")
        wb.save(absolute_path)


def avg_buy_price_from_transactions(transactions_json: dict):
    avg_buy_price = 0
    coins = 0
    value = 0
    for transaction in reversed(transactions_json["data"]["list"]):
        if transaction["transactionType"] == "buy":
            coins = coins + transaction["amount"]
            value = value + transaction["amount"] * transaction["price"]
            avg_buy_price = value / coins
        elif transaction["transactionType"] == "sell":
            coins = coins - transaction["amount"]
            value = avg_buy_price * coins
        # print(transaction['transactionType'] + ": " + transaction['transactionTime'])
    return avg_buy_price


def fixed_profit_from_transactions(transactions_json: dict):
    avg_buy_price = 0
    coins = 0
    value = 0
    fixed_profit = 0
    for transaction in reversed(transactions_json["data"]["list"]):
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
        # print(transaction['transactionType'] + ": " + transaction['transactionTime'])
    return fixed_profit


# def replace_dot_to_comma (work_sheet):
#    for i in range(1,work_sheet.max_row):
#        for j in range(0, work_sheet.max_column)
#            work_sheet.cell(row = i, column = j, value =str(work_sheet.cell(row = i, column = j)).replace(.) )
