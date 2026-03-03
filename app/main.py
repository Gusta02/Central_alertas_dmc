from datetime import datetime
from turtle import pd

from app.config.config_db import SessionLocal
from app.service.extract.service_bd import extract_campanhas, save_to_csv_bd
from app.service.extract.service_controle import extract_campanhas_google_sheets, save_to_csv_controle
from app.service.extract.service_adveronix import consolidate_and_save
from app.service.transform.central_alertas import executar_validacao_existencia, calcular_gasto_nao_planejado
from app.utils.logger import setup_logger


def main():

    setup_logger("mvp_relatorio_diario")

    db = SessionLocal()

    try:

        print("\n=== EXTRAINDO BANCO ===")
        campanhas_db = extract_campanhas(db)
        print(f"Total banco: {len(campanhas_db)}")
        save_to_csv_bd(campanhas_db)

        print("\n=== EXTRAINDO GOOGLE SHEETS ===")
        campanhas_google = extract_campanhas_google_sheets()
        print(f"Total google: {len(campanhas_google)}")
        save_to_csv_controle(campanhas_google)

        print("\n=== EXTRAINDO ADVERONIX ===")
        campanhas_adveronix = consolidate_and_save()
        print(f"Total adveronix: {len(campanhas_adveronix)}")

        print("\n=== TRANSFORMANDO E GERANDO ALERTAS ===")
        central_alertas = executar_validacao_existencia()
        print(f"Total alertas gerados: {len(central_alertas)}")
        print(central_alertas.head())

        central_alertas.to_csv(f"app/data/central_alertas/central_alertas_{datetime.now().strftime('%Y%m%d')}.csv", index=False, sep=';')
        
        print("\n=== CALCULANDO GASTO NÃO PLANEJADO ===")
        df_adveronix = pd.read_csv(campanhas_adveronix, sep=';')
        gasto_nao_planejado = calcular_gasto_nao_planejado(central_alertas, df_adveronix)
        print(f"Gasto não planejado: R$ {gasto_nao_planejado:.2f}")


    finally:
        db.close()


if __name__ == "__main__":
    main()