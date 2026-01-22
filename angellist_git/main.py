from GPScraping.aws_config_profile.utils_aws_s3 import push_parquet_file_to_S3_bucket
from GPScraping.utils.utils_parquet import convert_json_to_parquet_file, convert_parquet_file_to_excel_file
from selenium.webdriver.chrome.options import Options
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import logging
import traceback
logger = logging.getLogger('main')
logger.setLevel(logging.DEBUG)
formats = logging.Formatter('{asctime} | {process} | {lineno} | {levelname} | {name} | {message}',
                            datefmt='%d-%m-%Y %H:%M:%S',
                           style="{")
file_handler = logging.FileHandler('main.log', mode='w')
file_handler.setFormatter(formats)
logger.addHandler(file_handler)
finalrecord = []

def login(url,userName,password,sleep_time=5):
    """
    This methond is used to login to the website and get the page source using selenium.
    Params:
            url    : website url
            userName : email address
            password : password
    Return: 
            page source
    """
    try:
        url=url
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        driver = webdriver.Chrome(chrome_options=options)
        driver.get(url)
        driver.maximize_window()
        driver.find_element("id", "email").send_keys(userName)
        time.sleep(sleep_time)
        driver.find_element("xpath",'//button[contains(@aria-label, "Sign in")]').click()
        time.sleep(sleep_time)
        driver.find_element("id", "password").send_keys(password)
        time.sleep(sleep_time)
        driver.find_element("xpath",'//button[contains(@aria-label, "Sign in")]').click()
        time.sleep(sleep_time)
        driver.find_element("xpath",'//a[contains(text(), "invest into Rolling Funds")]').click()
        time.sleep(sleep_time)
        p = driver.current_window_handle
        chwd = driver.window_handles
        for w in chwd:
            if(w!=p):
                driver.switch_to.window(w)
                break
        time.sleep(sleep_time)
        wait = WebDriverWait(driver, 50)
        element = wait.until(EC.element_to_be_clickable((By.XPATH, '//img[contains(@alt, "A Lamp City Fund")]')))
        driver.find_element("xpath",'//img[contains(@alt, "A Lamp City Fund")]').click()
        pagedata = []
        total_rolling = 1
        while total_rolling <= 80:
            time.sleep(sleep_time)
            page = driver.page_source
            time.sleep(sleep_time)
            soup = BeautifulSoup(page, 'html.parser')
            div_ = soup.find('div', {'class':'_1MOPSSsLFHpUSDioU-O3mt'})
            pagedata.append(div_)
            time.sleep(sleep_time)
            driver.find_element("xpath",'//div[contains(@class, "_3hXybsW_GaCx35t6XnNp8S _2beReyxdp5l7nhu_wVHCPa")]').click()
            time.sleep(sleep_time)
            total_rolling = total_rolling + 1
        return pagedata
    except Exception as  error:
       logger.debug(traceback.format_exc())

def company_data(soup):
    """
    This method is used to get the company details
    param:
            soup : page source
    Return: 
            company details
    """
    try:
        for data in soup:
            try:
                companyName=data.find('h1',{'class':'isrg1b0 _1q1e6zs3ma _1q1e6zs38k _1q1e6zshs _1q1e6zsiw _1q1e6zsxr _1q1e6zsz0 _1q1e6zs2wv'}).text
            except:
                companyName = ''
            try:
                shortDescription=data.find('h3',{'class':'isrg1b0 _1q1e6zs3me _1q1e6zs38k _1q1e6zshi _1q1e6zsiw _1q1e6zsxr _1q1e6zsyq _1q1e6zs2wv'}).text
            except:
                shortDescription=''
            try:
                div = data.find_all('span', {'class':'_30SAAMPIi9oWOglZ2j3szQ'})
                min_subscription = div[0].text
            except:
                min_subscription = ''
            try:
                total_investment_amt = div[1].text
            except:
                total_investment_amt = ''
            try:
                h2 = data.find_all('h2', {'class':'isrg1b0 _1q1e6zs3ma _1q1e6zs38k _1q1e6zshn _1q1e6zsiw _1q1e6zsxr _1q1e6zsyv _1q1e6zs2wv'})
                min_period = h2[2].text
            except:
                min_period = ''        
            try:
                h3 = data.find_all('h3', {'class': 'isrg1b0 _1q1e6zs3ma _1q1e6zs38k _1q1e6zshi _1q1e6zsiw _1q1e6zsxr _1q1e6zsyq _1q1e6zs2wv'})
                carry = h3[0].text
            except:
                carry = ''               
            try:
                mgmt_fee = h3[1].text
            except:
                mgmt_fee = ''
            try:
                admin_fee = h3[2].text
            except:
                admin_fee = ''
            record = { 'companyName':companyName,
                      'shortDescription':shortDescription,
                      'min_subscription':min_subscription,
                      'total_investment_amt': total_investment_amt,
                      'min_period': min_period,
                      'carry': carry,
                      'mgmt_fee': mgmt_fee,
                      'admin_fee': admin_fee
            } 
            finalrecord.append(record)        
    except Exception as  error:
       logger.debug(traceback.format_exc())

def main():
    """
    This method is used to call the necessary function
    """
    try:
        url = "https://venture.angellist.com/"
        userName=''
        password=''

        fileName = "angellistTwo"
        parquetfileName = 'angellistTwo.parquet'
        companyName =  "angellist"

        soup = login(url,userName,password)
        company_data(soup)
        convert_json_to_parquet_file(finalrecord,fileName)
        convert_parquet_file_to_excel_file(parquetfileName)
        push_parquet_file_to_S3_bucket(parquetfileName, companyName)
    except Exception as  error:
        logger.debug(traceback.format_exc())