import json

import sqlalchemy as sa

from app.models.base import Base


class FaceRegistration(Base):
    __tablename__ = "face_registrations"

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column(sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    embedding_json = sa.Column(sa.Text, nullable=False)
    image_path = sa.Column(sa.String(512), nullable=False)
    angle_index = sa.Column(sa.SmallInteger, nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), server_default=sa.func.now())

    __table_args__ = (
        sa.UniqueConstraint("user_id", "angle_index", name="uq_user_angle"),
    )

    @property
    def embedding(self) -> list[float]:
        return json.loads(self.embedding_json)

    @embedding.setter
    def embedding(self, value: list[float]):
        self.embedding_json = json.dumps(value)
