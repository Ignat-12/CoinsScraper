import json
import re
from os import getenv

from bs4 import BeautifulSoup
from dotenv import load_dotenv
from lxml import etree
from requests import request


load_dotenv()
COOKIES = getenv("CMC_COOKIES")


def get_list_of_portfolios():
    url = "https://api.coinmarketcap.com/asset/v4/portfolio/group/queryAll"

    payload = json.dumps({})
    headers = {
        "platform": "web",
        "Cookie": COOKIES,
        "Content-Type": "application/json",
    }

    response = json.loads(request("POST", url, headers=headers, data=payload).text)

    portfolios = []
    for portfolio in response["data"][1:]:
        print(portfolio["portfolioSourceId"])
        portfolios.append(portfolio["portfolioSourceId"])
    return portfolios


def get_portfolio(portfolio_id):
    url = "https://api.coinmarketcap.com/asset/v3/portfolio/query-summary"

    payload = json.dumps(
        {
            "portfolioSourceId": portfolio_id,
            "portfolioType": "manual",
            "cryptoUnit": 2781,
            "currentPage": 1,
            "pageSize": 1000,
        }
    )
    headers = {
        "platform": "web",
        "Cookie": COOKIES,
        "Content-Type": "application/json",
    }
    portfolio = json.loads(request("POST", url, headers=headers, data=payload).text)
    portfolio["portfolioId"] = portfolio_id
    return portfolio


def get_property_by_xpath(url, inner_text):

    payload = {}
    headers = {}

    response = request("GET", url, headers=headers, data=payload)
    soup = BeautifulSoup(response.content, "html.parser")
    # site = lxml.html.fromstring(response.text)
    # dom_site = etree.HTML(str(soup))
    # Find aInnerText in html documen and his third parent tag, and at the end get all inner text separated ';'
    tag_text = soup.find(string=inner_text).parent.parent.parent.get_text(";")
    start_index_in_text = tag_text.find("$")
    if start_index_in_text != -1:
        # index_tripledot = tag_text.find("...")
        # if index_tripledot != -1:
        tag_text = tag_text.replace("...", "0000")
        end_index_in_text = tag_text.find(";", start_index_in_text)
        if tag_text[start_index_in_text + 1] == ";":
            return -1
        return float(tag_text[start_index_in_text + 1 : end_index_in_text].replace(",", ""))
    else:
        return ""

    # tag = site.find_class("sc-aef7b723-0 sc-55349342-0 guaEmH coin-stats")


def get_portfolios_transactions(portfolio_id, cryptocurrency_id):
    url = "https://api.coinmarketcap.com/asset/v3/portfolio/queryTransactionsByCrypto"

    payload = json.dumps(
        {
            "portfolioSourceId": portfolio_id,
            "cryptocurrencyId": cryptocurrency_id,
            "cryptoUnit": 2781,
            "currentPage": 1,
            "pageSize": 1000,
        }
    )
    headers = {
        "platform": "web",
        "Cookie": COOKIES,
        "Content-Type": "application/json",
    }
    return json.loads(request("POST", url, headers=headers, data=payload).text)


def get_property_by_xpath_2(url, inner_text):

    payload = {}
    headers = {}

    response = request("GET", url, headers=headers, data=payload)
    soup = BeautifulSoup(response.content, "html.parser")
    # site = lxml.html.fromstring(response.text)
    dom_site = etree.HTML(str(soup))
    value = dom_site.xpath(inner_text)[0]
    # print(re.search(r"\d+\.?\d*",value)[0])
    # print("stop")
    return re.search(r"\d+\.?\d*", value)[0]
