import requests
from bs4 import BeautifulSoup
import csv


def getUrlContent(url = "https://agmarknet.gov.in/SearchCmmMkt.aspx?Tx_Commodity=78&Tx_State=MH&Tx_District=14&Tx_Market=2495&DateFrom=01-%20Aug-2021&DateTo=10-Aug-2021&Fr_Date=01-Aug-2021&To_Date=10-Aug-%202021&Tx_Trend=0&Tx_CommodityHead=Tomato&Tx_StateHead=Maharashtra&Tx_DistrictHead=Pune&Tx_MarketHead=Pune(Khadiki)"):
    """ 
    Desc:   This methond send a HTTP request to the specified URL 
            and save the response from server in a response object called r 
            and  pulling data out of HTML using beautifulsoup
    Params:
            url :  URL of the webpage to scrape
    Return: 
            A string stripped of any HTML tags and metadata
    """
    try:
        r = requests.get(url)
        soup = BeautifulSoup(r.content, 'html.parser')
        return soup
    except Exception as e :
            print(e)

def findTableRow(soup, table = "table", class_ = "tableagmark_new"):
    
    """
    Desc:   This method used to find the all table of webpage
    Param:  
            soup: A string stripped of any HTML tags and metadata (from getUrlContent())
            table: tag of html and default value is table
            class_: class name of table and default value is tableagmark_new
    Return:
            All the rows in the table 
    """

    try :
        table = soup.find(table, {"class": class_})
        rows = table.findAll('tr')
        return rows
    except Exception as e :
        print(e)

def findHeaderText(rows):

    """
    Desc:   This method is used to get the fields of the table
    param:  
            rows: all the rows in the table (from findTableRow())
    Return: 
            Field name of the table
    """

    try:
        # strip the header from rows
        headers = rows[0]
        header_text = []
        # add the table header text to array
        for th in headers.findAll('th'):
            header_text.append(th.text)
        return header_text
    except Exception as e :
        print(e)

def findRowData(rows):
    """
    Desc:   This method is used to get the all rows from the 
    param:  
            rows: all the rows in the table (from findTableRow())
    Return: 
            Data of the table
    """
    try:
        # init row text array
        row_text_array = []
        # loop through rows and add row text to array
        for row in rows[1:]:
            row_text = []
            # loop through the elements
            for row_element in row.findAll(['th', 'td']):
                # append the array with the elements inner text\
                row_text.append(row_element.text.replace('\n', '').strip())
        
            # append the text array to the row text array
            row_text_array.append(row_text)
        return row_text_array
    except Exception as e :
        print(e)


def getDataInCSV(header_text, row_text_array):
    """
    Desc:   This method is used to write the csv file
    param:  
            header_text : fields of table (from findHeaderText())
            row_text_array : data of the table (from findRowData())
    Return: 
            Data in csv format
    """
    try:

        with open("Tomato Price in Pune.csv", "w") as f:
            wr = csv.writer(f)
            wr.writerow(header_text)
            for row_text_single in row_text_array:
                wr.writerow(row_text_single) 
    except Exception as e :
        print(e)

def main():
    """
    Desc:   This method is used to call the necessary methods for web scrape 
    """
    url = "https://agmarknet.gov.in/SearchCmmMkt.aspx?Tx_Commodity=78&Tx_State=MH&Tx_District=14&Tx_Market=2495&DateFrom=01-%20Aug-2021&DateTo=10-Aug-2021&Fr_Date=01-Aug-2021&To_Date=10-Aug-%202021&Tx_Trend=0&Tx_CommodityHead=Tomato&Tx_StateHead=Maharashtra&Tx_DistrictHead=Pune&Tx_MarketHead=Pune(Khadiki)"
    soup = getUrlContent(url)
    rows = findTableRow(soup)
    header_text = findHeaderText(rows)
    row_text_array = findRowData(rows)
    getDataInCSV(header_text, row_text_array)
    print("Successfully Done")

main()

