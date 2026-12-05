"""Tabelas em `.xlsx` (que o Excel abre direito) ao lado dos CSVs, e leitura das duas.

O CSV continua sendo a cópia completa, gravada primeiro; o `.xlsx` é a cópia
para abrir numa planilha. Uma falha ao gravar o `.xlsx` (ex.: o arquivo está
aberto no Excel) vira um aviso, nunca perde o CSV.
"""

import os
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

LIMITE_CELULA = 32_767
LIMITE_LINHAS = 1_048_576
CORTE = ' […]'
LARGURA_MAXIMA = 60
LINHAS_PARA_LARGURA = 200
# Um texto que começa assim seria lido como fórmula por algumas planilhas
INICIO_DE_FORMULA = ('=', '+', '-', '@')


def caminho_xlsx(csv: str | Path) -> Path:
    """`x/nome.csv` -> `x/nome.xlsx`."""
    return Path(csv).with_suffix('.xlsx')


def _texto(valor: object) -> str:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return ''
    return str(valor)


def gravar_xlsx(
    tabela: pd.DataFrame, caminho: str | Path, limite_linhas: int = LIMITE_LINHAS
) -> str | None:
    """Grava `tabela` em `caminho` (.xlsx), tudo como texto. Devolve um aviso ou None.

    Cabeçalho em negrito e fixo, largura das colunas pelo conteúdo, caracteres
    que o Excel não aceita removidos e células longas cortadas (com `[…]`).
    Grava num `.part` e troca no fim; uma tabela com mais linhas que o Excel
    aceita não é gravada.
    """
    caminho = Path(caminho)
    if len(tabela) + 1 > limite_linhas:
        return (
            f'A planilha {caminho.name} não foi gravada: {len(tabela)} linhas passam do '
            f'limite do Excel. O CSV ao lado tem tudo.'
        )
    colunas = [str(c) for c in tabela.columns]
    larguras = [len(c) for c in colunas]
    cortadas = 0
    livro = Workbook(write_only=True)
    folha = livro.create_sheet('Resultado')
    folha.freeze_panes = 'A2'
    linhas = []
    for valores in tabela.itertuples(index=False, name=None):
        linha = []
        for i, valor in enumerate(valores):
            texto = ILLEGAL_CHARACTERS_RE.sub('', _texto(valor))
            if len(texto) > LIMITE_CELULA:
                texto = texto[: LIMITE_CELULA - len(CORTE)] + CORTE
                cortadas += 1
            if len(linhas) < LINHAS_PARA_LARGURA:
                larguras[i] = max(larguras[i], len(texto.split('\n', 1)[0]))
            linha.append(texto)
        linhas.append(linha)
    for i, largura in enumerate(larguras, start=1):
        folha.column_dimensions[get_column_letter(i)].width = min(largura + 2, LARGURA_MAXIMA)
    negrito = Font(bold=True)
    cabecalho = []
    for coluna in colunas:
        celula = WriteOnlyCell(folha, value=coluna)
        celula.font = negrito
        cabecalho.append(celula)
    folha.append(cabecalho)
    for linha in linhas:
        celulas = []
        for texto in linha:
            celula = WriteOnlyCell(folha, value=texto)
            if texto.startswith(INICIO_DE_FORMULA):
                celula.data_type = 's'  # texto, nunca fórmula
            celulas.append(celula)
        folha.append(celulas)
    parcial = caminho.with_name(caminho.name + '.part')
    try:
        livro.save(parcial)
        os.replace(parcial, caminho)
    except OSError as erro:
        parcial.unlink(missing_ok=True)
        return (
            f'Não consegui gravar a planilha {caminho} ({erro.strerror or erro}). '
            'Se ela estiver aberta, feche-a; o CSV ao lado tem tudo.'
        )
    if cortadas:
        return (
            f'{cortadas} célula(s) de {caminho.name} passavam do limite do Excel '
            f'({LIMITE_CELULA} caracteres) e foram cortadas; o CSV ao lado tem o texto inteiro.'
        )
    return None


def gravar_tabela(tabela: pd.DataFrame, csv: str | Path) -> str | None:
    """Grava o CSV (sem índice) e o `.xlsx` ao lado. Devolve o aviso do `.xlsx`, ou None."""
    tabela.to_csv(csv, index=False)
    return gravar_xlsx(tabela, caminho_xlsx(csv))


def ler_tabela(caminho: str | Path) -> pd.DataFrame:
    """Lê um `.csv` ou um `.xlsx` (a primeira folha), tudo como texto, vazio = ''."""
    caminho = Path(caminho)
    if caminho.suffix.lower() == '.xlsx':
        tabela = pd.read_excel(caminho, dtype=str, keep_default_na=False)
    else:
        tabela = pd.read_csv(caminho, dtype=str, keep_default_na=False)
    tabela = tabela.fillna('')
    tabela.columns = [str(c) for c in tabela.columns]
    return tabela


def mais_recente(csv: str | Path) -> Path | None:
    """O mais novo entre o CSV e o `.xlsx` dele (os que existem), ou None.

    Assim, as edições feitas no `.xlsx` (ou no CSV) valem.
    """
    existentes = [c for c in (Path(csv), caminho_xlsx(csv)) if c.is_file()]
    return max(existentes, key=lambda c: c.stat().st_mtime) if existentes else None
