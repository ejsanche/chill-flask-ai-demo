import random
from app.config import config, get_logger

logger = get_logger(__name__)

def get_random_affirmation():
    affirmations = config["affirmations"]
    selected = random.choice(affirmations)
    logger.debug(f"Selected affirmation: {selected}")
    return selected

def get_all_affirmations():
    affirmations = config["affirmations"]
    logger.debug(f"Returning {len(affirmations)} affirmations")
    return affirmations
