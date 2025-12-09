from http.cookiejar import CookieJar, MozillaCookieJar
from httpx import AsyncClient
from requests.cookies import create_cookie
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager


class CmcAuthManagerAsync:
    LOGIN_URL = "https://coinmarketcap.com"
    TEST_URL = "https://api.coinmarketcap.com/asset/v4/portfolio/group/queryAll"
    COOKIES_FILE_NAME = "cookies.txt"
    AUTH_COOKIE_NAME = "Authorization"

    HEADER = {
        "platform": "web",
        "Content-Type": "application/json",
    }

    CSS_SELECTOR_BUTTON_MENU = "use[href='#menu-icon']"
    CSS_SELECTOR_BUTTON_LOG_IN_MODAL = "button[data-btnname='Log In']"
    CSS_SELECTOR_INPUT_EMAIL = "input[data-test='email-input']"
    CSS_SELECTOR_INPUT_PASSWORD = "input[data-test='password-input']"
    CSS_SELECTOR_BUTTON_LOG_IN_SUBMIT = "button[data-test='login-btn']"

    async def login(self, email: str, password: str, client: AsyncClient()) -> bool:
        client.headers.update(self.HEADER)
        valid = await self._auth_from_file(client)
        if not valid:
            valid = await self._auth_from_cmc(email, password, client)
            if not valid:
                return False
        return True

    async def _auth_from_file(self, client: AsyncClient)->bool:
        loaded = self._load_cookies_from_file(client)
        if loaded:
            return await self._is_valid(client)
        else:
            return loaded

    def _load_cookies_from_file(self, client: AsyncClient)->bool:
        jar = MozillaCookieJar(self.COOKIES_FILE_NAME)
        try:
            jar.load()
        except FileNotFoundError:
            return False
        client.cookies.update(jar)
        return True

    async def _auth_from_cmc(self, email: str, password: str, client: AsyncClient)->bool:
        loaded = self._load_cookies_from_cmc(email,password, client)
        if loaded:
            valid = await self._is_valid(client)
            if valid:
                self._save_auth_cookies_to_file(client)
            return valid
        else:
            return False

    def _load_cookies_from_cmc(self, email: str, password: str, client: AsyncClient)->bool:
        with webdriver.Chrome(service=Service(ChromeDriverManager().install())) as driver:
            driver.set_window_size(500, 700)
            driver.get(self.LOGIN_URL)
            try:
                # wait for loading and then click button that open main menu
                WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, self.CSS_SELECTOR_BUTTON_MENU))
                )
                driver.find_element(By.CSS_SELECTOR, self.CSS_SELECTOR_BUTTON_MENU).click()

                # wait for loading and then click button that open log in modal window
                WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, self.CSS_SELECTOR_BUTTON_LOG_IN_MODAL))
                )
                driver.find_element(By.CSS_SELECTOR, self.CSS_SELECTOR_BUTTON_LOG_IN_MODAL).click()

                # wait for loading submit button
                WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, self.CSS_SELECTOR_BUTTON_LOG_IN_SUBMIT))
                )

                # filling in the email and password for submit, if .env file containing them
                if email and password:
                    driver.find_element(By.CSS_SELECTOR, self.CSS_SELECTOR_INPUT_EMAIL).send_keys(email)
                    driver.find_element(By.CSS_SELECTOR, self.CSS_SELECTOR_INPUT_PASSWORD).send_keys(password)
                    driver.find_element(By.CSS_SELECTOR, self.CSS_SELECTOR_BUTTON_LOG_IN_SUBMIT).click()

                # wait for auth cookie
                WebDriverWait(driver, 100).until(
                    lambda d: d.get_cookie(self.AUTH_COOKIE_NAME) is not None
                )

                client.cookies.update(selenium_cookies_to_mozilla_cookie_jar(driver.get_cookies()))
            except TimeoutException as e:
                print("Some element not founded or internet is bad:")
                print(e.msg)
                return False
            return True


    def _save_auth_cookies_to_file(self, client: AsyncClient):
        jar = MozillaCookieJar(self.COOKIES_FILE_NAME)
        for cookie in client.cookies.jar:
            jar.set_cookie(cookie)
        jar.save(ignore_discard=True, ignore_expires=True)

    async def _is_valid(self, client: AsyncClient) -> bool:
        payload = {}
        resp = await client.post(self.TEST_URL, json=payload)
        if resp.status_code != 200:
            return False
        return True


def selenium_cookies_to_mozilla_cookie_jar(selenium_jar: list[dict]) -> CookieJar:
    jar = CookieJar()
    for cookie in selenium_jar:
        jar.set_cookie(
            create_cookie(
                name=cookie["name"],
                value=cookie["value"],
                expires=cookie.get("expiry"),
            )
        )
    return jar