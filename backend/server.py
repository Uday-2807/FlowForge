import threading
from app.triggers.scheduler import start_scheduler
from app.triggers.webhook import start_webhook_server

scheduler_thread = threading.Thread(target=start_scheduler, daemon=True)
scheduler_thread.start()

start_webhook_server(8000)
