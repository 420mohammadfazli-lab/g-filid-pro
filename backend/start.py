"""WSGI entrypoint for production servers (Render, Railway, Fly.io).

Gunicorn + uvicorn worker is the standard way to run FastAPI in production.
"""
import os

app = "app.main:app"

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
