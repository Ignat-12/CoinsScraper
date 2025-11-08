from MyRequests import get_list_of_portfolios, get_portfolio
from ParserFunctions import clear_workbook, create_sheet_from_json

# MyRequests.getPropertyByXPath_2("https://coinmarketcap.com/currencies/biconomy/",'//*[@id="section-coin-stats"]/div/dl/div[1]/div[2]/div/span/text()[2]')
# MyRequests.getPropertyByXPath_2("https://coinmarketcap.com/currencies/biconomy/",'//*[@id="__next"]/div[2]/div/div[2]/div/div/div[1]/div[2]/section/div/div[5]/div[2]/div/div[3]/div/div[2]/span/text()')

res_file_name = "My coins.xlsx"
clear_workbook(res_file_name)
portfolios_ids = get_list_of_portfolios()
for portfolio_id in portfolios_ids:
    json_portfolio = get_portfolio(portfolio_id)
    create_sheet_from_json(json_portfolio, res_file_name)

# ParserFunctions.add_coin_properties_to_sheets(absolute_path)


# print(response.text)
# txtResponse = response.text
# portfolioJson = json.loads(txtResponse)
# create_sheet_from_json(portfolioJson)
