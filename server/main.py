import sys
from pathlib import Path

# Добавляем корневую папку проекта в PYTHONPATH
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import uvicorn
from fastapi import FastAPI

from server.core.database import init_db
from server.api import router as api_router
from server.core import HOST_FAST_API, PORT_FAST_API


app = FastAPI(title="StudyCore Campus API")
app.include_router(api_router)

@app.get("/")
def read_root():
    return {
        "docs": "/docs",
        "api_v1": "/api/v1",
    }


if __name__ == "__main__":
    init_db()
    uvicorn.run(
        "server.main:app",
        reload=True,
        host=HOST_FAST_API,
        port=PORT_FAST_API
    )