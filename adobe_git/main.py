from GPScraping.aws_config_profile.utils_aws_s3 import push_parquet_file_to_S3_bucket
from GPScraping.utils.utils_parquet import convert_json_to_parquet_file
from utils import user_agent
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

def getUrlContent_adobe(currentpage = 0, company = '' ):
    """ 
        This methond connect with url to get the response.
        Params:
                currentpage : current page number
                company : name of the company
        Return: 
                response of url
    """
    try:
        if company == '':
            if currentpage == 0:
                url = "https://partner-directory.adobe.io/v1/spp/listings"
            else:
                url = "https://partner-directory.adobe.io/v1/spp/listings?page="+str(currentpage)

        else:
            url = "https://partner-directory.adobe.io/v1/spp/listing/"+company

        payload={}
        headers = {
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Connection': 'keep-alive',
            'Origin': 'https://solutionpartners.adobe.com',
            'Referer': 'https://solutionpartners.adobe.com/',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'cross-site',
            'User-Agent':  user_agent(),
            'sec-ch-ua': '"Not_A Brand";v="99", "Google Chrome";v="109", "Chromium";v="109"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'x-api-key': 'partner_directory'
        }

        response = requests.request("GET", url, headers=headers, data=payload)
        return response.json()

    except Exception as  error:
        logger.debug(traceback.format_exc())

def getCompanyName():
    """ 
        This methond used to get the list of companies.
        param:
                company : name of the company
        Return: 
                list of company
    """
    try:
        getTotalPage = getUrlContent_adobe()
        Total_page = getTotalPage['totalPages']
        id_list = []
        for currentpage in range(0, Total_page+1):
            data = getUrlContent_adobe(currentpage)
            for listings in data['listings']:
                id_list.append(listings['id'])

        id_list = [w.replace('%28',  '(') for w in id_list]
        id_list = [w.replace('%29',  ')') for w in id_list]
        id_list = [x.lower() for x in id_list]
        return id_list

    except Exception as  error:
        logger.debug(traceback.format_exc())

def getCompanyDetails(companylist):
    """ 
        This methond used to get details of given company.
        Params:
                companylist : list of companies
        Return: 
                company information
    """
    try:
        record = []
        notfound_ls = []
        for company in companylist:
            datajson = getUrlContent_adobe(company=company)
            #notfound_ls = ['match+%7c+marketing+%2b+tech']
            if 'error' not in datajson.keys():    

                expertise_ls = []

                for expertise in datajson['expertise']:
                    expertise_ls.append(expertise['name'])
                expertise_ls = ", ".join(expertise_ls)

                industries_ls = []

                for industries in datajson['industries']:
                    industries_ls.append(industries)
                industries_ls = ", ".join(industries_ls)

                services_ls = []

                for services in datajson['services']:
                    services_ls.append(services['name'])
                services_ls = ", ".join(services_ls)

                addresses_ls = []
                for addresses in datajson['addresses']:
                    addresses_ls.append(addresses['name'])
                addresses_ls = ", ".join(addresses_ls)

                website = datajson['companyInfo']['website']
                         
                index = website.find('/', 8)
                if index != -1:
                    website = website[:index]
                else: 
                    website = website
       
                record_dict = { 
                    'companyName' : datajson['companyInfo']['name'],
                    'website' : website,
                    'shortDescription' : datajson['companyInfo']['shortDescription'],
                    'level' : datajson['companyInfo']['level'],
                    'credentials' : datajson['companyInfo']['certifications'],
                    'specializations' : datajson['companyInfo']['specializations'],
                    'expertise' : expertise_ls,
                    'industriesServed' : industries_ls,
                    'servicesOffered' : services_ls,
                    'phone' : datajson['companyInfo']['phone'],
                    'headquarter' : datajson['companyInfo']['location'],
                    'otherLocations' : addresses_ls     
                }

                record.append(record_dict)
            else: 
                notfound_ls.append(company)
        return record
    
    except Exception as  error:
        logger.debug(traceback.format_exc())

def main():
    """ 
        This methond used to call the necessary function.     
    """
    try:
        company_list = getCompanyName()      
        record = getCompanyDetails(company_list)
        convert_json_to_parquet_file(record, 'adobeOne')
        push_parquet_file_to_S3_bucket('adobeOne.parquet', 'adobe')      
    
    except Exception as  error:
        logger.debug(traceback.format_exc())