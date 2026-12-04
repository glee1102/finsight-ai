from app.models.base import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String 

class Company(Base):
    __tablename__ = "companies"
    corp_code: Mapped[str] = mapped_column(String(8), primary_key=True)
    corp_name: Mapped[str] = mapped_column()
    stock_code : Mapped[str | None] = mapped_column() 
