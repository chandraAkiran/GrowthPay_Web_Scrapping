import requests
import logging
import traceback
LOG_FILENAME = 'error.log'
logging.basicConfig(filename=LOG_FILENAME, level=logging.DEBUG)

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
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Not_A Brand";v="99", "Google Chrome";v="109", "Chromium";v="109"',
            'sec-ch-ua-mobile': '?1',
            'sec-ch-ua-platform': '"Windows"',
            'x-api-key': 'partner_directory'
        }

        response = requests.request("GET", url, headers=headers, data=payload)
        return response.json()

    except Exception as  error:
        logging.info('Function Name:' , 'getUrlContent_adobe')
        logging.debug(traceback.format_exc())