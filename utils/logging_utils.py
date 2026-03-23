"""
Logging utilities
"""

import logging
import sys


def setup_logger(name, level=logging.DEBUG):
    """Setup logger cohérent pour tous les modules"""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Format cohérent
    formatter = logging.Formatter(
        '[%(levelname)s] %(name)s: %(message)s'
    )
    
    # Handler console
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger
