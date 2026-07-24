from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile, Query, Form, File
from sqlalchemy.orm import Session
from typing import List, Annotated, Optional
import service, models, schemas
from database import SessionLocal, engine
from middleware.application_middleware import default_dependency, notion_integration_platform_notion_integration_group_dependency
models.Base.metadata.create_all(bind=engine)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get('/sa')
async def get_sa(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_sa(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/oauth/token')
async def post_integration_notion_oauth_token(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_oauth_token(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/oauth/introspect')
async def post_integration_notion_oauth_introspect(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_oauth_introspect(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/oauth/token/refresh')
async def post_integration_notion_oauth_token_refresh(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_oauth_token_refresh(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/create-page')
async def post_integration_notion_create_page(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_create_page(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-block-children')
async def get_integration_notion_retrieve_block_children(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_block_children(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-page')
async def get_integration_notion_retrieve_page(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_page(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/page-markdown')
async def get_integration_notion_page_markdown(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_page_markdown(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-property')
async def get_integration_notion_retrieve_property(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_property(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/integration/notion/move-page')
async def post_integration_notion_move_page(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_integration_notion_move_page(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/modify-page')
async def put_integration_notion_modify_page(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_modify_page(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/update-page-markdown')
async def put_integration_notion_update_page_markdown(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_update_page_markdown(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/append-block-children')
async def put_integration_notion_append_block_children(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_append_block_children(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/integration/notion/update-block')
async def put_integration_notion_update_block(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_integration_notion_update_block(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/integration/notion/retrieve-block')
async def get_integration_notion_retrieve_block(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_integration_notion_retrieve_block(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/integration/notion/delete-block')
async def delete_integration_notion_delete_block(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(notion_integration_platform_notion_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_integration_notion_delete_block(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

