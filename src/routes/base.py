from fastapi import FastAPI, APIRouter, Depends
from helpers.config import get_settings, Settings
import time
import logging
from tasks.mail_service import send_email_reports


logger = logging.getLogger("uvicorn.error")

base_router = APIRouter(
    prefix = '/api/v1',
    tags = ['api_v1'],
)

@base_router.get("/")
async def hello(app_setting: Settings = Depends(get_settings)):
    app_name = app_setting.APP_NAME
    app_version = app_setting.APP_VERSION
    return {'app_name': app_name,
            'app_version': app_version}
@base_router.get("/send_reports")
async def send_reports(app_setting: Settings = Depends(get_settings)):
    """ 
    start celery task to send reports
    """
    task = send_email_reports.delay(10)
    """
    end celery task
    """
    return {'task_id': task.id}
