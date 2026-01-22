from GPScraping.aws_config_profile.utils_aws_s3 import push_parquet_file_to_S3_bucket
from GPScraping.utils.utils_parquet import convert_json_to_parquet_file
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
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
def getUrlSourcePage(url, sleep_time = 50):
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
        driver.quit()
        soup = BeautifulSoup(page, 'html.parser')
        return soup

    except Exception as  error:
        logger.debug(traceback.format_exc())

def getCompanyDetails(company_list, region= ""):
    """ 
        This methond used to retrive the company details availble on webpage
        Params:
            company_list: list of link of companies
            region = region
        Return: 
            Data of companies
    """
    try:
        record = {}
        for company_url in company_list:
            url = 'https://startuptracker.io'+company_url
         
            #if url not in ['https://startuptracker.io/startups/gigers', 'https://startuptracker.io/startups/crypto-tron', 'https://startuptracker.io/startups/protection-evolved']:

            soup = getUrlSourcePage(url, 10)
                
            companyName = soup.find('h1', class_ = '_1vj0t0j')

            if companyName == None:
                print(url)
            else:
                companyName = soup.find('h1', class_ = '_1vj0t0j').text.strip()
                description = soup.find('h2', class_ = '_qgzmqh').text.strip()
                p1= []
                p2= []
                for div in soup.find_all('p', class_ = '_mm5zvh'):
                    p1.append(div.text)
                for div in soup.find_all('p', class_ = '_1jivuxq'):
                    p2.append(div.text)
                foundingDate = p1[0] + " " + p2[0]
                location = p1[1]+ " " +p2[1]
                teamSize = p1[2]
                productStage = p1[3] +" "+p2[3]
                revenueStatus = p1[4] +" "+ p2[4]
                amountRaised = p1[5] + " " + p2[5]
                
                market = []
                for span in soup.findAll('span', attrs = {'class' : [ '_16gr0n0l','_14jrgnk8']}):
                    market.append(span.text)
                market = ", ".join(market)
                    
                products = []
                for span in soup.findAll('span', attrs = {'class' : [ '_c4ithgh']}):
                    products.append(span.text)
                products = ", ".join(products)
                
                founders = []
                for div in soup.findAll('div', attrs = {'class' : [ '_1gebkr1']}):
                    founders.append(div.text)
                founders = ", ".join(founders)

                revenue = []
                for span in soup.findAll('span', attrs = {'class' : [ '_11tz2hsj']}):
                    revenue.append(span.text)
                revenue = ", ".join(revenue)

                websiteLink = soup.find('div', class_ = '_e4x16a').a['href']
                result = websiteLink.find('?')
                companyWebsite = websiteLink[:result]
                
                record = {      'companyName': companyName, 
                                'website' : companyWebsite, 
                                'description' : description, 
                                'foundingDate' : foundingDate, 
                                'location' : location,
                                'teamSize' : teamSize, 
                                'productStage': productStage, 
                                'revenueStatus' : revenueStatus, 
                                'amountRaised': amountRaised, 
                                'markets' : market, 
                                'products' : products, 
                                'founders' : founders, 
                                'revenue' : revenue,
                                'region' : region}

                final_record.append(record)
                print(len(final_record))
        
    except Exception as  error:
        logger.debug(traceback.format_exc())

def getListOfCompany(soup):
    """
        This methond used to get link of companies
        Params:
            soup : beautifulsoup object
        Return: 
            Link of companies
    """
    try:
        company_list = []
        for tag in soup.find_all(href=True):
            a = tag['href']
            if '/startups' in a:
                company_list.append(a)
                                
        return company_list

    except Exception as  error:
        logger.debug(traceback.format_exc())

def getPagesLink():

    """ 
        This methond used to get the link of all pages available on website
        Return: 
            All pages link and company data.
    """
    try:
        region = 'AS'
        last_page = 0
        url = f'https://startuptracker.io/discover?filters%5B0%5D%5Bcr%5D%5Bo%5D=inc&filters%5B0%5D%5Bcr%5D%5Bq%5D={region}&page=0'
             
        soup = getUrlSourcePage(url)
            
        for pg in soup.findAll('span', attrs = {'class' : [ '_a66nj2w','_mnrv8n']}):
            last_page = int(pg.text)
                
        for page_no in range(0, last_page):
            url = f"https://startuptracker.io/discover?filters%5B0%5D%5Bcr%5D%5Bo%5D=inc&filters%5B0%5D%5Bcr%5D%5Bq%5D={region}&page={page_no}"
                
            soup = getUrlSourcePage(url) 
            a = getListOfCompany(soup)
            getCompanyDetails(a, region)

    except Exception as  error:
        logger.debug(traceback.format_exc())

def main():
    """ 
        This methond used to call the necessary function to get data
    """
    try:
            getPagesLink()
            convert_json_to_parquet_file(final_record, 'startupTrackerOne')
            push_parquet_file_to_S3_bucket('startupTrackerOne.parquet', 'startupTracker')

    except Exception as  error:
        logger.debug(traceback.format_exc())
main()