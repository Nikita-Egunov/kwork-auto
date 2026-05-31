from pydantic import BaseModel


def _to_camel(snake: str) -> str:
    first, *rest = snake.split("_")
    return first + "".join(w.capitalize() for w in rest)


class CamelCaseModel(BaseModel):
    model_config = {"alias_generator": _to_camel, "populate_by_name": True}


class AiResponseData(CamelCaseModel):
    message: str = "OK"
    ai_response: str | None = None
