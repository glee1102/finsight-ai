from app.models.base import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, ForeignKey, UniqueConstraint, BigInteger

class FinancialStatement(Base):
    __tablename__ = "financial_statements"
    id: Mapped[int] = mapped_column(primary_key=True)
    corp_code: Mapped[str] = mapped_column(String(8), ForeignKey("companies.corp_code"))
    year: Mapped[int] = mapped_column()
    revenue: Mapped[int] = mapped_column(BigInteger)
    net_income: Mapped[int] = mapped_column(BigInteger)
    total_assets: Mapped[int] = mapped_column(BigInteger)
    __table_args__ = (
        UniqueConstraint("corp_code", "year", name="uq_financial_statements_corp_code_year"),
    )
