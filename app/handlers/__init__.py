from aiogram import Router

from app.handlers import callbacks, menu, quiz, start


def get_main_router() -> Router:
    router = Router()
    router.include_router(start.router)
    router.include_router(menu.router)
    router.include_router(callbacks.router)
    router.include_router(quiz.router)
    return router
