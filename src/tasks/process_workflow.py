from celery import chain
from celery_app import celery_app, get_setup_utils
from helpers.config import get_settings
from tasks.file_processing import  process_project_files
from tasks.data_indexing import _data_indexing
import asyncio
import logging


logger = logging.getLogger('celery.task')

@celery_app.task(bind=True, name = "tasks.process_worflow.push_after_process_task",
                    auto_retry_for=(Exception, ),
                    max_retries=3, default_retry_delay=60)
def push_after_process_task(self, prev_task_results):

    project_id = prev_task_results.get("project_id")
    do_reset = prev_task_results.get("do_reset")

    task_results = asyncio.run(_data_indexing(args = [project_id, do_reset]))

    return  {"project_id": project_id,
                "do_reset": do_reset,
                "task_results" : task_results}

@celery_app.task(bind=True, name = "tasks.process_worflow.process_and_push_task",
                    auto_retry_for=(Exception, ),
                    max_retries=3, default_retry_delay=60)
def process_and_push_workflow(self, project_id: int, file_id: int, chunk_size: int, 
                              overlap_size: int, do_reset: int):
     
    workflow = chain(
        process_project_files.s(project_id, file_id, chunk_size, overlap_size, do_reset),
        push_after_process_task.s()
    )

    result = workflow.apply_async()

    return {

        "signal": "workflow_started",
        "workflow_id": result.id,
        "tasks": {"process_project_files", "index_data_content"}
    }



