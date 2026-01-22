from GPScraping.aws_config_profile.utils_aws_s3 import push_parquet_file_to_S3_bucket
from GPScraping.utils.utils_parquet import convert_json_to_parquet_file, convert_parquet_file_to_excel_file
from bs4 import BeautifulSoup
import requests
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
companies_url = []
paginationlist = []

def getUrlResponse(url):
    """ 
        This methond connect with url to get the response.
        Params:
                url : url of website
        Return: 
                response of url
    """
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.content, 'html.parser')
        return soup
    
    except Exception as  error:
        logger.debug(traceback.format_exc())

def getPagination(url_list):
    """ 
        This methond used to get the pagination.
        Params:
                url : list of url
        Return: 
                list of page link
    """
    try:

        for url in url_list:
            page_number = 0
            url = url+'?page={}'
            paginationlist.append(url.format(page_number))
            while True:
                page_href = ''
                soup = getUrlResponse(url.format(page_number))
        
                for data in soup.find_all('div', class_='pagination'):
                    for a in data.find_all('a'):
                        page_href = a.get('href') #for getting link
            
                    find_index = page_href.find('=')
                    page_number = page_href[find_index+1:]
                    pageurl = 'https://betalist.com'+page_href                            
                if pageurl not in paginationlist:
                    paginationlist.append(pageurl)
                else:
                    break
    except Exception as  error:
        logger.debug(traceback.format_exc())

def getCompanyLink(paginationlist):
    """ 
        This methond used to get the list of companies.
        param:
       
        Return: 
                list of company
    """
    try : 
        for url in paginationlist:
            
            soup = getUrlResponse(url)
            class_name = 'block min-w-[128px] rounded overflow-hidden relative aspect-[4/3] ring-1 ring-black/5 hover:ring-black/10 hover:after:block hover:after:absolute hover:after:inset-0 hover:after:bg-black/10'
            a_tag = soup.find_all('a', class_ = class_name)
            for p_url in a_tag:
                url = p_url['href']
                url = 'https://betalist.com'+url
                companies_url.append(url)
                
    except Exception as  error:
        logger.debug(traceback.format_exc())

def getWebsite(soup):
    """ 
        This methond used to get the original website of company
        param:
            soup : response of url
        Return: 
                company website
    """
    try :

        web = soup.find('a', {'class' : 'button2 button2--contrast'})
        sub_url = 'https://betalist.com'+web['href']
        try:
            web_url = requests.request("GET", sub_url)
            web_url = web_url.url
        except:
            web_url = ''                
            
        find_index = web_url.find('?')
        web_url = web_url[:find_index]

        return web_url
    
    except Exception as  error:
        logger.debug(traceback.format_exc())

def getCompanyRecord(companyList):
    """ 
        This methond used to get details of given company.
        Params:
                companyList : list of company url
        Return: 
                companies information
    """

    try:  
        companyList = set(companyList)  
        for url in companyList:
            
            soup = getUrlResponse(url)
                     
            try:
                featured = soup.find('a', class_ = 'hover:underline hover:text-gray-800').text.strip()
                featured = featured.replace('\n', ' ')
            except:
                featured = ''
            
            try:
                services = soup.find('div', class_ = 'flex gap-2 flex-wrap').text.strip()   
                services = services.replace('\n', ', ')
            except:
                services = ''

            try:
                makers = []
                maker = soup.find_all('a', class_ = 'maker__name')
                for name in maker:
                    makers.append(name.text)
                makers = ", ".join(makers) 
            except:
                makers = ''

            website = getWebsite(soup)

            try:
                location = soup.find('div', class_ = 'gap-0').text
            except:
                location = ''
            
            try:
                companyName = soup.find('h1', class_ = 'startup__summary__name').text
            except:
                companyName = ''

            try:
                des = soup.find('h2', class_ = 'startup__summary__pitch').text
            except:
                des = ''
            
            record = {
    
                'companyName' : companyName,
                'website' : website,
                'description' : des,
                'location' : location,
                'featured' : featured,
                'services' : services,
                'makers' : makers
            }
            
            final_record.append(record)
            print("--------------------------", len(final_record))
            
    except Exception as  error:
        logger.debug(traceback.format_exc())

def links():
    """
        This method contains all the required link to scrape
    """

    try:
        requirement_list = [' https://betalist.com/markets/internet-marketing',
            'https://betalist.com/markets/mobile',
            'https://betalist.com/markets/education',
            'https://betalist.com/markets/e-commerce',
            'https://betalist.com/markets/artificial-intelligence',
            'https://betalist.com/markets/analytics',
            'https://betalist.com/markets/blockchain',
            'https://betalist.com/markets/nocode',
            'https://betalist.com/markets/cryptocurrencies',
            'https://betalist.com/markets/finance-technology',
            'https://betalist.com/markets/finance',
            'https://betalist.com/markets/machine-learning',
            'https://betalist.com/markets/design' 
        ]
        return requirement_list

    except Exception as  error:
        logger.debug(traceback.format_exc())

def main():
    """ 
        This method used to call necessary function
    """
    fileName = "betaListTwo"
    parquetfileName = 'betaListTwo.parquet'
    companyName =  "betaList"
    link_list = links()
    getPagination(link_list)
    getCompanyLink(paginationlist)
  
    getCompanyRecord(companies_url)
    convert_json_to_parquet_file(final_record, fileName)
    convert_parquet_file_to_excel_file(parquetfileName)
    #push_parquet_file_to_S3_bucket(parquetfileName, companyName)

    print(len(final_record))
      
main()