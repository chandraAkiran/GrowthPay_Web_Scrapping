import logging
import traceback
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
formats = logging.Formatter('{asctime} | {process} | {lineno} | {levelname} | {name} | {message}',
                        datefmt='%d-%m-%Y %H:%M:%S',
                        style="{")
file_handler = logging.FileHandler(__name__+'.log', mode='w')
file_handler.setFormatter(formats)
logger.addHandler(file_handler)


def user_agent():
    """
        This method is used to return the user agent
    """
    try:
        return 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
    except:
        logger.debug(traceback.format_exc())