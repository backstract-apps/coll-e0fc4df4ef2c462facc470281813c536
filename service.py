from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_sa(
    request: Request,
    db: Session,
):

    # Extract Authorization and Notion-Version headers for forwarding
    forward_headers: dict = {}

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {},
    }
    return res


async def post_integration_notion_oauth_token(
    request: Request,
    db: Session,
):

    # Extract Authorization and Notion-Version headers for forwarding
    forward_headers: dict = {}

    # POST to Notion OAuth token endpoint
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = {
        "grant_type": "grant_type",
        "code": "code",
        "redirect_uri": "redirect_uri",
    }
    json_data = None
    apiResponse = requests.post(
        "https://api.notion.com/v1/oauth/token",
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Validate external API response
    if not notion_response:

        # Notion API did not respond
        raise HTTPException(status_code=502, detail="Failed to connect to Notion API")
    else:
        pass

    # Structure the Notion response for the client
    response_data: dict = notion_response

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {},
    }
    return res


async def post_integration_notion_oauth_introspect(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Forward request to Notion OAuth introspection endpoint
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = {"token": mayson_input.raw.token}
    json_data = None
    apiResponse = requests.post(
        "https://api.notion.com/v1/oauth/introspect",
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if notion_response.status >= 400:

        # Forward error from Notion
        raise HTTPException(
            status_code=502, detail="Bad Gateway: Upstream Notion API error"
        )
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_oauth_token_refresh(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Forward refresh_token and headers to Notion OAuth endpoint
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = {"refresh_token": mayson_input.get("refresh_token")}
    json_data = None
    apiResponse = requests.post(
        "https://api.notion.com/v1/oauth/token",
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_token_response = apiResponse.json()

    # Return error if Notion API returns non-2xx status
    if notion_token_response.status >= 400:

        # Forward error from Notion
        raise HTTPException(
            status_code=502, detail="Bad Gateway: Failed to reach Notion API"
        )
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": "notion_response"},
    }
    return res


async def post_integration_notion_create_page(
    request: Request,
    db: Session,
):

    # Extract Authorization and Notion-Version headers from request
    forward_headers: dict = {}

    # Forward request to Notion API to create page
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
        "Content-Type": "application/json",
    }
    params = None
    json_data = None
    apiResponse = requests.post(
        "https://api.notion.com/v1/pages",
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if notion_response.status >= 400:

        # Return error from Notion API
        raise HTTPException(
            status_code=502, detail="Bad Gateway: Failed to reach Notion API"
        )
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_block_children(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Prepare headers for external API call
    notion_auth_header: str = f"dict(request.headers)"

    # Prepare Notion-Version header
    notion_version_header: str = "2026-03-11"

    # Proxy GET request to Notion API
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.get(
        '"https://api.notion.com/v1/blocks/" + mayson_input.get("block_id")',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if not notion_response:

        # Failed to fetch block from Notion
        raise HTTPException(status_code=500, detail="Failed to fetch block from Notion")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_page(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Prepare headers for external API call
    notion_auth_header: str = f"dict(request.headers)"

    # Prepare Notion-Version header
    notion_version_header: str = "2026-03-11"

    # Proxy GET request to Notion API
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.get(
        '"https://api.notion.com/v1/blocks/" + mayson_input.get("block_id")',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if not notion_response:

        # Failed to fetch block from Notion
        raise HTTPException(status_code=500, detail="Failed to fetch block from Notion")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_page_markdown(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Extract Authorization and Notion-Version headers
    forward_headers: dict = {}

    # Proxy GET request to Notion with extracted headers and query param
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.get(
        '"https://api.notion.com/v1/pages/" + mayson_input.get("page_id") + "/markdown"',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if notion_response.status >= 400:

        # Forward error status from Notion
        raise HTTPException(
            status_code=502, detail="Failed to fetch data from Notion API"
        )
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_property(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Get the Authorization header value from input
    auth_header: str = f"dict(request.headers)"

    # Get the Notion-Version header value from input
    notion_version: str = "2026-03-11"

    # Fetch page property from Notion
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.get(
        '"https://api.notion.com/v1/pages/" + mayson_input.get("page_id") + "/properties/" + mayson_input.get("property_id")',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if not notion_response:

        # Failed to fetch from Notion
        raise HTTPException(
            status_code=500, detail="Failed to fetch data from Notion API"
        )
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def post_integration_notion_move_page(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Check if page_id is present
    if not mayson_input.get("page_id"):

        # page_id is required
        raise HTTPException(
            status_code=400, detail="page_id is required in query parameters"
        )
    else:
        pass

    # POST to Notion to move page
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.post(
        '"https://api.notion.com/v1/pages/" + mayson_input.("page_id") + "/move"',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Validate Notion API response
    if not notion_response:

        # Notion API returned no response
        raise HTTPException(status_code=500, detail="Failed to reach Notion API")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_modify_page(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Check if page_id is provided
    if mayson_input.get("page_id") != "":

        # page_id is required
        raise HTTPException(
            status_code=400, detail="page_id is required in query parameters"
        )
    else:
        pass

    # Proxy the PATCH request to Notion with forwarded headers and body
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.patch(
        '"https://api.notion.com/v1/pages/" + mayson_input.get("page_id")',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Validate response and handle errors
    if not notion_response:

        # Notion API returned no response
        raise HTTPException(status_code=502, detail="Failed to reach Notion API")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_update_page_markdown(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Check if page_id is provided
    if not mayson_input.get("page_id"):

        # page_id is required
        raise HTTPException(
            status_code=400,
            detail="Invalid input: page_id and markdown content are required",
        )
    else:
        pass

    # Check if markdown content is provided
    if not mayson_input.get("markdown"):

        # markdown content is required
        raise HTTPException(
            status_code=400,
            detail="Invalid input: page_id and markdown content are required",
        )
    else:
        pass

    # Send markdown content to Notion API
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.patch(
        '"https://api.notion.com/v1/pages/" + mayson_input.get("page_id") + "/markdown"',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if notion_response.status >= 400:

        # Handle external API errors
        raise HTTPException(status_code=500, detail="Failed to update page markdown")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_append_block_children(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Check if block_id is provided
    if not mayson_input.get("block_id"):

        # block_id is required
        raise HTTPException(
            status_code=400, detail="block_id is required in query parameters"
        )
    else:
        pass

    # PATCH request to update block children
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
        "Content-Type": "application/json",
    }
    params = None
    json_data = None
    apiResponse = requests.patch(
        '"https://api.notion.com/v1/blocks/" + mayson_input.get("block_id") + "/children"',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if not notion_response:

        # Failed to reach Notion API
        raise HTTPException(
            status_code=502,
            detail="Failed to append block children: External API error",
        )
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def put_integration_notion_update_block(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Check if block_id is provided
    if not mayson_input.get("block_id"):

        # block_id is required
        raise HTTPException(
            status_code=400, detail="block_id is required in query parameters"
        )
    else:
        pass

    # PATCH request to Notion API to update block
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.patch(
        '"https://api.notion.com/v1/blocks/" + mayson_input.get("block_id")',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Validate Notion API response
    if not notion_response:

        # Failed to reach Notion API
        raise HTTPException(
            status_code=500, detail="Failed to update Notion block: External API error"
        )
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def get_integration_notion_retrieve_block(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Prepare headers for external API call
    notion_auth_header: str = f"dict(request.headers)"

    # Prepare Notion-Version header
    notion_version_header: str = "2026-03-11"

    # Proxy GET request to Notion API
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.get(
        '"https://api.notion.com/v1/blocks/" + mayson_input.get("block_id")',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Handle errors from Notion API
    if not notion_response:

        # Failed to fetch block from Notion
        raise HTTPException(status_code=500, detail="Failed to fetch block from Notion")
    else:
        pass

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res


async def delete_integration_notion_delete_block(
    request: Request,
    db: Session,
):

    try:
        mayson_input = await request.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # Check if block_id is present in queryParams
    if not mayson_input.get("block_id"):

        # block_id is required
        raise HTTPException(
            status_code=400, detail="block_id is required in query parameters"
        )
    else:
        pass

    # Perform DELETE request to Notion API
    import requests

    headers = {
        "Authorization": f"{request.state.integration_token}",
        "Notion-Version": "2026-03-11",
    }
    params = None
    json_data = None
    apiResponse = requests.delete(
        '"https://api.notion.com/v1/blocks/" + mayson_input.get("block_id")',
        headers=headers,
        params=params,
        json=json_data,
    )
    notion_response = apiResponse.json()

    # Check for 4xx/5xx errors from Notion API
    if notion_response.status >= 400:

        # Format error response from Notion API
        error_response: dict = {}

    res = {
        "status": 200,
        "message": "Success message. Please refer to data.notion_response for response from Notion.",
        "data": {"notion_response": notion_response},
    }
    return res
