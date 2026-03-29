from celery_app import celery_app, get_setup_utils
from helpers.config import get_settings
import asyncio
from fastapi import FastAPI, APIRouter, Depends, UploadFile, status, Request
from fastapi.responses import JSONResponse
from routes.schemes.nlp import PushRequest, SearchRequest
from models import ProjectModel
from models import ChunkModel
from models import ResponseSignal
from controllers import NLPController
from tqdm.auto import tqdm

@celery_app.task(bind=True, name = "tasks.data_indexing.data_indexing",
                    auto_retry_for=(Exception, ),
                    max_retries=3, default_retry_delay=60)
def data_indexing(self, project_id: int, do_reset: int):
    
    return asyncio.run(_data_indexing(self, project_id, do_reset))

async def _data_indexing(task_instance, project_id: int, do_reset: int):

    db_engine, vector_dbclient,  = None, None

    try:
        db_engine, db_client, llm_provider_factory, vectordb_provider_factory,
        generation_client, embedding_client, vectordb_client, template_parser = await get_setup_utils()

        project_model = await ProjectModel.create_instance(db_client=db_client)
        chunk_model = await ChunkModel.create_instance(db_client=db_client)

        project = await project_model.get_project_or_create_one(
                project_id = project_id
        )

        if not project:

            task_instance.update_state(
                state='FAILURE',
                meta={
                    'signal': ResponseSignal.PROJECT_NOT_FOUND_ERROR.value
                }
            )
            raise Exception(f"no project found for project_id {project_id}")
            # return JSONResponse(
            #     status_code = status.HTTP_400_BAD_REQUEST,
            #     content ={ 
            #         "signal": ResponseSignal.PROJECT_NOT_FOUND_ERROR.value 
            #     }
            # )
        nlp_controller = NLPController( vectordb_client= vectordb_client,  
                                    generation_client = generation_client, 
                                    embedding_client = embedding_client,
                                    template_parser = template_parser)
        has_records = True
        page_no = 1
        inserted_item_count = 0
        idx = 0

        collection_name = nlp_controller.create_collection_name(project_id=project.project_id)
        _ = await vectordb_client.create_collection(collection_name=collection_name, 
                    embedding_size = embedding_client.embedding_size,
                    do_reset = do_reset)

        total_chunks = await chunk_model.get_total_chunks_count(project_id = project.project_id)
        pbar = tqdm(total=total_chunks, desc="Indexing chunks", position = 0)

        while has_records:
            page_chunks = await chunk_model.get_project_chunks(project_id = project.project_id, page_no=page_no)

            if len(page_chunks):
                page_no += 1 
            
            if not page_chunks or len(page_chunks) == 0:
                has_records = False
                break
            chunks_ids = [c.chunk_id for c in page_chunks]
            idx += len(page_chunks)


            is_inserted =  await nlp_controller.index_into_vector_db(
                project=project,
                chunks=page_chunks,
                chunk_ids=chunks_ids
            )

            if not is_inserted:

                task_instance.update_state(
                    state='FAILURE',
                    meta={
                        'signal': ResponseSignal.INSERT_INTO_VECTOR_DATBASE_ERROR.value
                    }
                )
                raise Exception(f'can\'t insert into vectordb {project_id}')
                # return JSONResponse(
                #     status_code=status.HTTP_400_BAD_REQUEST,
                #     content={
                #         "signal": ResponseSignal.INSERT_INTO_VECTOR_DATBASE_ERROR.value
                #     }
                # )
            inserted_item_count += len(page_chunks)

            pbar.update(len(page_chunks))

        task_instance.update_state(
            state='SUCCESS',
            meta={
                'signal': ResponseSignal.INSERT_INTO_VECTOR_DATBASE_SUCCESS.value
            }
        )
        return { "signal" :ResponseSignal.INSERT_INTO_VECTOR_DATBASE_SUCCESS.value,
                  "inserted_item_count": inserted_item_count}

        
    
    except Exception as e:
        logger.error(f"Error while processing file: {file_id}")
        continue

    finally:
        try:
            if db_engine:
                await db_engine.dispose()
            if vector_dbclient:
                await vector_dbclient.disconnect()
        except Exception as e:
            logger.error(f"Error while closing database connection: {e}")

    