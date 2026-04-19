from pydantic import BaseModel


class FaceRegistrationResponse(BaseModel):
    id: int
    user_id: int
    image_path: str
    angle_index: int
    image_url: str | None = None

    class Config:
        from_attributes = True


class FaceRegisterResult(BaseModel):
    success: bool
    message: str
    angle_index: int | None = None
    registration: FaceRegistrationResponse | None = None
    bbox: tuple[int, int, int, int] | None = None
