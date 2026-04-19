from pydantic import BaseModel


class RecognizeResponse(BaseModel):
    matched: bool
    user_id: int | None = None
    email: str | None = None
    distance: float | None = None
    message: str = ""
