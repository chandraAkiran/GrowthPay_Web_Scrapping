from GPScraping.aws_config_profile.utils_aws_s3 import push_parquet_file_to_S3_bucket
from GPScraping.utils.utils_parquet import convert_json_to_parquet_file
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

def getPagination(url):
    """ 
        This methond used to get the pagination.
        Params:
                url : url of website
        Return: 
                list of page link
    """
    try:
        page_number = 0
        paginationlink = []
        url = url+'?page={}'
        paginationlink.append(url.format(page_number))
        while True:
            page_href = ''
            print(page_number)
            soup = getUrlResponse(url.format(page_number))
        
            for data in soup.find_all('div', class_='pagination'):
                for a in data.find_all('a'):
                    page_href = a.get('href') #for getting link
            
                find_index = page_href.find('=')
                page_number = page_href[find_index+1:]
                pageurl = 'https://betalist.com'+page_href
        
                print(pageurl)
             
            if pageurl not in paginationlink:
                paginationlink.append(pageurl)
            else:
                break
        return paginationlink
    except Exception as  error:
        logger.debug(traceback.format_exc())

def getCompanyLink(soup):
    """ 
        This methond used to get the list of companies.
        
        Return: 
                list of company
    """

    try : 

    # ----------------------------- geting companies url in each page----------------
        class_name = 'block min-w-[128px] rounded overflow-hidden relative aspect-[4/3] ring-1 ring-black/5 hover:ring-black/10 hover:after:block hover:after:absolute hover:after:inset-0 hover:after:bg-black/10'

        pro_url = []
        a_tag = soup.find_all('a', class_ = class_name)
        for p_url in a_tag:
            url = p_url['href']
            #print(url)
            url = 'https://betalist.com'+url
            pro_url.append(url)
            #print(pro_url)

def getCompanyRecord(soup):
    """ 
        This methond used to get details of given company.
        Params:
                
        Return: 
                company information
    """

    try:    

        featured = soup.find('a', class_ = 'hover:underline hover:text-gray-800').text.strip()
        featured = featured.replace('\n', ' ')

        services = soup.find('div', class_ = 'flex gap-2 flex-wrap').text.strip()   
        services = services.replace('\n', ', ')

        makers = []
        maker = soup.find_all('a', class_ = 'maker__name')
        for name in maker:
            makers.append(name.text)
        makers = ", ".join(makers) 

        website = soup.find('a', class_ = 'button2 button2--contrast')
        print(website['href'])


        record = {
    
            'companyName' : soup.find('h1', class_ = 'startup__summary__name').text,
            'website' : 0,
            'description' : soup.find('h2', class_ = 'startup__summary__pitch').text,
            'featured' : featured,
            'services' : services,
            'makers' : makers
        }
        print(record)


url = 'https://betalist.com/markets/blockchain'
#getUrlResponse(url)
getPagination(url)



'''
website = soup.find('a', class_ = 'button2 button2--contrast')
print(website['href'])



# ------------------------------------company details---------------------------



#getCompanyRecord(soup)

'''
#print(soup)
'''




print(ls)
'''

# for da in soup.find_all('div', class_ = 'startup__description text-lg max-w-xl mx-auto mt-10 px-4 [&_p:not(:first-child)]:mt-4 [&_strong]:font-bold'):
#     for a in da.find_all("a"):
#         print(a.get('href'))
#         print(a.text)
'''
div = soup.find('div', class_ = 'startup__description text-lg max-w-xl mx-auto mt-10 px-4 [&_p:not(:first-child)]:mt-4 [&_strong]:font-bold')
a_tag = div.find("a").text
a_tag = a_tag.replace("app.", "")

print(a_tag)'''