"""Arquivos do pacote: planilha de casas (lista juntada) e exemplos (FR-9, FR-9a)."""

import pandas as pd

from sapyl import dados
from sapyl.casas import importar_casas


def test_planilha_de_casas_vem_no_pacote():
    assert dados.planilha_casas().is_file()
    casas = importar_casas(dados.planilha_casas())
    assert len(casas) == 1714
    assert casas['url'].str.startswith('https://').all()
    assert casas['url'].str.endswith('/').all()
    assert (casas['uf'].str.len() == 2).all()


def test_lista_juntada_sem_repeticao_e_com_a_fonte():
    tabela = pd.read_excel(dados.planilha_casas(), dtype=str, keep_default_na=False)
    assert list(tabela.columns) == [
        'Casa Legislativa',
        'Município',
        'UF',
        'URL do serviço',
        'Fonte',
    ]
    chaves = tabela['URL do serviço'].str.strip().str.rstrip('/').str.lower()
    assert not chaves.duplicated().any()
    assert tabela['Fonte'].value_counts().to_dict() == {
        '2023 e 2026-11': 853,
        '2023': 551,
        '2026-11': 310,
    }
    assert (tabela['Casa Legislativa'] != '').all()


def test_exemplos_vem_no_pacote():
    nomes = [p.name for p in dados.exemplos()]
    assert nomes == ['exemplo_palavras_chave.csv', 'exemplo_palavras_chave_educacao.csv']
