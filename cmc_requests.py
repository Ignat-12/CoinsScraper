from abc import ABC, abstractmethod
from os import getenv

from dotenv import load_dotenv
from requests import Session

load_dotenv()

class CmcRequest(ABC):
    @abstractmethod
    def send(self):
        pass

class CmcPortfoliosRequest(CmcRequest):
    def __init__(self):
        pass

class CmcRequestManager:
    def __init__(self):
        self.session = Session()
        self.session.cookies.update(getenv("CMC_COOKIES"))

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.session.close()