from pydantic import BaseModel


class ForecastRequest(BaseModel):
    region: str
    epiweek: int
