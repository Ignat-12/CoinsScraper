import time
from os import getenv

from dotenv import load_dotenv
from http.cookiejar import CookieJar, MozillaCookieJar
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from requests.cookies import RequestsCookieJar

load_dotenv()


class CmcAuthCookiesManager:
    LOGIN_URL = "https://coinmarketcap.com"
    COOKIES_FILE_NAME = "cookies.txt"

    CSS_SELECTOR_BUTTON_MENU = "use[href='#menu-icon']"
    CSS_SELECTOR_BUTTON_LOG_IN_MODAL = "button[data-btnname='Log In']"
    CSS_SELECTOR_INPUT_EMAIL = "input[data-test='email-input']"
    CSS_SELECTOR_INPUT_PASSWORD = "input[data-test='password-input']"
    CSS_SELECTOR_BUTTON_LOG_IN_SUBMIT = "button[data-test='login-btn']"

    EMAIL = getenv("CMC_EMAIL")
    PASSWORD = getenv("CMC_PASSWORD")

    def __init__(self):
        self._cookies = RequestsCookieJar()
        self._cookies.update(self._load())

    @property
    def cookies(self)->CookieJar:
        if self._is_auth_token_expired():
            self._cookies = self._load_from_cmc()
        return self._cookies

    def _load(self)->CookieJar:
        jar = MozillaCookieJar(self.COOKIES_FILE_NAME)
        try:
            jar.load()
        except FileNotFoundError:
            jar = self._load_from_cmc()
            self._save_to_file(jar)
        return jar

    def _save_to_file(self, jar: CookieJar):
        file_jar = MozillaCookieJar(self.COOKIES_FILE_NAME)
        for cookie in jar:
            file_jar.set_cookie(cookie)
        file_jar.save(ignore_discard=True, ignore_expires=True)

    def _load_from_cmc(self) -> CookieJar:
        with webdriver.Chrome(service=Service(ChromeDriverManager().install())) as driver:
            driver.set_window_size(500,700)
            driver.get(self.LOGIN_URL)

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
            if self.EMAIL and self.PASSWORD:
                driver.find_element(By.CSS_SELECTOR, self.CSS_SELECTOR_INPUT_EMAIL).send_keys(self.EMAIL)
                driver.find_element(By.CSS_SELECTOR, self.CSS_SELECTOR_INPUT_PASSWORD).send_keys(self.PASSWORD)
                driver.find_element(By.CSS_SELECTOR, self.CSS_SELECTOR_BUTTON_LOG_IN_SUBMIT).click()

            # wait for auth cookie
            WebDriverWait(driver, 100).until(
                lambda d: d.get_cookie("Authorization") is not None
            )

            jar = RequestsCookieJar()
            for cookie in driver.get_cookies():
                jar.set(name=cookie["name"], value=cookie["value"], expires=cookie.get("expiry"))

        return jar

    def _is_auth_token_expired(self) -> bool:
        expired = False
        for cookie in self._cookies:
            if cookie.name == "Authorization" and cookie.is_expired():
                expired = True
        return expired
