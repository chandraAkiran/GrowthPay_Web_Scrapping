from GPScraping.aws_config_profile.utils_aws_s3 import push_parquet_file_to_S3_bucket
from GPScraping.utils.utils_parquet import convert_json_to_parquet_file, convert_parquet_file_to_excel_file
from utils import user_agent
import math
import requests
from bs4 import BeautifulSoup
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

def getUrlContent(url):
    """ 
        This methond connect with url to get the response.
        Params:
                currentpage : current page number
                company : name of the company
        Return: 
                response of url
    """
    try:
        payload={}
        headers = {
            'authority': 'clutch.co',
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'accept-language': 'en-US,en;q=0.9',
            'cache-control': 'max-age=0',
            'cookie': 'shortlist_prompts=true; ln_or=eyIyMTU0NjAyIjoiZCJ9; _gcl_au=1.1.1549372428.1675931583; _gid=GA1.2.109074092.1675931584; FPLC=MnOK2TW2LBKo1ce5vFEiVNgNluEgRvrnaDOEpnh54%2Ba9eW0nF%2F9ibFLoI%2FNBZnMrdG%2BWReswmg1i%2FUoK50sHge9YdXViqkpl6dTAWNKaodBg1P%2FICSod%2B%2BqMjT574Q%3D%3D; FPID=FPID2.2.3bqlGsnRUmDAK2tkI0RzQ0vI8WKYaSBq6eT%2FTsVl5iU%3D.1675931583; hubspotutk=11f4a33f9b58c6f376059963cf8a27df; __hssrc=1; CookieConsent={stamp:%27Tglajn4MDCkP1d8+TKYxVeBHWiQtzw37xqRQDRh1uFeGhTIp3fPwqQ==%27%2Cnecessary:true%2Cpreferences:true%2Cstatistics:true%2Cmarketing:true%2Cmethod:%27explicit%27%2Cver:1%2Cutc:1675931610988%2Cregion:%27in%27}; __hstc=238368351.11f4a33f9b58c6f376059963cf8a27df.1675931584081.1675931584082.1675933778568.2; _hjSessionUser_197386=eyJpZCI6IjRmZGU2YTZmLWY3ZTctNWIxZS1hM2Y2LWI1ZTI4ZmE3M2JlNyIsImNyZWF0ZWQiOjE2NzU5MzcyMzkzMDEsImV4aXN0aW5nIjpmYWxzZX0=; _hjFirstSeen=1; _hjSession_197386=eyJpZCI6ImY4ODg4MDFlLTFmMGQtNDRiMS05Yzk0LTNiNTQ1YzljYzRiNCIsImNyZWF0ZWQiOjE2NzU5MzcyMzk1NDksImluU2FtcGxlIjp0cnVlfQ==; _hjAbsoluteSessionInProgress=0; clutchsso=krspaymaij3g4od5nrcjgrdwgmc82loh; _hp2_id.1079324124=%7B%22userId%22%3A%228253902940911176%22%2C%22pageviewId%22%3A%228866215129975334%22%2C%22sessionId%22%3A%226771249830077688%22%2C%22identity%22%3A%221330626%22%2C%22trackerVersion%22%3A%224.0%22%2C%22identityField%22%3Anull%2C%22isIdentified%22%3A1%7D; _hp2_ses_props.1079324124=%7B%22ts%22%3A1675937302514%2C%22d%22%3A%22account.clutch.co%22%2C%22h%22%3A%22%2Fsession%2F%22%7D; _ga=GA1.2.286326801.1675931583; __cf_bm=VS4ufogWFL6qsnNitROBS35cHT48hGHuPs680pchFfQ-1675937534-0-ASkBa9XtJBCUv8JajtHaKaI1+3CIcrjvqKxJ8LwlOxdtNIlrgN1j+CQc0Z0dPKn/zxD0OHK5MXa/hDwNmbTLPh6V/B9yNrR2fkwuaRIoGF2ajqR7FfJ+ijvZBxVEVOADN6QYtnnMtoxRKtJOiIE71n+tpOIAknHyabRAvgBMVCr5rK3rgEXjV0ma3n5iNXTF9g==; __hssc=238368351.7.1675933778568; _ga_D0WFGX8X3V=GS1.1.1675931583.1.1.1675937535.32.0.0; PPCsrf=a86fb7326efac689877cbdaaa2d38480; PPLang=English; Ubdc+j3wh3aRVFBK7V3n4S3QffUH4IdHT-7WtJSYiTOpQgLO=v1SNIFgwSDzeH',
            'referer': 'https://growthpaay.bitrix24.com/',
            'sec-ch-ua': '"Not_A Brand";v="99", "Google Chrome";v="109", "Chromium";v="109"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'cross-site',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
            'user-agent': user_agent()
        }

        response = requests.request("GET", url, headers=headers, data=payload)
        soup=BeautifulSoup(response.text,'html.parser') 
        return soup
    except Exception as  error:
        logger.debug(traceback.format_exc())

def getdetails(soup): 
    """ 
        This methond used to get details of given company.
        Params:
                soup : url content
        Return: 
                company information
    """
    try:
        div_class = soup.find_all('div', 'col-sm-12')
        for tag in div_class:
            cn = tag.find('div', 'col-sm-10')
            try:
                companyName = cn.find('h3').text
            except:
                companyName = ''
            try:
                website = tag.find('a', 'locator-parter-site').text
                index_web = website.find('/', 9)
                if index_web == -1:
                    website = website
                else:
                    website = website[:index_web]
            except:
                website = ''
            try:
                info = tag.find('p', 'locator-partner-info').text.strip('\r\n')
                info = info.strip()
                index_find = info.find('Phone')
                index_find_web = info.find('http')
            except:
                info = ''
            try:
                contactInformation = info[:index_find]
                contactInformation = contactInformation.strip()
            except:
                contactInformation = ''
            try:
                phoneNumber = info[index_find:index_find_web-1]
            except:
                phoneNumber = ''           
            try:
                businessModel = []
                i=tag.find('div',{'class':'panel panel-default'})
                row=i.find_all('div',{'class':'panel-body locator-panel-styles'})
                if len(row) ==2:
                    col=row[1]
                    for ul in col.find_all('ul',{'class':'locator-partner-info list-unstyled'}):
                        for li in ul.find_all('li'):
                            businessModel.append(li.text)
                    businessModel = "".join(businessModel).strip()
                    businessModel = businessModel.replace('\xa0', ', ')
            except:
                businessModel = ''
            try:
                services = []
                div_services = tag.find('div', 'services-box')
                for li in div_services.find_all('li'):
                    services.append(li.text)
                services = "".join(services).strip()
                services = services.replace('\xa0', ', ')
            except:
                services = ""
            try:
                partnerType = tag.find('div', 'col-sm-2 partner-type').text.strip()
                partnerType = partnerType.replace('\n\n', ' ')
            except:
                partnerType = ''
            record = {
                'companyName': companyName,
                'website' : website,
                'contactInformation' : contactInformation,
                'phoneNumber' : phoneNumber,
                'businessModel' : businessModel,
                'services' : services, 
                'partnerType': partnerType
            }
            if record['companyName'] != '':
                final_record.append(record)                
    except Exception as  error:
        logger.debug(traceback.format_exc())

def getPagination(url):
    """ 
        This methond used to pagination.
        Params:
                soup : url
    """
    try:
        country = []
        for link in url:
            soup = getUrlContent(link)
            div_class = soup.find('select', 'form-control region-control')
            get_country = div_class.find_all('option')
            for select_country in get_country:
                select_country = select_country.text.strip().replace(" ", "+")
                select_country = select_country.replace(',', '%2C')
                if select_country != 'Select+Country':
                    country_link = 'https://partnerportal.fortinet.com/directory/search?l='+select_country
                    country.append(country_link)
        for page in country:
            soup = getUrlContent(page)  
            page_n = soup.find('p', 'results-total')
            while page_n==None:
                soup = getUrlContent(page)          
                page_n = soup.find('p', 'results-total')
            if page_n != None:
                page_n=page_n.text
                index_of = page_n.find('of')
                index_Partners = page_n.find('Partners')
                index_symbol = page_n.find('-')
                page_end = page_n[index_of+2:index_Partners].strip()
                page_data = page_n[index_symbol+1:index_of].strip()
                page_data = page_data[-1]
                total_page = math.ceil(int(page_end)/int(page_data))
                getdetails(soup)
                for page_digit in range(1, total_page+1):
                    url = page+'&p='+str(page_digit)
                    soup = getUrlContent(url)
                    div_class = soup.find_all('div', 'col-sm-12')
                    if len(div_class)<=4:
                        for i in range(1,6):                            
                            if len(div_class)<=4:
                                soup = getUrlContent(url)                        
                    getdetails(soup)      
    except Exception as  error:
        logger.debug(traceback.format_exc())

def main():
    """ 
        This methond used to call the necessary function.     
    """
    try:
        url = ["https://partnerportal.fortinet.com/directory/search?l=Asia+Pacific%2C+Japan%2C+Australia%2C+and+New+Zealand",
               "https://partnerportal.fortinet.com/directory/search?l=EMEA+(Europe%2C+Middle+East%2C+and+Africa)",
               "https://partnerportal.fortinet.com/directory/search?l=North+America"
            ]  
        fileName = "fortinetOne"
        parquetfileName = 'fortinetOne.parquet'
        companyName =  "fortinet" 
        getPagination(url)     
        convert_json_to_parquet_file(final_record, fileName)
        convert_parquet_file_to_excel_file(parquetfileName)
        push_parquet_file_to_S3_bucket(parquetfileName, companyName)
    except Exception as  error:
        logger.debug(traceback.format_exc())
