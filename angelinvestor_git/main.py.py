from GPScraping.aws_config_profile.utils_aws_s3 import push_parquet_file_to_S3_bucket
from GPScraping.utils.utils_parquet import convert_json_to_parquet_file, convert_parquet_file_to_excel_file
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import re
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

final_record = []
company_ls = []

def page_response(url):
    """
        This method used to get the response of given url
        param:
            url: company url 
    """
    try:
        import requests
        res = requests.get(url)
        soup = BeautifulSoup(res.content, 'html.parser')
        return soup
    except Exception as  error:
        logger.debug(traceback.format_exc())

def get_links_of_company(url, sleep_time = 3):
    """
        This method used to get the companies link to scrape
        param:
            url : website
            sleep_time : waiting time for driver and default is 3
    """
    try:
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        driver = webdriver.Chrome(chrome_options=options)
        driver.get(url)
        driver.maximize_window()
        time.sleep(sleep_time)
        while True:
            sleep_time = 3
            page = driver.page_source
            soup = BeautifulSoup(page, 'html.parser')
            try:
                class_ = "bg-transparent py-2 px-3 text-gray-400 border border-gray-400 hover:border-blue-500 hover:text-blue-500 hover:bg-blue-200 text-sm rounded-md whitespace-nowrap"
                div = soup.find_all('a', {'class': [class_, 'btn btn-default'] })
            except: 
                div = []
            for a_tag in div:
                if div == []:
                    break
                add = 'https://www.angelinvestmentnetwork.co.uk'
                link = add + a_tag['href']
                company_ls.append(link)
            element = driver.find_element('xpath', "//button[contains(text(),'»')]")    
            driver.execute_script("arguments[0].scrollIntoView(true);", element)
            element.click()
            time.sleep(sleep_time)
            try:
                WebDriverWait(driver, 3).until(EC.visibility_of_element_located(('xpath', "//button[contains(text(),'»»')]")))
            except:
                driver.quit()
                break
            try:
                driver.execute_script("window.scrollTo(0, 220)")
            except:
                driver.quit()
                break
            p = driver.current_window_handle
            chwd = driver.window_handles
            for w in chwd:
                if(w!=p):
                    driver.switch_to.window(w)
                    break
                else:
                    break
    except Exception as  error:
        logger.debug(traceback.format_exc())

def get_company_record(company_ls):
    """
        This method used to scrape the data of company
        param: 
            company_ls = list of companies url
    """
    try:
        #for url in company_ls:
        soup = page_response(company_ls)
        try:
            ownerName = soup.find('h2', {'class': ['text-white mb-2 font-normal', 'title-mr-40']}).text.strip()
        except:
            ownerName = ''
        try:
            address = soup.find('p', {'class': ['inline-block pl-2 text-white text-shadow', 'location']}).text.strip()
            address = re.sub(' +', ' ', address)
        except:
            address = ''
        try:
            areaOfExpertise = soup.find('div', {'id': 'expertise'})
            areaOfExpertise = areaOfExpertise.find('p').text.strip()
        except:
            areaOfExpertise = ''
        try:
            regex = re.compile('col-lg-8 col-md-8 col-sm-5 col-xs-12.*')
            criteria = soup.find_all('div', {'class': ['lg:w-3/4 md:w-full', regex]})
            investmentRange = criteria[0].text.strip().replace('\n', ' ')
            investmentRange = re.sub(' +', ' ', investmentRange)
        except:
            investmentRange = ''
        try:
            stages = criteria[1].text.strip()
            stages = re.sub(' +', ' ', stages)
        except:
            stages = ''
        try:
            industries = criteria[2].text.strip()
            industries = re.sub(' +', ' ', industries)
        except:
            industries = ''
        try:
            location = criteria[3].text.strip()
            location = re.sub(' +', ' ', location)
        except:
            location = ''
        try:
            countries= criteria[4].text.strip()
            countries = re.sub(' +', ' ', countries)
        except:
            countries = ''
        try:
            profile = soup.find_all('p', {'class': 'font-bold text-right'})
            if profile == []:
                minimumInvestment = soup.find('div', {'id': 'js-min-investment'}).find('strong').text.strip()
            else:
                minimumInvestment = profile[0].text.strip()
        except:
            minimumInvestment = ''
        try:
            if profile == []:
                maximumInvestment = soup.find('div', {'id':'js-max-investment'}).find('strong').text.strip()
            else:
                maximumInvestment = profile[1].text.strip()
        except:
            maximumInvestment = ''
        try:
            if profile == []:
                inType = soup.find('div', {'id':'js-investor-type'}).find('strong')
                investorType = inType.text.strip()
            else:
                investorType = profile[2].text.strip()
        except:
            investorType = ''
        try:
            if profile == []:
                regidate = inType.find_next('td')
                regidate = regidate.find_next('td')
                registrationDate = regidate.text.strip()
            else:
                registrationDate = profile[3].text.strip()
        except:
            registrationDate = ''
        try:
            if profile == []:
                nw = regidate.find_next('td')
                nw = nw.find_next('td')
                network = nw.text.strip()
            else:
                network = profile[4].text.strip()
        except:
            network = ''
        try:
            keywords = soup.find('span', {'class': 'border-solid border-2 border-gray-200 px-3 py-0.5 mr-1 mb-1'}).text.strip()
            keywords = re.sub(' +', ' ', keywords)
        except:
            keywords = ''
        record = {
            'ownerName': ownerName,
            'address': address,
            'areaOfExpertise': areaOfExpertise,
            'investmentRange': investmentRange,
            'stages' : stages,
            'industries ' : industries,
            'location' : location,
            'countries' : countries,
            'minimumInvestment' : minimumInvestment,
            'maximumInvestment' : maximumInvestment,
            'investorType' : investorType,
            'registrationDate' : registrationDate,
            'network': network,
            'keywords': keywords
        }
        final_record.append(record)
    except Exception as  error:
        logger.debug(traceback.format_exc())

def main():
    """ 
        This methond used to call the necessary function.     
    """
    try:
        url = 'https://www.angelinvestmentnetwork.co.uk/find-investors/'
        fileName = "angelInvestmentNetworkOne"
        parquetfileName = 'angelInvestmentNetworkOne.parquet'
        companyName =  "angelInvestmentNetwork" 

        get_links_of_company(url)
        get_company_record(company_ls)
        convert_json_to_parquet_file(final_record, fileName)
        convert_parquet_file_to_excel_file(parquetfileName)
        push_parquet_file_to_S3_bucket(parquetfileName, companyName)
    except Exception as  error:
        logger.debug(traceback.format_exc())

parquetfileName = 'angelInvestmentNetworkOne.parquet'
companyName =  "angelInvestmentNetwork" 

push_parquet_file_to_S3_bucket(parquetfileName, companyName)