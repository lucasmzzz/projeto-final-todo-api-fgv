# ==============================================================================
# Modelo ORM SQLAlchemy - Tabela 'todos'
# ==============================================================================

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Integer, String
from database import Base


class TodoModel(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    titulo = Column(String(120), nullable=False, index=True)
    descricao = Column(String(500), nullable=True)
    concluida = Column(Boolean, nullable=False, default=False, index=True)
    data_criacao = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
