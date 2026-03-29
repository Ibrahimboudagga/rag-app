from celery_app import celery_app , get_setup_utils
from helpers.config import get_settings
import time
import logging
import asyncio
from utils.idempotency_manager import IdempotencyManager

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, name = "tasks.maintenance.clran_celery_execution_table",
                    auto_retry_for=(Exception, ),
                    max_retries=3, default_retry_delay=30)
def clran_celery_execution_table(self, ):

    return asyncio.run(_clran_celery_execution_table(self))

async def _clran_celery_execution_table(task_instance):

    db_engine, vectordb_client = None, None
    try:

        db_engine, db_client, llm_provider_factory, vectordb_provider_factory,
        generation_client, embedding_client, vectordb_client, template_parser = await get_setup_utils()
        
        idempotency_manager = IdempotencyManager(
            db_client=db_client,
            db_engine=db_engine)
        
        _ = await idempotency_manager.cleanup_old_tasks()

        return True
        
        
    except Exception as e:
        logger.error(f"Error while processing file: {e}")
        raise e
    
    finally:
        try:
            if db_engine:
                await db_engine.dispose()
            if vectordb_client:
                await vectordb_client.close()
        except Exception as e:
            logger.error(f"Error while closing connections: {e}")