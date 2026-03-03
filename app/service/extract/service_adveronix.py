import os
import gspread
import logging
import pandas as pd
from datetime import datetime
from typing import List, Dict
from dotenv import load_dotenv
from oauth2client.service_account import ServiceAccountCredentials

logger = logging.getLogger(__name__)

load_dotenv()

# ============================================================
# GOOGLE SHEETS
# ============================================================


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

# ============================================================
# UTILS
# ============================================================

def to_float(series: pd.Series) -> pd.Series:
    """
    Converte série de string (moeda ou número) para float
    Trata:
    - vírgula decimal
    - ponto de milhar
    - valores vazios
    - traços
    """
    return (
        series.astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
        .replace(["", "-", "None", "nan"], None)
        .pipe(pd.to_numeric, errors="coerce")
        .fillna(0.0)
    )

# ============================================================
# EXTRAÇÃO Campanhas Meta
# ============================================================

def extract_campanhas(sheet_id, sheet_name, fonte) -> List[Dict]:

    try:
        logger.info(f"Iniciando extract de campanhas {fonte}")

        SHEET_ID = os.getenv(sheet_id, "").strip()
        SHEET_NAME = os.getenv(sheet_name, "").strip()

        gc = get_google_client()

        sh = gc.open_by_key(SHEET_ID)
        worksheet = sh.worksheet(SHEET_NAME)

        values = worksheet.get_all_values()

        if not values:
            logger.warning("Planilha vazia.")
            return []

        headers = values[0]
        rows = values[1:]

        # 🔥 Limpeza robusta do header
        clean_headers = []
        seen = {}

        for i, h in enumerate(headers):
            h = h.strip()

            if not h:
                h = f"coluna_{i}"

            if h in seen:
                seen[h] += 1
                h = f"{h}_{seen[h]}"
            else:
                seen[h] = 0

            clean_headers.append(h)

        df = pd.DataFrame(rows, columns=clean_headers)

        # Remove colunas completamente vazias
        df = df.dropna(axis=1, how="all")

        logger.info(f"Extract de campanhas {fonte} finalizado com sucesso")

        return df.to_dict(orient="records")

    except Exception as e:
        logger.exception(f"Erro ao acessar o Google Sheets: {e}")
        return []

# def extract_campanhas_meta() -> List[Dict]:
#     try:
#         logger.info("Iniciando extract de campanhas Meta")

#         SHEET_ID = os.getenv("SHEET_ID_META", "").strip()
#         SHEET_NAME = os.getenv("SHEET_NAME_META", "").strip()

#         gc = get_google_client()

#         sh = gc.open_by_key(SHEET_ID)
#         worksheet = sh.worksheet(SHEET_NAME)

#         data_meta = worksheet.get_all_records()

#         logger.info("Extract de campanhas Meta finalizado com sucesso")

#         return data_meta

#     except Exception as e:
#         logger.exception(f"Erro ao acessar o Google Sheets: {e}")
#         return []
    
# # ============================================================
# # EXTRAÇÃO Campanhas Google
# # ============================================================

# def extract_campanhas_google() -> List[Dict]:

#     try:
#         logger.info("Iniciando extract de campanhas Google")

#         SHEET_ID = os.getenv("SHEET_ID_GOOGLE", "").strip()
#         SHEET_NAME = os.getenv("SHEET_NAME_GOOGLE", "").strip()

#         gc = get_google_client()

#         sh = gc.open_by_key(SHEET_ID)
#         worksheet = sh.worksheet(SHEET_NAME)

#         data_google = worksheet.get_all_records()

#         logger.info("Extract de campanhas Google finalizado com sucesso")

#         return data_google

#     except Exception as e:
#         logger.exception(f"Erro ao acessar o Google Sheets: {e}")
#         return []


# ============================================================
# NORMALIZA META
# ============================================================

def normalize_meta(data: List[Dict]) -> pd.DataFrame:

    logger.info("Normalizando Meta")

    df = pd.DataFrame(data)

    print(f"Total registros Meta antes da normalização: {len(df)}")

    if df.empty:
        return df

    df_normalized = pd.DataFrame({
        "fonte": "meta",
        "plataforma": df.get("Platform"),
        "cliente": df.get("Account Name"),
        "campanha": df.get("Campaign Name"),
        "conjunto": df.get("Ad Set Name"),
        "objetivo": df.get("Objective"),
        "status": df.get("Campaign Status"),
        "data": pd.to_datetime(df.get("Day"), errors="coerce"),

        "impressions": to_float(df.get("Impressions")),
        "clicks": to_float(df.get("Link Clicks")),
        "leads": to_float(df.get("On-Facebook Leads")),
        "video_views": to_float(df.get("ThruPlays")),
        "reach": to_float(df.get("Reach")),
        "spend": to_float(df.get("Amount Spent")),
    })

    logger.info("Normalização de campanhas Meta finalizada com sucesso")

    return df_normalized

# ============================================================
# NORMALIZA GOOGLE
# ============================================================

def normalize_google(data: List[Dict]) -> pd.DataFrame:

    logger.info("Normalizando Google")

    df = pd.DataFrame(data)

    if df.empty:
        return df

    df_normalized = pd.DataFrame({
        "fonte": "google",
        "plataforma": df.get("Advertising Channel"),
        "cliente": df.get("Account Name"),
        "campanha": df.get("Campaign Name"),
        "conjunto": None,
        "objetivo": df.get("Advertising Channel"),
        "status": df.get("Campaign state"),
        "data": pd.to_datetime(df.get("Day"), errors="coerce"),

        "impressions": to_float(df.get("Impressions")),
        "clicks": to_float(df.get("Clicks")),
        "leads": None,
        "video_views": to_float(df.get("Video Views")),
        "reach": None,
        "spend": to_float(df.get("Cost (Spend)")),
    })

    logger.info("Normalização de campanhas Google finalizada com sucesso")

    return df_normalized

# ============================================================
# NORMALIZA TikTok
# ============================================================
def normalize_tiktok(data: List[Dict]) -> pd.DataFrame:

    logger.info("Normalizando TikTok")

    df = pd.DataFrame(data)

    print(f"Total registros TikTok antes da normalização: {len(df)}")

    if df.empty:
        return df

    df_normalized = pd.DataFrame({
        "fonte": "tiktok",
        "plataforma": "TikTok",  # 🔥 fixo conforme solicitado
        "cliente": df.get("Advertiser Name"),
        "campanha": df.get("Campaign Name"),
        "conjunto": None,  # TikTok export não trouxe nível de Ad Group
        "objetivo": df.get("Objective"),
        "status": df.get("Campaign Status"),
        "data": pd.to_datetime(df.get("Day"), errors="coerce"),

        "impressions": to_float(df.get("Impressions")),
        "clicks": to_float(df.get("Clicks")),
        "leads": to_float(df.get("Conversion")),
        "video_views": None,  # não veio no export atual
        "reach": None,  # não veio no export atual
        "spend": to_float(df.get("Total Cost (Spend)")),
    })

    logger.info("Normalização de campanhas TikTok finalizada com sucesso")

    return df_normalized


# ============================================================
# CONSOLIDA E SALVA
# ============================================================

def consolidate_and_save():

    logger.info("Iniciando consolidação de dados")
    meta_data = extract_campanhas("SHEET_ID_META", "SHEET_NAME_META", "Meta")
    print(f"Total meta: {len(meta_data)}")
    google_data = extract_campanhas("SHEET_ID_GOOGLE", "SHEET_NAME_GOOGLE", "Google")
    print(f"Total google: {len(google_data)}")
    tiktok_data = extract_campanhas("SHEET_ID_TIKTOK", "SHEET_NAME_TIKTOK", "TikTok")
    print(f"Total tiktok: {len(tiktok_data)}")

    logger.info("Normalizando Meta")
    df_meta = normalize_meta(meta_data)

    logger.info("Normalizando Google")
    df_google = normalize_google(google_data)

    logger.info("Normalizando TikTok")
    df_tiktok = normalize_tiktok(tiktok_data)

    logger.info("Concatenando fontes")
    df_final = pd.concat([df_meta, df_google, df_tiktok], ignore_index=True)

    # df_final = df_meta

    print(f"Total registros consolidados: {len(df_final)}")

    output_path = "app/data/adveronix"
    os.makedirs(output_path, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d")
    file_name = f"adveronix_consolidado_{timestamp}.csv"
    full_path = os.path.join(output_path, file_name)

    df_final.to_csv(full_path, index=False, sep=";", encoding="utf-8-sig")

    logger.info(f"Arquivo consolidado salvo em: {full_path}")

    return full_path