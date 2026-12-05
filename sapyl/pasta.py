"""Pasta de trabalho: onde ficam a planilha de palavras, os projetos e os arquivos internos.

O `sapyl` funciona igual em qualquer pasta: tudo o que ele lê e grava fica na
pasta de trabalho (por padrão `Documentos/SAPyL`), escolhida no primeiro uso
e guardada nas configurações da pessoa. Uma pasta que já tem `arquivos_csv/`
(o formato até a versão 0.4.0) continua funcionando como antes.

Formato novo:
  palavras_chave.xlsx   (ou .csv)   planilha de palavras-chave
  LEIA-ME.txt, exemplos/
  <nome>_proj/                      um projeto
  dados_internos/                   lista de casas testadas, horários das requisições

Formato antigo: `arquivos_csv/palavras_chave.*`, `arquivos_csv/casas_resultado.csv`,
`.sapl_historico.json` na própria pasta.

Também abre arquivos e pastas com o programa padrão do sistema.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font

from sapyl import dados, registro

NOME_PASTA = 'SAPyL'
INTERNOS = 'dados_internos'
ANTIGA = 'arquivos_csv'
ARQUIVO_PREFERENCIAS = 'config.json'
CHAVE_PASTA = 'pasta_de_trabalho'
ENV_PASTA = 'SAPYL_PASTA'
ENV_CONFIG = 'SAPYL_CONFIG'
PLANILHA_PALAVRAS = 'palavras_chave.xlsx'
PLANILHA_CASAS = dados.PLANILHA_CASAS

# Origem da pasta de trabalho
ARGUMENTO, AMBIENTE, ATUAL, SALVA, ESCOLHIDA = (
    'argumento',
    'ambiente',
    'atual',
    'salva',
    'escolhida',
)

log = registro.logger('pasta')

EXEMPLOS_PLANILHA = [
    ('orçamento', 'uma palavra'),
    ('plano diretor', 'a expressão exata'),
    ('orçamento, emenda impositiva', 'os dois termos juntos na mesma matéria'),
    ('saneamento básico', 'com acento'),
    ('saneamento basico', 'a mesma ideia sem acento (outra busca)'),
]

LEIA_ME = """\
SAPyL: pasta de trabalho
========================

Esta pasta guarda tudo o que o SAPyL usa e produz.

palavras_chave.xlsx
  As buscas. Escreva uma busca por linha na coluna "Palavras" da primeira
  folha (a folha "Exemplos" mostra como). Também dá para digitar as palavras
  no próprio programa, em "Novo projeto".
    plano diretor                   busca a expressão exata
    orçamento, emenda impositiva    os dois termos juntos na mesma matéria

<nome>_proj/
  Um projeto. Abra <nome>_resultado_final.xlsx (uma linha por matéria). Os
  textos baixados ficam em downloads/. A pasta dados_internos/ é do programa:
  não precisa abrir nem mexer.

exemplos/
  Listas de palavras-chave de exemplo (copie as linhas para a sua planilha).

dados_internos/
  Arquivos do programa (lista de casas testadas, horários das requisições).

Mais informações: https://leoaucar.github.io/sapyl/
"""


@dataclass(frozen=True)
class PastaDeTrabalho:
    """A pasta de trabalho e onde fica cada coisa nela (formato novo ou antigo)."""

    raiz: Path
    antiga: bool = False
    origem: str = ARGUMENTO

    @property
    def entradas(self) -> Path:
        """Onde fica o arquivo de palavras-chave (e uma planilha de casas própria, se houver)."""
        return self.raiz / ANTIGA if self.antiga else self.raiz

    @property
    def internos(self) -> Path:
        """Arquivos do programa: `dados_internos/` (no formato antigo, a própria pasta)."""
        return self.raiz if self.antiga else self.raiz / INTERNOS

    @property
    def planilha_casas(self) -> Path:
        """A planilha de casas da pasta, se houver uma; senão, a que vem com o programa."""
        propria = self.entradas / PLANILHA_CASAS
        return propria if propria.is_file() else dados.planilha_casas()

    @property
    def tabela_casas(self) -> Path:
        """A tabela geral de casas testadas (reaproveitada entre projetos)."""
        return (self.raiz / ANTIGA if self.antiga else self.internos) / 'casas_resultado.csv'

    @property
    def historico(self) -> Path:
        """Horários das requisições recentes de cada site (limite entre execuções)."""
        return self.internos / '.sapl_historico.json'

    @property
    def palavras_xlsx(self) -> Path:
        """A planilha de palavras-chave."""
        return self.entradas / PLANILHA_PALAVRAS

    @property
    def pode_trocar(self) -> bool:
        """Se a pessoa pode trocar a pasta pelo menu (não veio do ambiente nem é a antiga)."""
        return self.origem in (SALVA, ESCOLHIDA)

    def descricao(self) -> str:
        """`Pasta de trabalho: <caminho>` (com o aviso do formato antigo)."""
        texto = f'Pasta de trabalho: {self.raiz}'
        return texto + f' (formato antigo: {ANTIGA}/)' if self.antiga else texto


def eh_antiga(raiz: str | Path) -> bool:
    """Se a pasta está no formato antigo (tem `arquivos_csv/`)."""
    return (Path(raiz) / ANTIGA).is_dir()


def de(raiz: 'str | Path | PastaDeTrabalho', origem: str = ARGUMENTO) -> PastaDeTrabalho:
    """A pasta de trabalho em `raiz`, com o formato detectado (aceita uma já pronta)."""
    if isinstance(raiz, PastaDeTrabalho):
        return raiz
    caminho = Path(raiz).expanduser().absolute()
    return PastaDeTrabalho(caminho, eh_antiga(caminho), origem)


# --- Configurações da pessoa ---------------------------------------------------


def pasta_de_configuracao(
    ambiente: Mapping[str, str] = os.environ,
    sistema: str = sys.platform,
    casa: Path | None = None,
) -> Path:
    """Pasta das configurações do SAPyL para esta pessoa, conforme o sistema.

    Linux: `$XDG_CONFIG_HOME/sapyl` (`~/.config/sapyl`); macOS:
    `~/Library/Application Support/sapyl`; Windows: `%APPDATA%\\sapyl`.
    `SAPYL_CONFIG` troca a pasta (testes).
    """
    if ambiente.get(ENV_CONFIG):
        return Path(ambiente[ENV_CONFIG])
    casa = casa or Path.home()
    if sistema.startswith('win'):
        base = ambiente.get('APPDATA')
        return (Path(base) if base else casa / 'AppData' / 'Roaming') / 'sapyl'
    if sistema == 'darwin':
        return casa / 'Library' / 'Application Support' / 'sapyl'
    base = ambiente.get('XDG_CONFIG_HOME')
    return (Path(base) if base else casa / '.config') / 'sapyl'


def _arquivo_de_preferencias(ambiente: Mapping[str, str] = os.environ) -> Path:
    return pasta_de_configuracao(ambiente) / ARQUIVO_PREFERENCIAS


def ler_configuracoes(ambiente: Mapping[str, str] = os.environ) -> dict[str, Any]:
    """O conteúdo das configurações da pessoa ({} sem arquivo, ou com arquivo estragado)."""
    arquivo = _arquivo_de_preferencias(ambiente)
    try:
        lido = json.loads(arquivo.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as erro:
        log.debug('Configurações ilegíveis em %s: %s', arquivo, erro)
        return {}
    if not isinstance(lido, dict):
        log.debug('Configurações ilegíveis em %s: não é um objeto JSON', arquivo)
        return {}
    return lido


def gravar_json(arquivo: Path, conteudo: Any) -> None:
    """Grava `conteudo` como JSON em `arquivo` de uma vez (arquivo temporário + troca)."""
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    temporario = arquivo.with_name(arquivo.name + '.tmp')
    temporario.write_text(json.dumps(conteudo, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(temporario, arquivo)


def gravar_configuracao(chave: str, valor: Any, ambiente: Mapping[str, str] = os.environ) -> None:
    """Muda uma configuração da pessoa e mantém as outras (gravação atômica)."""
    conteudo = ler_configuracoes(ambiente)
    conteudo[chave] = valor
    gravar_json(_arquivo_de_preferencias(ambiente), conteudo)


def ler_preferencia(ambiente: Mapping[str, str] = os.environ) -> Path | None:
    """A pasta de trabalho guardada, ou None (sem arquivo, ou arquivo estragado)."""
    valor = ler_configuracoes(ambiente).get(CHAVE_PASTA)
    return Path(valor) if isinstance(valor, str) and valor else None


def salvar_preferencia(raiz: str | Path, ambiente: Mapping[str, str] = os.environ) -> None:
    """Guarda a pasta de trabalho nas configurações da pessoa (gravação atômica)."""
    gravar_configuracao(CHAVE_PASTA, str(Path(raiz).expanduser().absolute()), ambiente)


# --- Pasta padrão --------------------------------------------------------------


def _documentos_windows() -> Path | None:  # pragma: no cover - só no Windows
    try:
        import ctypes
        from ctypes import wintypes

        buffer = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
        # CSIDL_PERSONAL = 5 ("Documentos", também quando está no OneDrive)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buffer) == 0:
            return Path(buffer.value)
    except (OSError, AttributeError, ValueError):
        pass
    return None


def _documentos_xdg(casa: Path) -> Path | None:
    arquivo = casa / '.config' / 'user-dirs.dirs'
    try:
        texto = arquivo.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError):
        return None
    achado = re.search(r'^XDG_DOCUMENTS_DIR="([^"]+)"', texto, re.MULTILINE)
    if not achado:
        return None
    caminho = achado.group(1).replace('$HOME', str(casa))
    return Path(caminho) if caminho.strip('/') and Path(caminho) != casa else None


def pasta_documentos(
    sistema: str = sys.platform,
    casa: Path | None = None,
    windows: Callable[[], Path | None] = _documentos_windows,
) -> Path:
    """A pasta Documentos desta pessoa (Windows: a pasta conhecida; Linux: a do XDG).

    Sem uma pasta Documentos, devolve a pasta pessoal.
    """
    casa = casa or Path.home()
    if sistema.startswith('win'):
        return windows() or casa / 'Documents'
    if sistema != 'darwin':
        xdg = _documentos_xdg(casa)
        if xdg is not None:
            return xdg
    documentos = casa / 'Documents'
    return documentos if documentos.is_dir() or sistema == 'darwin' else casa


def pasta_padrao(**kwargs: Any) -> Path:
    """`<Documentos>/SAPyL`."""
    return pasta_documentos(**kwargs) / NOME_PASTA


def resolver(
    raiz: str | Path | None = None,
    ambiente: Mapping[str, str] = os.environ,
    atual: Path | None = None,
) -> PastaDeTrabalho | None:
    """A pasta de trabalho, nesta ordem: argumento, `SAPYL_PASTA`, a pasta atual se tem
    `arquivos_csv/`, a guardada nas configurações. None = primeiro uso (a interface pergunta).

    Uma pasta guardada que não existe mais também devolve None (avisado no log).
    """
    if raiz is not None:
        return de(raiz, ARGUMENTO)
    if ambiente.get(ENV_PASTA):
        return de(ambiente[ENV_PASTA], AMBIENTE)
    atual = atual if atual is not None else Path.cwd()
    if eh_antiga(atual):
        return de(atual, ATUAL)
    salva = ler_preferencia(ambiente)
    if salva is not None:
        if salva.is_dir():
            return de(salva, SALVA)
        log.warning('A pasta de trabalho guardada não existe mais: %s', salva)
    return None


def projetos_em(raiz: str | Path) -> int:
    """Quantas pastas `<nome>_proj/` há em `raiz`."""
    try:
        return sum(1 for p in Path(raiz).glob('*_proj') if p.is_dir())
    except OSError:
        return 0


# --- Preparar a pasta ----------------------------------------------------------


def criar_modelo_palavras(caminho: Path) -> None:
    """Planilha de palavras-chave vazia (folha `Palavras`) com a folha `Exemplos`."""
    livro = Workbook()
    folha = livro.active
    folha.title = 'Palavras'
    folha.append(['Palavras'])
    folha['A1'].font = Font(bold=True)
    folha.column_dimensions['A'].width = 45
    exemplos = livro.create_sheet('Exemplos')
    exemplos.append(['Palavras', 'O que busca'])
    for celula in exemplos[1]:
        celula.font = Font(bold=True)
    for linha in EXEMPLOS_PLANILHA:
        exemplos.append(list(linha))
    exemplos.column_dimensions['A'].width = 35
    exemplos.column_dimensions['B'].width = 45
    caminho.parent.mkdir(parents=True, exist_ok=True)
    livro.save(caminho)


def preparar(pasta: PastaDeTrabalho) -> None:
    """Cria a pasta e o que falta nela (planilha de palavras, LEIA-ME, exemplos).

    Nunca troca um arquivo que já existe. Uma pasta no formato antigo não muda.
    """
    if pasta.antiga:
        return
    pasta.raiz.mkdir(parents=True, exist_ok=True)
    tem_palavras = any((pasta.raiz / f'palavras_chave.{ext}').exists() for ext in ('csv', 'xlsx'))
    if not tem_palavras:
        criar_modelo_palavras(pasta.palavras_xlsx)
    leia_me = pasta.raiz / 'LEIA-ME.txt'
    if not leia_me.exists():
        leia_me.write_text(LEIA_ME, encoding='utf-8')
    destino = pasta.raiz / 'exemplos'
    destino.mkdir(exist_ok=True)
    for exemplo in dados.exemplos():
        if not (destino / exemplo.name).exists():
            shutil.copyfile(exemplo, destino / exemplo.name)


# --- Abrir arquivos e pastas ---------------------------------------------------


def abrir(
    caminho: str | Path,
    sistema: str = sys.platform,
    executar: Callable[..., Any] = subprocess.Popen,
    procurar: Callable[[str], str | None] = shutil.which,
) -> bool:
    """Abre o arquivo ou a pasta com o programa padrão do sistema. Devolve se deu certo.

    Windows: `os.startfile`; macOS: `open`; Linux: `xdg-open`. Uma falha
    (sem área de trabalho, comando ausente) só devolve False.
    """
    caminho = str(caminho)
    try:
        if sistema.startswith('win'):
            os.startfile(caminho)  # type: ignore[attr-defined]  # noqa: S606
            return True
        comando = 'open' if sistema == 'darwin' else 'xdg-open'
        if procurar(comando) is None:
            return False
        executar(
            [comando, caminho],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        return True
    except (OSError, AttributeError) as erro:
        log.debug('Não deu para abrir %s: %s', caminho, erro)
        return False
