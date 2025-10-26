from os import path

import openpyxl

import MyRequests


def creatSheetFromJson(aPortfolioJson: dict, aAbsolutePath):
    for coin in aPortfolioJson["data"]["manualSummary"][0]["list"]:
        print(coin["symbol"])
    if path.isfile(aAbsolutePath):
        coins_wb = openpyxl.load_workbook(aAbsolutePath)
    else:
        coins_wb = openpyxl.Workbook()
    portfolio_name = aPortfolioJson["data"]["manualSummary"][0]["portfolioName"]
    coins_wb.create_sheet(portfolio_name)
    tableHeader = list(aPortfolioJson["data"]["manualSummary"][0]["list"][0].keys())
    tableHeader.append("fixedProfit")
    coins_wb[portfolio_name].append(tableHeader)
    for coin in aPortfolioJson["data"]["manualSummary"][0]["list"]:
        transactions = MyRequests.getPortfoliosTransactions(aPortfolioJson["portfolioId"], coin["cryptocurrencyId"])
        coin["buyAvgPrice"] = avgBuyPriceFromTransactions(transactions)
        fixedProfit = fixedProfitFromTransactions(transactions)
        coinRow = list(coin.values())
        coinRow.append(fixedProfit)
        coins_wb[portfolio_name].append(coinRow)
    coins_wb.save(aAbsolutePath)
    coins_wb.close()


#    coins_wb.active.cell()


def addCoinPropertiesToShets(aAbsolutePath):
    coin_url_template = "https://coinmarketcap.com/currencies/"
    inner_text_ath = "All-time high"
    inner_text_atl = "All-time low"
    inner_text_rank = "rank"
    # xpath_ath = '//*[@id="__next"]/div[2]/div/div[2]/div/div/div[1]/div[2]/section/div/div[5]/div[2]/div/div[3]/div/div[2]/span/text()'
    # xpath_atl = '//*[@id="__next"]/div[2]/div/div[2]/div/div/div[1]/div[2]/section/div/div[5]/div[2]/div/div[4]/div/div[2]/span/text()'
    xpath_rank = '//*[@id="section-coin-stats"]/div/dl/div[1]/div[2]/div/span/text()[2]'
    coins_wb = openpyxl.load_workbook(aAbsolutePath)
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
            row[ath_col].value = MyRequests.getPropertyByXPath(coin_url, inner_text_ath)
            row[atl_col].value = MyRequests.getPropertyByXPath(coin_url, inner_text_atl)
            row[rank_col].value = MyRequests.getPropertyByXPath_2(coin_url, xpath_rank)
    coins_wb.save(aAbsolutePath)
    coins_wb.close()


def clearWorkbook(aAbsolutePath):
    if path.isfile(aAbsolutePath):
        wb = openpyxl.load_workbook(aAbsolutePath)
        for ws in wb.worksheets:
            wb.remove_sheet(ws)
        wb.create_sheet("First sheet")
        wb.save(aAbsolutePath)


def avgBuyPriceFromTransactions(aTransactionsJson: dict):
    avgBuyPrice = 0
    coins = 0
    value = 0
    for transaction in reversed(aTransactionsJson["data"]["list"]):
        if transaction["transactionType"] == "buy":
            coins = coins + transaction["amount"]
            value = value + transaction["amount"] * transaction["price"]
            avgBuyPrice = value / coins
        elif transaction["transactionType"] == "sell":
            coins = coins - transaction["amount"]
            value = avgBuyPrice * coins
        # print(transaction['transactionType'] + ": " + transaction['transactionTime'])
    return avgBuyPrice


def fixedProfitFromTransactions(aTransactionsJson: dict):
    avgBuyPrice = 0
    coins = 0
    value = 0
    fixedProfit = 0
    for transaction in reversed(aTransactionsJson["data"]["list"]):
        if transaction["transactionType"] == "buy":
            coins = coins + transaction["amount"]
            value = value + transaction["amount"] * transaction["price"]
            avgBuyPrice = value / coins
        elif transaction["transactionType"] == "sell":
            coins = coins - transaction["amount"]
            value = avgBuyPrice * coins
            fixedProfit = fixedProfit + (
                transaction["amount"] * transaction["price"] - transaction["amount"] * avgBuyPrice
            )
        # print(transaction['transactionType'] + ": " + transaction['transactionTime'])
    return fixedProfit


# def replaceDotToComma (aWorkSheet):
#    for i in range(1,aWorkSheet.max_row):
#        for j in range(0, aWorkSheet.max_column)
#            aWorkSheet.cell(row = i, column = j, value =str(aWorkSheet.cell(row = i, column = j)).replace(.) )
