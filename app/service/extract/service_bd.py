from app.config.config_db import SessionLocal
from app.config.models.campanhas.relatorio_campanhas_cliente import RelatorioCampanhasCliente
from sqlalchemy.orm import Session
from typing import List, Dict
import logging
import pandas as pd
from datetime import datetime
import os

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def extract_campanhas(db: Session) -> List[Dict]:

    logger.info("Iniciando extract de campanhas")

    campanhas = (
        db.query(RelatorioCampanhasCliente)
        .all()
    )

    logger.info("Extract finalizado com sucesso")

    return [
        {
            "cliente": camp.cliente,
            "plano_midia": camp.PlanoMidia,
            "campanha": camp.Campanha,
            "plataforma": camp.Plataforma,
            "canal": camp.Canal,
            "objetivo": camp.Objetivo,
            "status": camp.Status,
            "unidade": camp.Unidade,
            "data_inicio": camp.DataInicio,
            "data_fim": camp.DataFim,
            "meta_total": camp.Meta_Total,
            "verba_aprovada": camp.Verba_Aprovada,
        }
        for camp in campanhas
    ]


def save_to_csv_bd(data: List[Dict]):

    if not data:
        logger.warning("Nenhum dado encontrado para salvar.")
        return

    df = pd.DataFrame(data)

    # Criar pasta caso não exista
    output_path = "app/data/database"
    os.makedirs(output_path, exist_ok=True)

    # Nome do arquivo com timestamp
    timestamp = datetime.now().strftime("%Y%m%d")
    file_name = f"campanhas_cliente_banco_{timestamp}.csv"

    full_path = os.path.join(output_path, file_name)

    df.to_csv(full_path, index=False, sep=";", encoding="utf-8-sig")

    logger.info(f"Arquivo salvo com sucesso em: {full_path}")


def main():
    db = SessionLocal()

    try:

        campanhas = extract_campanhas(db)

        print(f"\nTotal de campanhas: {len(campanhas)}\n")

        save_to_csv_bd(campanhas)

    except Exception as e:
        logger.exception(f"Erro durante execução: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    main()