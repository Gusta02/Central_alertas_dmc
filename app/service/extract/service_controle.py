import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
from dotenv import load_dotenv
import logging
from typing import List, Dict
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)

load_dotenv()


def get_google_client():
    """Autentica e retorna cliente autorizado do Google Sheets"""

    SPREADSHEET = os.getenv("SPREADSHEET", "").strip()
    GOOGLE_API = os.getenv("GOOGLE_API", "").strip()
    GOOGLE_CREDENTIALS_JSON = os.getenv("GOOGLE_CREDENTIALS_JSON", "").strip()

    scope = [SPREADSHEET, GOOGLE_API]

    credenciais = ServiceAccountCredentials.from_json_keyfile_name(
        GOOGLE_CREDENTIALS_JSON,
        scope
    )

    gc = gspread.authorize(credenciais)

    logger.info("Google Sheets API autorizada com sucesso")

    return gc


def extract_campanhas_google_sheets() -> List[Dict]:

    try:
        logger.info("Iniciando extract de campanhas do Google Sheets")

        SHEET_ID = os.getenv("SHEET_ID", "").strip()
        SHEET_NAME = os.getenv("SHEET_NAME", "").strip()

        gc = get_google_client()

        sh = gc.open_by_key(SHEET_ID)
        worksheet = sh.worksheet(SHEET_NAME)

        data = worksheet.get_all_records()

        logger.info("Extract de campanhas do Google Sheets finalizado com sucesso")

        return data

    except Exception as e:
        logger.exception(f"Erro ao acessar o Google Sheets: {e}")
        return []
    
def save_to_csv_controle(data: List[Dict]):

    if not data:
        logger.warning("Nenhum dado encontrado para salvar.")
        return

    df = pd.DataFrame(data)

    # Criar pasta caso não exista
    output_path = "app/data/controle"
    os.makedirs(output_path, exist_ok=True)

    # Nome do arquivo com timestamp
    timestamp = datetime.now().strftime("%Y%m%d")
    file_name = f"campanhas_cliente_controle_{timestamp}.csv"

    full_path = os.path.join(output_path, file_name)

    df.to_csv(full_path, index=False, sep=";", encoding="utf-8-sig")

    logger.info(f"Arquivo salvo com sucesso em: {full_path}")