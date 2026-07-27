from app.handlers.admin import router as admin_router
from app.handlers.disputes import router as disputes_router
from app.handlers.chat import router as chat_router
from app.handlers.payments import router as payments_router
from app.handlers.start import router as start_router
from app.handlers.settings import router as settings_router
from app.handlers.webapp import router as webapp_router


routers = (start_router, chat_router, admin_router, settings_router, payments_router, disputes_router, webapp_router)
