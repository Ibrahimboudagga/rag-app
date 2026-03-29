from .minirag_base import SQLAlchemy_Base
from sqlalchemy import Column, Integer, DateTime, String, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from pydantic import BaseModel

class DataChunk(SQLAlchemy_Base):
    __tablename__ = 'chunk'
    chunk_id = Column(Integer, primary_key=True, autoincrement=True)
    chunk_uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)

    chunk_text= Column(String, nullable = False)
    chunk_metadata = Column(JSONB, nullable = False)
    chunk_order = Column(Integer, nullable = False)

    chunk_asset_id = Column(Integer, ForeignKey('assets.asset_id'), nullable = False)
    chunk_project_id = Column(Integer, ForeignKey('projects.project_id'), nullable = False )

    project = relationship('Project', back_populates = 'chunk')
    asset = relationship('Asset', back_populates = 'chunk')

    __table_args__ = (
        Index('ix_chunk_asset_id', chunk_asset_id),
        Index('ix_chunk_project_id', chunk_project_id),
    ) 

class retreivedocument(BaseModel):
    text: str
    score: float



