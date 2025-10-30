# 🔍 CoinsScraper

The goal of this simple Python script is to extract data from your crypto portfolio on **CoinMarketCap.com** and export it into an **Excel file**.

---

## ❓ What is the problem with CoinMarketCap’s Portfolio?

First of all, it would be more accurate to say that CoinMarketCap’s Portfolio is a powerful tool for managing and tracking your crypto investments.
It offers a simple and secure way to monitor all your digital assets in one place. Whether you're holding **Bitcoin** or **altcoins**, 
the portfolio tool helps you track **real-time prices**, **performance trends**, and the **total value** of your portfolio with precision and ease.

However, there is a significant issue with the way CoinMarketCap calculates the **Average Buy Price**.  
According to the official CoinMarketCap 
[documentation](https://coinmarketcap.com/academy/article/how-cmc-calculates-your-portfolio-profits#:~:text=1.-,Average%20Buy%20Price%3A,-We%20calculate%20this) ,
the Average Buy Price is calculated as:

$$
\text{Average Buy Price} = \frac{\sum (\text{buy price} \times \text{quantity})}{\sum (\text{quantity})}
$$

This formula works well until we don`t have **sell transactions**.  
The more sell transactions you have, the more significant the error becomes in the calculation.  
**CoinsScraper** solves this problem by calculating the Average Buy Price correctly, considering both **buy** and **sell** transactions.

---

## ⚙️ How CoinsScraper Works

1. **Fetch Portfolio IDs:**  
   The program starts by fetching all portfolio IDs from your CoinMarketCap account.

2. **Iterate Through Each Portfolio:**  
   For each portfolio, the script goes through every individual coin.

3. **Coins extraction**  
   For every portfolio, CoinsScraper downloads the **complete list of coins** contained in it.

4. **Fetch Coin Data:**  
   For each coin in the portfolio:
   - Fetches the **full information** about the coin (price, quantity, average buy price history, etc.).
   - **Recalculates the Average Buy Price** using a more accurate formula that takes into account sell transactions — solving the error present in CoinMarketCap’s
     native calculation.  
   - **Recomputes the Fixed Profit**, since it directly depends on the corrected Average Buy Price.

4. **Recalculate Average Buy Price:**  
   CoinsScraper recalculates the Average Buy Price more accurately, using a method that takes both **buy** and **sell** transactions into account — addressing
   the issues in CoinMarketCap’s calculation.

6. **Export to Excel:**  
   The results for each portfolio (including recalculated **Average Buy Price** and **Fixed Profit** for each coin) are saved into **separate sheets**
   in an Excel file — making it easy to view and analyze your portfolio performance.

---

With these steps, **CoinsScraper** ensures your portfolio data reflects the **true average buy price and profit**, providing a more precise overview of your crypto 
performance than CoinMarketCap’s default calculation.
