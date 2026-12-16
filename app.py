# Allows `gunicorn app:app` if you want to run the keep-alive web server on its own.
from web import web_app as app  # noqa: F401
