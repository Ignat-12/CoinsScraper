# 🔍 CoinsScraper

CoinsScraper is an asynchronous Python application that extract data from your crypto portfolio on
**CoinMarketCap.com**, recalculates key metrics with using this approach that yield more analytically
meaningful results and export to an **Excel file**.

---

## ❓ What is the problem with CoinMarketCap’s Portfolio?

First of all, it would be more accurate to say that CoinMarketCap’s Portfolio is a powerful tool for managing
and tracking your crypto investments. It offers a simple and secure way to monitor all your digital assets in
one place. Whether you're holding **Bitcoin** or **altcoins**, 
the portfolio tool helps you track **real-time prices**, **performance trends**, and the **total value** of 
your portfolio with precision and ease.

However, there is a significant limitation in the way CoinMarketCap calculates the **Average Buy Price**. 
While the calculation itself is not incorrect, it provides limited informational and analytical value, 
making it less useful for informed buy/sell decision-making.
According to the official CoinMarketCap
[documentation](https://coinmarketcap.com/academy/article/how-cmc-calculates-your-portfolio-profits#:~:text=1.-,Average%20Buy%20Price%3A,-We%20calculate%20this) ,
the Average Buy Price is calculated as:

$$
\text{Average Buy Price} = \frac{\sum (\text{buy price} \times \text{quantity})}{\sum (\text{quantity})}
$$

This formula provides accurate results when only buy transactions are present.  
However, when sell transactions occur, they are not taken into account, which affect the calculation.  
**CoinsScraper** addresses this by calculating the Average Buy Price while considering both buy and sell transactions.

---

## ⚙️ How CoinsScraper Works

1. **Authentication**
   - Tries to load saved authorization cookies from `cookies.txt`
   - If cookies are missing or invalid, performs login via **Selenium**
   - Saves valid cookies for future runs

2. **Load Portfolios**
   - Fetches all portfolio IDs from CoinMarketCap
   - Loads each portfolio asynchronously
     - For every asset in a portfolio loads full transaction history asynchronously

3. **Recalculate Metrics**
   - Average Buy Price (buy + sell transaction)
   - Fixed Profit (buy + sell transaction)

4. **Export to Excel**
   The results for each portfolio (including recalculated **Average Buy Price** and **Fixed Profit** for each coin)
   are saved into separate sheets
   in an Excel file

---

## 🧠 Average Buy Price Logic (Simplified)
CoinsScraper recalculates the Average Buy Price by replaying the full transaction history step by step, 
instead of relying on a single weighted formula.
Transactions are processed in reverse chronological order (from oldest to newest logical state):

- `buy` → increases position and recalculates average
- `sell` → decreases position and keeps the average unchanged

This approach reflects the **real economic cost basis** of remaining assets.

---

## 🔐 Authentication & Runtime Behavior

CoinsScraper uses **cookie-based authentication** with a Selenium fallback. The program behavior
depends on the presence and contents of the `.env` and `cookies.txt` files.

### First run behavior

#### ✅ `.env` file exists and contains credentials

```env
CMC_EMAIL=your_email@example.com
CMC_PASSWORD=your_password
```

- Selenium opens the CoinMarketCap login page
- Email and password are **filled automatically**
- User only needs to **solve the CAPTCHA manually**

After successful login:

- authorization cookies are saved to `cookies.txt`

---

#### ❌ `.env` file is missing or empty

- Selenium opens the CoinMarketCap login page
- user **manually enters email and password**
- user solves the CAPTCHA

After successful login:

- authorization cookies are saved to `cookies.txt`

---

### Subsequent runs behavior

On subsequent application runs:

- Selenium is **not started**
- authentication is performed using saved cookies from `cookies.txt`
- `.env` file and credentials are **no longer required**

If cookies are missing or expired:

- the application automatically falls back to **First run behavior**

---

> Credentials are only required for **initial authentication** or when cookies expire.

---

## ▶️ How to Run

### 1️⃣ Install dependencies

```bash
pip install -r requirements.txt
```
> In order for the program to work, you also need 
> the [Chrome browser](https://www.google.com/intl/en/chrome/) installed.

### 2️⃣ Create `.env` file (optional)

```env
CMC_EMAIL=your_email@example.com
CMC_PASSWORD=your_password
```
> - .env file is optional, so if you don`t create it, the program opens the CoinMarketCap login page, where you
> need manually enters email and password
> 
> - Credentials are only needed on the **first run** or if cookies expire.

### 3️⃣ Run application

```bash
python main.py
```

---

## 📊 Output

After successful execution, CoinsScraper generates an Excel report `My coins.xlsx` with recalculated portfolio data.


### Structure of `My coins.xlsx`

- One sheet per portfolio
- Sheet name equals the portfolio name (trimmed to Excel limits)

### Columns include

For each asset in the portfolio:

- Asset name and symbol
- Current price and holdings value
- Amount held
- Recalculated **Average Buy Price**
- **Fixed (realized) Profit**
- Profit / Loss (value and percentage)
- Short-term and long-term price change metrics

---

## 🚧 Limitations

- CoinsScraper uses **unofficial CoinMarketCap endpoints** (may break if API changes)
- Requires Selenium and Chrome browser
- Read‑only access (no portfolio modifications)

---

## 🚀 Future Roadmap

CoinsScraper is actively evolving and designed with future extensibility in mind. Planned improvements include:

### 📦 Portfolio Snapshots & Historical Data

- Persisting **portfolio snapshots in a database** on each run
- Storing historical portfolio states for long-term tracking
- Exporting historical data:
  - first to Excel
  - later directly to a user interface

This will allow users to analyze **portfolio dynamics over time**, not just the current state.

---

### 🌐 Web Application

- Backend service (API-first architecture)
- Web-based frontend
- Responsive UI optimized for:
  - desktop browsers
  - mobile devices

The goal is to make portfolio analytics accessible **from anywhere**, without running scripts locally.

---

### 📊 UI-based Data Visualization

- Displaying portfolio tables directly in the web interface
- Replacing Excel-only output with interactive tables
- Laying the groundwork for:
  - filters
  - sorting
  - visual analytics (charts, trends)

---

These improvements will transform CoinsScraper from a standalone script into a full-featured portfolio
analytics platform.

---

## 📜 Disclaimer

This project is **not affiliated with CoinMarketCap**. Use it at your own risk.


