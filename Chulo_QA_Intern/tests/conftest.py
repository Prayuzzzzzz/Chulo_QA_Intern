import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager


@pytest.fixture()
def base_url() -> str:
    return os.environ.get("BASE_URL", "https://chulo-solutions.github.io/qa-internship/")


@pytest.fixture()
def driver():
    options = webdriver.ChromeOptions()
   
    options.add_argument("--window-size=1280,900")

    service = ChromeService(ChromeDriverManager().install())
    d = webdriver.Chrome(service=service, options=options)
    d.implicitly_wait(1)
    yield d
    d.quit()
