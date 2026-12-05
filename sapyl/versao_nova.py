"""Aviso de versão nova: compara a versão instalada com a última do PyPI.

- No máximo uma consulta por dia: a resposta e a hora ficam em `versao.json`,
  na pasta de configurações da pessoa (um cache: pode ser apagado).
- A consulta roda numa thread em segundo plano (`Verificacao`); o menu espera
  por ela no máximo até `ESPERA_MAXIMA` segundos depois do início. Uma
  resposta atrasada não aparece nesta execução, mas fica guardada.
- Qualquer falha (rede, HTTP, JSON) não mostra nada e vai só para o log
  (DEBUG). O aviso nunca para nem muda o resultado do programa.
- Desliga com `"avisar_versao_nova": false` nas configurações ou com a
  variável de ambiente `SAPYL_SEM_AVISO=1`.

A requisição passa pelo `ClienteSAPL` (uma tentativa, sem histórico em disco)
e leva só o User-Agent de sempre (nome e versão do programa).
"""

import json
import os
import re
import sys
import threading
import time
from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from pathlib import Path

from sapyl import __version__, pasta, registro
from sapyl.cliente_http import ClienteSAPL

URL_PYPI = 'https://pypi.org/pypi/sapyl/json'
ARQUIVO = 'versao.json'
CHAVE_AVISO = 'avisar_versao_nova'
ENV_SEM_AVISO = 'SAPYL_SEM_AVISO'
INTERVALO = timedelta(hours=24)
TIMEOUT = (3, 3)  # (conexão, leitura), em segundos
ESPERA_MAXIMA = 2.0  # segundos, contados do início do programa
COMANDO_UV = 'uv tool upgrade sapyl'
SECAO_README = 'https://github.com/leoaucar/sapyl#atualizar-o-sapyl'

log = registro.logger('versao_nova')


def numeros(versao: str) -> tuple[int, int, int] | None:
    """`'0.6.1'` → `(0, 6, 1)`. Qualquer outra forma (pré-versão, lixo) → None."""
    achado = re.fullmatch(r'(\d+)\.(\d+)\.(\d+)', versao.strip()) if versao else None
    if achado is None:
        return None
    return int(achado.group(1)), int(achado.group(2)), int(achado.group(3))


def mais_nova(ultima: str, instalada: str = __version__) -> bool:
    """Se `ultima` é uma versão `X.Y.Z` maior que a instalada (também `X.Y.Z`)."""
    nova, atual = numeros(ultima), numeros(instalada)
    return nova is not None and atual is not None and nova > atual


# --- Ligar e desligar ----------------------------------------------------------


def desligado_pelo_ambiente(ambiente: Mapping[str, str] = os.environ) -> bool:
    """Se `SAPYL_SEM_AVISO` está definida (qualquer valor que não seja vazio ou `0`)."""
    return ambiente.get(ENV_SEM_AVISO, '').strip() not in ('', '0')


def ligado_nas_configuracoes(ambiente: Mapping[str, str] = os.environ) -> bool:
    """O que a pessoa escolheu no menu (ligado, se nunca escolheu)."""
    return pasta.ler_configuracoes(ambiente).get(CHAVE_AVISO, True) is not False


def aviso_ligado(ambiente: Mapping[str, str] = os.environ) -> bool:
    """Se o programa pode consultar o PyPI: nem a variável nem a configuração desligam."""
    return not desligado_pelo_ambiente(ambiente) and ligado_nas_configuracoes(ambiente)


def ligar_aviso(ligado: bool, ambiente: Mapping[str, str] = os.environ) -> None:
    """Guarda a escolha nas configurações da pessoa (mantém as outras chaves)."""
    pasta.gravar_configuracao(CHAVE_AVISO, bool(ligado), ambiente)


# --- Cache de um dia -----------------------------------------------------------


def arquivo_cache(ambiente: Mapping[str, str] = os.environ) -> Path:
    """`versao.json` na pasta de configurações da pessoa."""
    return pasta.pasta_de_configuracao(ambiente) / ARQUIVO


def ler_cache(
    ambiente: Mapping[str, str] = os.environ, agora: datetime | None = None
) -> str | None:
    """A última versão guardada, se a consulta foi há menos de 24 h; senão None.

    Arquivo ausente, estragado ou com data no futuro conta como "nunca consultado".
    """
    agora = agora or datetime.now()
    arquivo = arquivo_cache(ambiente)
    try:
        dados = json.loads(arquivo.read_text(encoding='utf-8'))
        verificado = datetime.fromisoformat(dados['verificado_em'])
        ultima = dados['ultima']
    except FileNotFoundError:
        return None
    except (OSError, ValueError, KeyError, TypeError) as erro:
        log.debug('Cache de versão ilegível em %s: %s', arquivo, erro)
        return None
    if verificado.tzinfo is not None or not isinstance(ultima, str):
        return None
    if verificado > agora or agora - verificado >= INTERVALO:
        return None
    return ultima


def salvar_cache(
    ultima: str, ambiente: Mapping[str, str] = os.environ, agora: datetime | None = None
) -> None:
    """Guarda a versão e a hora da consulta. Uma falha ao gravar só vai para o log."""
    agora = agora or datetime.now()
    conteudo = {'verificado_em': agora.isoformat(timespec='seconds'), 'ultima': ultima}
    try:
        pasta.gravar_json(arquivo_cache(ambiente), conteudo)
    except OSError as erro:
        log.debug('Não deu para gravar o cache de versão: %s', erro)


# --- Consulta ------------------------------------------------------------------


def consultar(cliente: ClienteSAPL | None = None, url: str = URL_PYPI) -> str | None:
    """A última versão publicada no PyPI (`info.version`), ou None em qualquer falha.

    Uma tentativa só, com timeout curto; nunca lança exceção.
    """
    try:
        cliente = cliente or ClienteSAPL(max_tentativas=1, timeout=TIMEOUT)
        resposta = cliente.get(url, timeout=TIMEOUT, max_tentativas=1, avisar=False)
        if not resposta.ok:
            log.debug('Versão nova: o PyPI respondeu %s', resposta.erro)
            return None
        versao = resposta.json()['info']['version']
    except Exception as erro:  # noqa: BLE001 - o aviso nunca pode derrubar o programa
        log.debug('Versão nova: consulta falhou: %r', erro)
        return None
    if not isinstance(versao, str) or not versao:
        log.debug('Versão nova: resposta sem versão: %r', versao)
        return None
    return versao


def instalado_com_uv(prefixo: Path | None = None) -> bool:
    """Se este ambiente foi criado por `uv tool install` (tem `uv-receipt.toml`)."""
    return Path(prefixo or sys.prefix, 'uv-receipt.toml').is_file()


def mensagem(ultima: str, instalada: str = __version__, com_uv: bool | None = None) -> str:
    """O aviso, com o jeito de atualizar conforme a instalação."""
    com_uv = instalado_com_uv() if com_uv is None else com_uv
    como = (
        f'Para atualizar, saia do programa e rode: {COMANDO_UV}'
        if com_uv
        else f'Para atualizar, veja "Atualizar o SAPyL" no README: {SECAO_README}'
    )
    return f'Há uma versão nova do SAPyL: {ultima} (você tem a {instalada}). {como}'


class Verificacao:
    """Consulta a última versão em segundo plano, se o aviso está ligado.

    Com o cache de menos de 24 h, não consulta nada. `resultado(ate)` espera
    a consulta no máximo até o instante `ate` (no relógio `relogio`).
    """

    def __init__(
        self,
        ambiente: Mapping[str, str] = os.environ,
        agora: Callable[[], datetime] = datetime.now,
        consultar: Callable[[], str | None] = consultar,
        instalada: str = __version__,
        relogio: Callable[[], float] = time.monotonic,
        com_uv: bool | None = None,
    ) -> None:
        self._ambiente = ambiente
        self._agora = agora
        self._consultar = consultar
        self._instalada = instalada
        self._relogio = relogio
        self._com_uv = com_uv
        self._ultima: str | None = None
        self._pronta = threading.Event()
        self.consultou = False  # se fez (ou está fazendo) a requisição
        if not aviso_ligado(ambiente):
            self._pronta.set()
            return
        self._ultima = ler_cache(ambiente, agora())
        if self._ultima is not None:
            self._pronta.set()
            return
        self.consultou = True
        threading.Thread(target=self._em_segundo_plano, name='sapyl-versao', daemon=True).start()

    def _em_segundo_plano(self) -> None:
        try:
            ultima = self._consultar()
            if ultima is not None:
                salvar_cache(ultima, self._ambiente, self._agora())
                self._ultima = ultima
        except Exception as erro:  # noqa: BLE001 - nunca derruba o programa
            log.debug('Versão nova: falha inesperada: %r', erro)
        finally:
            self._pronta.set()

    def concluida(self, timeout: float | None = None) -> bool:
        """Espera a consulta terminar (até `timeout` segundos); devolve se terminou."""
        return self._pronta.wait(timeout)

    def resultado(self, ate: float) -> str | None:
        """O texto do aviso, ou None (sem versão nova, sem resposta a tempo, desligado)."""
        if not self._pronta.wait(max(0.0, ate - self._relogio())):
            log.debug('Versão nova: sem resposta a tempo; fica para a próxima vez')
            return None
        ultima = self._ultima
        if ultima is None or not mais_nova(ultima, self._instalada):
            return None
        return mensagem(ultima, self._instalada, self._com_uv)
