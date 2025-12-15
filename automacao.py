import os
import requests
import os
import requests
from bs4 import BeautifulSoup
import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime
import re

# Lista de URLs de origem (substitua pelas suas)
SOURCE_URLS = [
    'https://example.com/data-page1',  # Placeholder: página com links para CSVs
    'https://example.com/data-page2',  # Adicione mais conforme necessário
]

# Connection string do PostgreSQL (substitua pela sua)
DB_CONNECTION_STRING = 'postgresql://your_user:your_password@your_host:5432/your_database'

# Diretório temporário para downloads
DOWNLOAD_DIR = './downloads'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def find_download_links(url):
    """Encontra links de download para CSV ou arquivos de largura fixa (ex.: .txt, .dat)."""
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    links = []
    for a in soup.find_all('a', href=True):
        href = a['href']
        if re.search(r'\.(csv|txt|dat)$', href, re.IGNORECASE):  # Extensões comuns
            full_url = href if href.startswith('http') else url.rstrip('/') + '/' + href.lstrip('/')
            links.append(full_url)
    return links

def download_file(url, filename):
    """Baixa o arquivo para o diretório temporário."""
    response = requests.get(url)
    filepath = os.path.join(DOWNLOAD_DIR, filename)
    with open(filepath, 'wb') as f:
        f.write(response.content)
    return filepath

def parse_file(filepath, filename):
    """Analisa o arquivo com pandas (CSV ou largura fixa)."""
    if filename.lower().endswith('.csv'):
        df = pd.read_csv(filepath)
    else:  # Assume largura fixa (ex.: .txt, .dat); infere larguras automaticamente
        df = pd.read_fwf(filepath, infer_nrows=100)  # Infere larguras com base nas primeiras linhas
    # Adiciona colunas obrigatórias
    df['source_file'] = filename
    df['loaded_at'] = datetime.utcnow()
    return df

def load_to_db(df, table_name, engine):
    """Carrega o DataFrame em uma tabela bruta no PostgreSQL (sem transformações)."""
    df.to_sql(table_name, engine, if_exists='append', index=False)

def main():
    engine = create_engine(DB_CONNECTION_STRING)
    
    for url in SOURCE_URLS:
        print(f"Processando {url}...")
        links = find_download_links(url)
        for link in links:
            filename = os.path.basename(link)
            print(f"Baixando {filename}...")
            filepath = download_file(link, filename)
            df = parse_file(filepath, filename)
            table_name = f"raw_{filename.rsplit('.', 1)[0].replace('-', '_').replace('.', '_')}"
            load_to_db(df, table_name, engine)
            print(f"Carregado em {table_name}")
            os.remove(filepath)  # Limpa arquivo temporário
    
    print("Pipeline concluído.")

if __name__ == '__main__':
    main()
