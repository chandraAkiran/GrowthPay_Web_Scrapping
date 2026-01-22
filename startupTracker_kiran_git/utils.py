import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import logging
import traceback
LOG_FILENAME = 'error.log'
logging.basicConfig(filename=LOG_FILENAME, level=logging.DEBUG)

def getUrlSourcePage(url, sleep_time = 30):
    """ 
        This methond connect with driver to send a HTTP request of specified URL 
        and save the response from server in a response object
        and  pulling data out of HTML using beautifulsoup
        Params:
                url :  URL of the webpage to scrape
                sleep_time : time in seconds
        Return: 
                A string stripped of any HTML tags and metadata
    """
    try:
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        driver = webdriver.Chrome(chrome_options=options)
        driver.get(url)
        time.sleep(sleep_time)
        page = driver.page_source
        print(page)
        driver.quit()
        soup = BeautifulSoup(page, 'html.parser')
        return soup

    except Exception as  error:
        logging.info('Function name :', 'getUrlSourcePage')
        logging.debug(traceback.format_exc())