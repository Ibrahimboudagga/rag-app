from celery_app import celery_app
from helpers.config import get_settings
import time
import logging
from datetime import datetime
import asyncio

logger = logging.getLogger("uvicorn.error")

@celery_app.task(bind=True, name = "tasks.mail_service.send_email_reports")
def send_email_reports(self, wait_mail_second: int = 10):
    return asyncio._send_email_reports(self, wait_mail_second)
    

    

async def _send_email_reports(task_instance, wait_mail_second: int = 10):
    logger.info("Sending report")
    start_time= str(datetime.now())
    task_instance.update_state(state='PROGRESS', meta={'start_time': start_time})
    for i in range(10):
        logger.info(f"Sending report {i}")
        await asyncio.sleep(wait_mail_second)
    return {"message": "number of mail 10",
            "end_at": str(datetime.now())}
    