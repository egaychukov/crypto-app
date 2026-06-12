from fastapi import FastAPI

from .api.v1.coins import coin_router

app = FastAPI(
    title="crypto api",
)
app.include_router(coin_router)
