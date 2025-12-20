import requests
import json
import pandas as pd
import os
import openpyxl
from datetime import datetime
from loguru import logger


# Configurações globais
#BASE_PATH = r'C:\Users\SERVIDOR GRAFFENO\CARBON CARS\Graffeno TI - Documentos\General\Projetos\Python\Cópia de Arquivos para uso geral'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
}


def fetch_data(session, url):
    """Faz uma requisição GET e retorna os dados em formato JSON."""
    response = session.get(url, headers=HEADERS)
    response_clean = response
    return response_clean.json() #json.dumps(response_clean)

def get_data(session, url):
    """Obtém dados da API e retorna como DataFrame do pandas."""
    response = session.get(url, headers=HEADERS)
    data = response.json()
    df = pd.DataFrame(data)
    return df
def clean_data(df):
    """Limpa e transforma os dados conforme necessário."""
    # Exemplo de limpeza: remover colunas desnecessárias
    df = pd.json_normalize(data)
    df['pathologies'] = df['pathologies'].apply(lambda x: ', '.join(x) if isinstance(x, list) else x)
    df['description'] = df['description'].apply(lambda x: ', '.join(x) if isinstance(x, list) else x)
    df.to_excel('dados_api.xlsx', index=False)
    logger.info("Dados limpos e salvos em 'dados_api.xlsx'")
    return df
if __name__ == "__main__":
    url = 'https://api.omens.com.br/single-item/open'
    with requests.Session() as session:
        logger.info("Buscando dados da API...")
        data = fetch_data(session, url)
        data_cleaned = clean_data(data)
        logger.info("Dados salvos em 'dados_api.xlsx'")