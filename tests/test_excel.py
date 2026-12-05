"""Tabelas em `.xlsx` ao lado dos CSVs (FR-14 a FR-17)."""

import os

import pandas as pd
from openpyxl import load_workbook

from sapyl import excel


def _tabela():
    return pd.DataFrame(
        {
            'Ementa': ['Dispõe sobre o orçamento', 'Plano diretor\nlinha 2'],
            'Link Materia': ['https://sapl.a.ac.leg.br/materia/1', '=HYPERLINK("x")'],
            'sapl_id': ['1', '2'],
        }
    )


def test_gravar_tabela_grava_csv_e_xlsx_com_o_mesmo_conteudo(tmp_path):
    csv = tmp_path / 'r_resultado_final.csv'
    assert excel.gravar_tabela(_tabela(), csv) is None
    xlsx = tmp_path / 'r_resultado_final.xlsx'
    assert csv.is_file() and xlsx.is_file()
    assert not list(tmp_path.glob('*.part'))
    pd.testing.assert_frame_equal(excel.ler_tabela(xlsx), excel.ler_tabela(csv))


def test_xlsx_com_cabecalho_em_negrito_fixo_e_formula_como_texto(tmp_path):
    caminho = tmp_path / 't.xlsx'
    excel.gravar_xlsx(_tabela(), caminho)
    folha = load_workbook(caminho).active
    assert folha.freeze_panes == 'A2'
    assert folha['A1'].font.bold
    assert folha['B3'].value == '=HYPERLINK("x")'
    assert folha['B3'].data_type == 's'
    assert folha['C2'].value == '1'  # texto, não número
    assert folha.column_dimensions['A'].width > len('Ementa')


def test_caracteres_invalidos_removidos_e_celulas_longas_cortadas(tmp_path):
    longa = 'a' * (excel.LIMITE_CELULA + 10)
    tabela = pd.DataFrame({'x': ['com\x01controle\x0b', longa]})
    caminho = tmp_path / 't.xlsx'
    aviso = excel.gravar_xlsx(tabela, caminho)
    assert aviso is not None and '1 célula' in aviso
    lida = excel.ler_tabela(caminho)
    assert lida['x'][0] == 'comcontrole'
    assert len(lida['x'][1]) == excel.LIMITE_CELULA
    assert lida['x'][1].endswith(excel.CORTE)


def test_tabela_grande_demais_nao_vira_xlsx_mas_o_csv_fica(tmp_path):
    csv = tmp_path / 'f.csv'
    tabela = pd.DataFrame({'x': ['1', '2', '3']})
    csv_ok = excel.gravar_tabela(tabela, csv)
    assert csv_ok is None
    aviso = excel.gravar_xlsx(tabela, tmp_path / 'g.xlsx', limite_linhas=3)
    assert 'limite do Excel' in aviso and not (tmp_path / 'g.xlsx').exists()


def test_falha_ao_gravar_o_xlsx_vira_aviso_e_mantem_o_csv(tmp_path, monkeypatch):
    def falhar(origem, destino):
        raise PermissionError(13, 'Permission denied')

    monkeypatch.setattr(excel.os, 'replace', falhar)
    csv = tmp_path / 'f.csv'
    aviso = excel.gravar_tabela(_tabela(), csv)
    assert 'Não consegui gravar a planilha' in aviso and 'feche-a' in aviso
    assert csv.is_file()
    assert not list(tmp_path.glob('*.part'))


def test_mais_recente_escolhe_o_arquivo_editado_por_ultimo(tmp_path):
    csv = tmp_path / 'f.csv'
    assert excel.mais_recente(csv) is None
    excel.gravar_tabela(_tabela(), csv)
    xlsx = excel.caminho_xlsx(csv)
    os.utime(csv, (1_000, 1_000))
    os.utime(xlsx, (2_000, 2_000))
    assert excel.mais_recente(csv) == xlsx
    os.utime(csv, (3_000, 3_000))
    assert excel.mais_recente(csv) == csv
    xlsx.unlink()
    assert excel.mais_recente(csv) == csv


def test_ler_tabela_xlsx_com_vazios_e_numeros(tmp_path):
    caminho = tmp_path / 'editada.xlsx'
    pd.DataFrame({'sapl_id': [10, 11], 'Relevante': ['sim', None]}).to_excel(caminho, index=False)
    lida = excel.ler_tabela(caminho)
    assert list(lida['sapl_id']) == ['10', '11']
    assert list(lida['Relevante']) == ['sim', '']
