from sqlalchemy import Column, Numeric, String, Date, Integer
from app.config.config_db import Base

# ==============================
# VIEW RelatorioCampanhasCliente
# ==============================

class RelatorioCampanhasCliente(Base):
    __tablename__ = "vw_campanhas_cliente"
    __table_args__ = {"schema": "dbo"}

    cliente = Column(String(255), primary_key=True)
    Campanha = Column(String(255), primary_key=True)
    Plataforma = Column(String(255), primary_key=True)
    Canal = Column(String(255), primary_key=True)

    PlanoMidia = Column(String(255))
    Objetivo = Column(String(255))
    Status = Column(String(255))
    DataInicio = Column(Date)
    DataFim = Column(Date)
    Unidade = Column(String(255))
    Meta_Total = Column(Numeric(18, 2))
    Verba_Aprovada = Column(Numeric(18, 2))