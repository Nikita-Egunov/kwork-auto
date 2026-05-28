from fastapi import FastAPI, status
from pydantic import BaseModel

app = FastAPI()


class BasicHello(BaseModel):
    text: str | None = "Hello, World!"
    status: int | None = status.HTTP_200_OK


@app.get("/")
async def main() -> BasicHello:
    return BasicHello()
