#!./.venv/bin/python
import logging
import time

from automation.I6496 import I6496
from automation.Livejupiter2 import Livejupiter2
from automation.Nanjstu import Nanjstu
from automation.Rock import Rock
from automation.Yakiusoku import Yakiusoku
from store import Store

logger = logging.getLogger(__name__)

# Map class names to their classes
AUTOMATION_CLASSES = {
    "Rock": Rock,
    "Yakiusoku": Yakiusoku,
    "Livejupiter2": Livejupiter2,
    "Nanjstu": Nanjstu,
    "I6496": I6496,
}

CLASS_ORDER = ["Rock", "Yakiusoku", "Livejupiter2", "Nanjstu", "I6496"]


def all_run(duration: str):
    """Run all automation classes in sequence with specified interval."""
    try:
        duration_minutes = int(duration)
    except (ValueError, TypeError):
        logger.error(f"Invalid duration: {duration}")
        return

    while Store.flag:
        start_time = time.time()
        for class_name in CLASS_ORDER:
            if not Store.flag:
                logger.info("Automation stopped by user")
                return
            
            try:
                automation_class = AUTOMATION_CLASSES.get(class_name)
                if automation_class is None:
                    logger.warning(f"Unknown class: {class_name}")
                    continue
                
                instance = automation_class()
                instance.run()
            except Exception as e:
                logger.error(f"Error running {class_name}: {e}")
                continue

        end_time = time.time()
        elapsed_time = end_time - start_time
        remaining_time = (duration_minutes * 60) - elapsed_time
        
        if remaining_time > 1:
            logger.info(f"Waiting {remaining_time:.1f} seconds before next cycle")
            time.sleep(remaining_time)
        else:
            logger.warning("Cycle took longer than interval, starting immediately")


def manual_run(class_name: str):
    """Run a specific automation class manually."""
    try:
        automation_class = AUTOMATION_CLASSES.get(class_name)
        if automation_class is None:
            logger.error(f"Unknown class: {class_name}")
            return
        
        logger.info(f"Running {class_name} manually")
        instance = automation_class()
        instance.run()
    except Exception as e:
        logger.error(f"Error in manual run for {class_name}: {e}")
        raise
