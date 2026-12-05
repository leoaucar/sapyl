"""Arquivos que vêm junto com o programa: a planilha de casas e os exemplos de palavras.

Ficam ao lado deste módulo (dados do pacote, veja `pyproject.toml`), o que
funciona no pacote instalado e no executável.
"""

from pathlib import Path

PASTA = Path(__file__).resolve().parent
PLANILHA_CASAS = 'casas_legislativas.xlsx'


def planilha_casas() -> Path:
    """A planilha de casas legislativas que vem com o programa."""
    return PASTA / PLANILHA_CASAS


def exemplos() -> list[Path]:
    """Os arquivos de exemplo de palavras-chave, em ordem alfabética."""
    return sorted((PASTA / 'exemplos').glob('*.csv'))
