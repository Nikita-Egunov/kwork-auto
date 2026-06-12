from pydantic import BaseModel, Field



def _to_camel(snake: str) -> str:
    first, *rest = snake.split("_")
    return first + "".join(w.capitalize() for w in rest)


class CamelCaseModel(BaseModel):
    model_config = {"alias_generator": _to_camel, "populate_by_name": True}


class CostRange(CamelCaseModel):
    from_: int | None = Field(default=None, alias="from")
    to_: int | None = Field(default=None, alias="to")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"from": 0, "to": 1000000},
                {"from": 1000, "to": 50000}
            ]
        }
    }




class AiCredentials(CamelCaseModel):
    api_key: str
    avalible_providers: list[str] | None = None
    provider: str
    avalible_models: list[str] | None = None
    model: str


class AiCredentialsUpdate(CamelCaseModel):
    api_key: str | None = None
    avalible_providers: list[str] | None = None
    provider: str | None = None
    avalible_models: list[str] | None = None
    model: str | None = None


class KworkCredentials(CamelCaseModel):
    login: str
    password: str


class Filters(CamelCaseModel):
    key_words: str | None = None
    cost: CostRange | None = None


class AiFilters(CamelCaseModel):
    ai_credentials: AiCredentials | None = None
    filter_promt: str | None = None
    cost: CostRange | None = None
    score: int = 5


class AiFiltersUpdate(CamelCaseModel):
    ai_credentials: AiCredentialsUpdate | None = None
    filter_promt: str | None = None
    cost: CostRange | None = None
    score: int | None = None


class SettingsResponse(CamelCaseModel):
    kwork_credentials: KworkCredentials | None = None
    text_ai_credentials: AiCredentialsUpdate | None = None
    profile: str | None = None
    system_prompt: str | None = None
    user_prompt: str | None = None
    use_ai_to_filter: bool = False
    filters: Filters | None = None
    ai_filters: AiFiltersUpdate | None = None


class KworkCredentialsUpdate(CamelCaseModel):
    login: str | None = None
    password: str | None = None


class SettingsUpdate(CamelCaseModel):
    kwork_credentials: KworkCredentialsUpdate | None = None
    text_ai_credentials: AiCredentialsUpdate | None = None
    profile: str | None = None
    system_prompt: str | None = None
    user_prompt: str | None = None
    use_ai_to_filter: bool | None = None
    filters: Filters | None = None
    ai_filters: AiFiltersUpdate | None = None
