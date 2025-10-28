### CoinsScraper
The goal of this simple python scripts is to extract data from your crypto portfolio on coinmarketcap.com into excel file.
### What is the problem with CoinMarketCap’s Portfolio
First of all, it would be more correct to say CoinMarketCap’s Portfolio is powerfull instrument to take control of your crypto investments. 
It offers a simple and secure way to track all your digital assets in one place. Whether you’re holding Bitcoin, altcoins, or NFTs portfolio 
tool helps you monitor real-time prices, performance trends, and total value with precision and ease. But it has a problem with how it calculate 
[Average Buy Price](https://coinmarketcap.com/academy/article/how-cmc-calculates-your-portfolio-profits#:~:text=1.-,Average%20Buy%20Price%3A,-We%20calculate%20this) 
it is SUM(buy price* quantity)/SUM(quantity). This formula work properly until we don`t have sell transactions and the more we 
have sell transactions, the bigger the error becomes. The CoinsScraper solve this problem
### How CoinsScraper Works

CoinsScraper is a Python-based automation tool designed to accurately extract and recalculate your crypto portfolio data from **CoinMarketCap’s Portfolio** into an Excel file.  
It not only collects your asset data but also fixes the calculation errors in the platform’s **Average Buy Price** and **Fixed Profit** metrics.

#### Step-by-step process:

1. **Portfolio IDs loading**  
   The script first connects to your CoinMarketCap account and retrieves all **portfolio IDs** available in your account.

2. **Portfolio processing**  
   It then iterates through each portfolio ID individually.

3. **Coins extraction**  
   For every portfolio, CoinsScraper downloads the **complete list of coins** contained in it.

4. **Per-coin data handling**  
   For each coin in the portfolio:
   - Fetches the **full information** about the coin (price, quantity, average buy price history, etc.).
   - **Recalculates the Average Buy Price** using a more accurate formula that takes into account sell transactions — solving the error present in CoinMarketCap’s native calculation.  
   - **Recomputes the Fixed Profit**, since it directly depends on the corrected Average Buy Price.

5. **Data export**  
   The script saves the recalculated information for each coin as a **single row** in an **Excel sheet**, creating a separate sheet for every portfolio.

---

With these steps, **CoinsScraper** ensures your portfolio data reflects the **true average buy price and profit**, providing a more precise overview of your crypto performance than CoinMarketCap’s default calculation.
