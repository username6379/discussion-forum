import json
import traceback
from datetime import datetime, timezone
from uuid import uuid4
from src.app import application
from fastapi import Request, Response
from src.base.redis import client


async def log_exception(request: Request, exception: Exception):
    message = {
        'exception': {
            'type': str(type(exception)),
            'traceback': traceback.format_exc()
        },
        'context': {
            'url': str(request.url),
            'method': request.method,
            'cookies': request.cookies,
            'headers': str(request.headers),
        },
        'id': uuid4().hex,
        'raised_at': datetime.now(timezone.utc).strftime('%d/%m/Y %H:%M:%S')
    }
    await client.lpush(f'log_messages:exceptions', json.dumps(message))


@application.exception_handler(Exception)
async def handle_exception(request: Request, exc):
    """ Handle any exception that doesn't have handler """
    await log_exception(request, exc)
    return Response(status_code=500, content='An error occurred while executing the request. Please try again later.')
