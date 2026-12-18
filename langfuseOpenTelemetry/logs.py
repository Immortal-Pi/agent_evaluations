import logging
import sys 

logger=logging.getLogger("obervability")
logger.setLevel(logging.INFO)

handler=logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
logger.addHandler(handler)

def brew_coffee():
    logger.info("brew_coffee started")
    logger.warning('water is running low')
    logger.info("brew_coffee finished")

def make_toast():
    logger.info("make_toast started")
    logger.warning('toaster jammed!')
    logger.info("make_toast finished")

if __name__=="__main__":
    brew_coffee()
    make_toast()