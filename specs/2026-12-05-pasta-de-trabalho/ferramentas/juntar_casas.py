"""Monta sapyl/dados/casas_legislativas.xlsx juntando a lista de 2023 e a do Interlegis.

Uso (na raiz do repositório):
  python specs/2026-12-05-pasta-de-trabalho/ferramentas/juntar_casas.py LISTA_2023.xlsx

LISTA_2023.xlsx é a planilha antiga (`arquivos_csv/casas_legislativas.xlsx`
até a versão 0.4.0; recupere com
`git show 3a17a55:arquivos_csv/casas_legislativas.xlsx > antiga.xlsx`). A lista
do Interlegis de 06/11/2026 está nesta pasta.
"""

import sys
from pathlib import Path

import pandas as pd

from sapyl.dados import planilha_casas
from sapyl.excel import gravar_xlsx

AQUI = Path(__file__).resolve().parent
NOVA = AQUI / 'servicos_interlegis_2026-11-06.xlsx'
COLUNAS = ['Casa Legislativa', 'Município', 'UF', 'URL do serviço', 'Fonte']


def chave(url: object) -> str:
    return str(url).strip().rstrip('/').lower()


def com_barra(url: object) -> str:
    url = str(url).strip()
    return url if url.endswith('/') else url + '/'


def juntar(antiga: pd.DataFrame, nova: pd.DataFrame) -> pd.DataFrame:
    nova = nova[nova['url'].notna() & nova['UF'].notna()]
    nova = nova[nova['tipo_servico__nome'].astype(str).str.strip() == 'SAPL']
    antiga = antiga[antiga['URL do serviço'].notna() & antiga['UF'].notna()]
    municipios = {
        chave(u): m for u, m in zip(antiga['URL do serviço'], antiga['Município'], strict=True)
    }
    linhas = {}
    for nome, uf, url in zip(nova['casa_legislativa__nome'], nova['UF'], nova['url'], strict=True):
        k = chave(url)
        if k in linhas:
            continue
        linhas[k] = {
            'Casa Legislativa': str(nome).strip(),
            'Município': municipios.get(k, ''),
            'UF': str(uf).strip().upper(),
            'URL do serviço': com_barra(url),
            'Fonte': '2023 e 2026-11' if k in municipios else '2026-11',
        }
    for nome, mun, uf, url in zip(
        antiga['Casa Legislativa'],
        antiga['Município'],
        antiga['UF'],
        antiga['URL do serviço'],
        strict=True,
    ):
        k = chave(url)
        if k not in linhas:
            linhas[k] = {
                'Casa Legislativa': str(nome).strip(),
                'Município': '' if pd.isna(mun) else str(mun).strip(),
                'UF': str(uf).strip().upper(),
                'URL do serviço': com_barra(url),
                'Fonte': '2023',
            }
    tabela = pd.DataFrame(list(linhas.values()), columns=COLUNAS)
    return tabela.sort_values('UF', kind='stable').reset_index(drop=True)


def main() -> None:
    antiga = pd.read_excel(sys.argv[1])
    nova = pd.read_excel(NOVA, sheet_name=0)
    tabela = juntar(antiga, nova)
    aviso = gravar_xlsx(tabela, planilha_casas())
    print(aviso or f'{planilha_casas()}: {len(tabela)} casas')
    print(tabela['Fonte'].value_counts().to_string())


if __name__ == '__main__':
    main()
