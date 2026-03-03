import unicodedata
import re
import pandas as pd
import glob
import os
from datetime import datetime

# ==========================================
# 1. CONFIGURAÇÃO DE CAMINHOS E DATAS
# ==========================================
BASE_DIR = "app/data/"
CONTROLE = "controle/"
ADVERONIX = "adveronix/"

# Configure o mês e ano para a análise dinâmica
MES_ALVO = 2
ANO_ALVO = 2026

def buscar_arquivo_na_data(prefixo, pasta):
    """
    Busca o arquivo mais recente dentro da subpasta específica.
    """
    padrao = os.path.join(BASE_DIR, pasta, f"{prefixo}*.csv")
    arquivos = glob.glob(padrao)
    
    if not arquivos:
        raise FileNotFoundError(f"⚠️ Erro: Nenhum arquivo '{prefixo}' encontrado em: {os.path.join(BASE_DIR, pasta)}")
    
    arquivos.sort(reverse=True)
    return arquivos[0]
    
def normalizar_texto(coluna):
    def limpar(valor):
        if pd.isna(valor):
            return ""
        
        valor = str(valor)
        valor = valor.strip().lower()
        valor = unicodedata.normalize("NFKD", valor)
        valor = valor.replace("–", "-").replace("—", "-")
        valor = re.sub(r"\s+", " ", valor)
        
        return valor

    return coluna.apply(limpar)


#-----------------------------------------------------------
# 2. VALIDAÇÃO DE EXISTÊNCIA
#-----------------------------------------------------------

def executar_validacao_existencia():
    try:
        # --------------------------------------------------
        # 1. LOCALIZA ARQUIVOS
        # --------------------------------------------------
        path_controle = buscar_arquivo_na_data("campanhas_cliente_controle_", CONTROLE)
        path_adveronix = buscar_arquivo_na_data("adveronix_consolidado_", ADVERONIX)

        print(f"✅ Arquivos localizados:")
        print(f" - {os.path.basename(path_controle)}")
        print(f" - {os.path.basename(path_adveronix)}")

        df_controle = pd.read_csv(path_controle, sep=';')
        df_adveronix = pd.read_csv(path_adveronix, sep=';')

        # --------------------------------------------------
        # 2. FILTRO MÊS/ANO
        # --------------------------------------------------

        df_controle['Data de início'] = pd.to_datetime(
            df_controle['Data de início'],
            format='%d/%m/%Y',
            errors='coerce'
        )

        c_filt = df_controle[
            (df_controle['Data de início'].dt.month == MES_ALVO) &
            (df_controle['Data de início'].dt.year == ANO_ALVO)
        ].copy()

        df_adveronix['data'] = pd.to_datetime(
            df_adveronix['data'],
            errors='coerce'
        )

        a_filt = df_adveronix[
            (df_adveronix['data'].dt.month == MES_ALVO) &
            (df_adveronix['data'].dt.year == ANO_ALVO)
        ].copy()

        # --------------------------------------------------
        # 3. PADRONIZA COLUNAS
        # --------------------------------------------------

        # Controle
        c_filt = c_filt.rename(columns={
            'Cliente': 'cliente',
            'Campanha': 'campanha',
            'Plataforma': 'plataforma',
            'Objetivo': 'objetivo'
        })

        c_filt = c_filt[['cliente', 'plataforma', 'campanha']].drop_duplicates()

        # Adveronix
        a_filt = a_filt[['cliente', 'plataforma', 'campanha']].drop_duplicates()

        # --------------------------------------------------
        # 4. AJUSTE DE PLATAFORMA (ADVERONIX)
        # --------------------------------------------------

        mapa_plataforma = {
            "Display": "Google Display",
            "Search": "Google Search",
            "Video": "YouTube"
        }

        a_filt['plataforma'] = a_filt['plataforma'].replace(mapa_plataforma)

        # Normaliza uma vez só
        plataforma_norm = (
            a_filt['plataforma']
            .fillna("")
            .str.strip()
            .str.lower()
        )

        # Lista de plataformas a ignorar
        plataformas_ignorar = [
            "demand gen campaigns",
            "messenger",
            "unknown",
            "threads",
            ""
        ]

        # Aplica filtro
        a_filt = a_filt[~plataforma_norm.isin(plataformas_ignorar)]

        # --------------------------------------------------
        # 5. NORMALIZA TEXTO (IMPORTANTE)
        # --------------------------------------------------

        for df in [c_filt, a_filt]:
            df['campanha'] = normalizar_texto(df['campanha'])
            df['plataforma'] = normalizar_texto(df['plataforma'])

        # --------------------------------------------------
        # 6. CRIA CONCAT (APENAS CAMPANHA + PLATAFORMA)
        # --------------------------------------------------

        c_filt['CONCAT'] = c_filt['campanha'] + c_filt['plataforma']
        a_filt['CONCAT'] = a_filt['campanha'] + a_filt['plataforma']

        # Remove possíveis duplicidades reais no Adveronix
        a_filt = a_filt.drop_duplicates(subset=['CONCAT'])

        # --------------------------------------------------
        # 7. COMPARAÇÃO
        # --------------------------------------------------

        comparacao = pd.merge(
            c_filt,
            a_filt,
            on='CONCAT',
            how='outer',
            suffixes=('_ctrl', '_adv'),
            indicator=True
        )

        # --------------------------------------------------
        # 8. CLASSIFICAÇÃO
        # --------------------------------------------------

        comparacao['status_validacao'] = comparacao['_merge'].map({
            'left_only': 'Existe no Controle mas NÃO no Adveronix',
            'right_only': 'Existe no Adveronix mas NÃO no Controle',
            'both': 'OK'
        })

        divergencias = comparacao[
            comparacao['_merge'] != 'both'
        ].copy()

        # Reconstrói colunas finais
        divergencias['cliente'] = divergencias['cliente_ctrl'].combine_first(divergencias['cliente_adv'])
        divergencias['plataforma'] = divergencias['plataforma_ctrl'].combine_first(divergencias['plataforma_adv'])
        divergencias['campanha'] = divergencias['campanha_ctrl'].combine_first(divergencias['campanha_adv'])

        df_alertas_final = divergencias[
            ['cliente', 'plataforma', 'campanha', 'CONCAT', 'status_validacao']
        ]

        # --------------------------------------------------
        # 9. SALVA
        # --------------------------------------------------

        nome_saida = f"validacao_existencia_{datetime.now().strftime('%Y%m%d')}.csv"

        df_alertas_final.to_csv(
            nome_saida,
            index=False,
            sep=';',
            encoding='utf-8-sig'
        )

        print(f"\n🚀 Validação concluída!")
        print(f"Total divergências: {len(df_alertas_final)}")
        print(f"Arquivo salvo em: {nome_saida}")

        return df_alertas_final

    except Exception as e:
        print(f"❌ Erro no processo: {e}")
        return pd.DataFrame()
    
#-----------------------------------------------------------
# 3. CÁLCULO DE GASTO NÃO PLANEJADO
#-----------------------------------------------------------
    
def calcular_gasto_nao_planejado(df_alertas, df_adveronix):
    """
    Calcula o gasto total das campanhas que existem
    no Adveronix mas NÃO no Controle.
    """

    # 1️⃣ Filtra alertas do tipo desejado
    alertas_adv = df_alertas[
        df_alertas["status_validacao"] == "Existe no Adveronix mas NÃO no Controle"
    ]

    if alertas_adv.empty:
        print("Nenhuma campanha não planejada encontrada.")
        return {}

    # 2️⃣ Pega os CONCAT dessas campanhas
    concats = alertas_adv["CONCAT"].unique()

    # 3️⃣ Recria CONCAT no adveronix (garantindo mesma regra)
    df_adveronix["campanha"] = normalizar_texto(df_adveronix["campanha"])
    df_adveronix["plataforma"] = normalizar_texto(df_adveronix["plataforma"])

    df_adveronix["CONCAT"] = (
        df_adveronix["campanha"] +
        df_adveronix["plataforma"]
    )

    # 4️⃣ Filtra campanhas não planejadas
    nao_planejadas = df_adveronix[
        df_adveronix["CONCAT"].isin(concats)
    ].copy()

    # 5️⃣ Garante que spend é numérico
    nao_planejadas["spend"] = pd.to_numeric(
        nao_planejadas["spend"],
        errors="coerce"
    ).fillna(0)

    gasto_total = nao_planejadas["spend"].sum()

    resultado = {
        "mes_referencia": f"{MES_ALVO}/{ANO_ALVO}",
        "quantidade_campanhas": len(concats),
        "gasto_total_nao_planejado": round(float(gasto_total), 2)
    }

    return resultado



