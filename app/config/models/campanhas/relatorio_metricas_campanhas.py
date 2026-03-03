from sqlalchemy import Column, String, Date, Integer
from app.infrastructure.database.config_db import Base


# ==============================
# VIEW RelatorioMetricasCampanhasCliente
# ==============================

class RelatorioMetricasCampanhasCliente(Base):
    __tablename__ = "vw_metricasCampanhas_cliente"
    __table_args__ = {"schema": "dbo"}

    # Primary key artificial
    DiaAtualizacao = Column(Date, primary_key=True)
    cliente = Column(String(255), primary_key=True)
    campanha = Column(String(255), primary_key=True)

    status_campanha = Column(String(255))
    plataforma = Column(String(255))
    canal = Column(String(255))
    impressoes = Column(Integer)
    cliques = Column(Integer)
    visualizacoes = Column(Integer)
    alcance = Column(Integer)
    engajamento = Column(Integer)
    leads = Column(Integer)
    #gastos = Column(Numeric(18, 2))