
from ParserFunctions import clearWorkbook, creatSheetFromJson
from MyRequests import GetListOfPortfolios, GetPortfolio
# MyRequests.getPropertyByXPath_2("https://coinmarketcap.com/currencies/biconomy/",'//*[@id="section-coin-stats"]/div/dl/div[1]/div[2]/div/span/text()[2]')
# MyRequests.getPropertyByXPath_2("https://coinmarketcap.com/currencies/biconomy/",'//*[@id="__next"]/div[2]/div/div[2]/div/div/div[1]/div[2]/section/div/div[5]/div[2]/div/div[3]/div/div[2]/span/text()')

absolutepath = "C:\Py projects\CoinsToExel\My coins.xlsx"
clearWorkbook(absolutepath)
portfolis = GetListOfPortfolios()
for porfolioId in portfolis:
    jsonPortfolio = GetPortfolio(porfolioId)
    creatSheetFromJson(jsonPortfolio, absolutepath)

# ParserFunctions.addCoinPropertiesToShets(absolutepath)


# print(response.text)
# txtResponse = response.text
# portfolioJson = json.loads(txtResponse)
# ParserFunctions.creatSheetFromJson(portfolioJson)
