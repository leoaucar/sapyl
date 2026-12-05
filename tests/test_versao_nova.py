"""Aviso de versão nova (FR-9 a FR-13, NFR-1 a NFR-6). Nada sai para a rede."""

import json
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

import pytest
import requests

from sapyl import pasta, versao_nova
from sapyl.cliente_http import ClienteSAPL
from tests.apoio import SessaoFalsa

URL = versao_nova.URL_PYPI
AGORA = datetime(2026, 12, 5, 10, 0, 0)


@pytest.fixture
def amb(tmp_path):
    return {'SAPYL_CONFIG': str(tmp_path / 'config')}


def _gravar_cache(amb, conteudo):
    arquivo = versao_nova.arquivo_cache(amb)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    texto = conteudo if isinstance(conteudo, str) else json.dumps(conteudo)
    arquivo.write_text(texto, encoding='utf-8')
    return arquivo


# --- Comparação de versões -----------------------------------------------------


def test_ordem_das_versoes():
    ordem = ['0.6.0', '0.6.1', '0.7.0', '0.10.0', '1.0.0']
    for menor, maior in zip(ordem, ordem[1:], strict=False):
        assert versao_nova.mais_nova(maior, menor)
        assert not versao_nova.mais_nova(menor, maior)
    assert not versao_nova.mais_nova('0.6.0', '0.6.0')


@pytest.mark.parametrize('texto', ['', '0.7', '0.7.0.dev3', '0.7.0rc1', '1.0.0a1', 'x.y.z', None])
def test_versoes_que_nao_sao_x_y_z_nao_avisam(texto):
    assert versao_nova.numeros(texto) is None
    assert not versao_nova.mais_nova(texto, '0.6.0')
    # versão instalada de desenvolvimento: também não avisa
    assert not versao_nova.mais_nova('9.9.9', texto)


def test_numeros():
    assert versao_nova.numeros(' 0.10.2 ') == (0, 10, 2)


# --- Ligar e desligar ----------------------------------------------------------


@pytest.mark.parametrize(
    ('valor', 'desligado'), [('1', True), ('sim', True), ('0', False), ('', False)]
)
def test_variavel_de_ambiente(amb, valor, desligado):
    amb['SAPYL_SEM_AVISO'] = valor
    assert versao_nova.desligado_pelo_ambiente(amb) is desligado
    assert versao_nova.aviso_ligado(amb) is not desligado


def test_ligar_e_desligar_nas_configuracoes_mantem_as_outras_chaves(amb, tmp_path):
    assert versao_nova.aviso_ligado(amb)
    pasta.salvar_preferencia(tmp_path, amb)
    versao_nova.ligar_aviso(False, amb)
    assert not versao_nova.aviso_ligado(amb)
    assert pasta.ler_configuracoes(amb) == {
        'pasta_de_trabalho': str(tmp_path),
        'avisar_versao_nova': False,
    }
    versao_nova.ligar_aviso(True, amb)
    assert versao_nova.aviso_ligado(amb)
    assert pasta.ler_preferencia(amb) == tmp_path


# --- Cache ---------------------------------------------------------------------


def test_cache_novo_e_usado_e_velho_nao(amb):
    versao_nova.salvar_cache('0.7.0', amb, AGORA)
    salvo = json.loads(versao_nova.arquivo_cache(amb).read_text(encoding='utf-8'))
    assert salvo == {'verificado_em': '2026-12-05T10:00:00', 'ultima': '0.7.0'}
    assert versao_nova.ler_cache(amb, AGORA + timedelta(hours=23, minutes=59)) == '0.7.0'
    assert versao_nova.ler_cache(amb, AGORA + timedelta(hours=24)) is None


def test_cache_com_data_no_futuro_conta_como_nunca_consultado(amb):
    versao_nova.salvar_cache('0.7.0', amb, AGORA + timedelta(minutes=5))
    assert versao_nova.ler_cache(amb, AGORA) is None


@pytest.mark.parametrize(
    'conteudo',
    [
        '{',
        '[]',
        {'ultima': '0.7.0'},
        {'verificado_em': 'ontem', 'ultima': '0.7.0'},
        {'verificado_em': '2026-12-05T09:00:00'},
        {'verificado_em': '2026-12-05T09:00:00', 'ultima': 7},
        {'verificado_em': '2026-12-05T09:00:00+00:00', 'ultima': '0.7.0'},
    ],
)
def test_cache_estragado_conta_como_nunca_consultado(amb, conteudo):
    _gravar_cache(amb, conteudo)
    assert versao_nova.ler_cache(amb, AGORA) is None


def test_sem_cache(amb):
    assert versao_nova.ler_cache(amb) is None


def test_falha_ao_gravar_o_cache_so_vai_para_o_log(tmp_path, caplog):
    bloqueio = tmp_path / 'arquivo'
    bloqueio.write_text('', encoding='utf-8')
    amb = {'SAPYL_CONFIG': str(bloqueio / 'config')}  # dentro de um arquivo: não dá
    with caplog.at_level('DEBUG', logger='sapyl'):
        versao_nova.salvar_cache('0.7.0', amb, AGORA)
    assert 'cache de versão' in caplog.text


# --- Consulta ao PyPI ----------------------------------------------------------


def _cliente(sessao):
    return ClienteSAPL(sessao=sessao, max_tentativas=1, dormir=lambda s: None)


def test_consultar_le_info_version_com_uma_tentativa_e_timeout_curto():
    sessao = SessaoFalsa().responder(URL, json_dados={'info': {'version': '0.7.0'}})
    assert versao_nova.consultar(_cliente(sessao)) == '0.7.0'
    assert sessao.pedidos == [URL]
    assert sessao.chamadas[0][1]['timeout'] == versao_nova.TIMEOUT


@pytest.mark.parametrize(
    'resposta',
    [
        {'status': 404},
        {'status': 500},
        {'status': 429, 'headers': {'Retry-After': '60'}},
        {'texto': '<html>não é JSON</html>'},
        {'json_dados': {'info': {}}},
        {'json_dados': {'outra': 1}},
        {'json_dados': {'info': {'version': ''}}},
        {'json_dados': {'info': {'version': None}}},
        {'json_dados': []},
        {'erro': requests.ConnectionError('sem rede')},
        {'erro': requests.Timeout()},
    ],
)
def test_consultar_qualquer_falha_devolve_none_sem_excecao(resposta):
    sessao = SessaoFalsa().responder(URL, **resposta)
    assert versao_nova.consultar(_cliente(sessao)) is None
    assert sessao.pedidos == [URL]  # nenhuma nova tentativa


def test_consultar_sem_cliente_com_a_rede_bloqueada_nao_lanca():
    # o conftest bloqueia a rede com RuntimeError: nem isso escapa
    assert versao_nova.consultar() is None


def test_consultar_nao_grava_historico(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sessao = SessaoFalsa().responder(URL, json_dados={'info': {'version': '0.7.0'}})
    versao_nova.consultar(_cliente(sessao))
    assert list(tmp_path.iterdir()) == []


# --- Mensagem ------------------------------------------------------------------


def test_instalado_com_uv(tmp_path):
    assert not versao_nova.instalado_com_uv(tmp_path)
    (tmp_path / 'uv-receipt.toml').write_text('[tool]\n', encoding='utf-8')
    assert versao_nova.instalado_com_uv(tmp_path)
    assert isinstance(versao_nova.instalado_com_uv(), bool)  # o ambiente atual


def test_mensagem_conforme_a_instalacao():
    com_uv = versao_nova.mensagem('0.7.0', '0.6.0', com_uv=True)
    assert com_uv == (
        'Há uma versão nova do SAPyL: 0.7.0 (você tem a 0.6.0). '
        'Para atualizar, saia do programa e rode: uv tool upgrade sapyl'
    )
    sem_uv = versao_nova.mensagem('0.7.0', '0.6.0', com_uv=False)
    assert sem_uv.endswith(
        'Para atualizar, veja "Atualizar o SAPyL" no README: '
        'https://github.com/leoaucar/sapyl#atualizar-o-sapyl'
    )
    assert versao_nova.mensagem('0.7.0').startswith('Há uma versão nova do SAPyL: 0.7.0')


# --- Verificação em segundo plano ----------------------------------------------


class ConsultaFalsa:
    def __init__(self, resposta='0.7.0', erro=None, liberar=None):
        self.resposta, self.erro, self.liberar = resposta, erro, liberar
        self.chamadas = 0

    def __call__(self):
        self.chamadas += 1
        if self.liberar is not None:
            self.liberar.wait(5)
        if self.erro is not None:
            raise self.erro
        return self.resposta


def _verificar(amb, consulta, **kwargs):
    kwargs.setdefault('instalada', '0.6.0')
    kwargs.setdefault('com_uv', True)
    return versao_nova.Verificacao(amb, agora=lambda: AGORA, consultar=consulta, **kwargs)


def test_sem_cache_consulta_uma_vez_grava_e_avisa(amb):
    consulta = ConsultaFalsa('0.7.0')
    verificacao = _verificar(amb, consulta)
    assert verificacao.consultou
    texto = verificacao.resultado(ate=time.monotonic() + 5)
    assert texto == versao_nova.mensagem('0.7.0', '0.6.0', com_uv=True)
    assert consulta.chamadas == 1
    assert versao_nova.ler_cache(amb, AGORA) == '0.7.0'


def test_cache_novo_nao_consulta(amb):
    versao_nova.salvar_cache('0.7.0', amb, AGORA - timedelta(hours=1))
    consulta = ConsultaFalsa()
    verificacao = _verificar(amb, consulta)
    assert not verificacao.consultou
    assert 'uv tool upgrade sapyl' in verificacao.resultado(ate=0)
    assert consulta.chamadas == 0


def test_cache_velho_consulta_de_novo(amb):
    versao_nova.salvar_cache('0.6.5', amb, AGORA - timedelta(days=2))
    consulta = ConsultaFalsa('0.8.0')
    texto = _verificar(amb, consulta).resultado(ate=time.monotonic() + 5)
    assert consulta.chamadas == 1
    assert texto.startswith('Há uma versão nova do SAPyL: 0.8.0')
    assert versao_nova.ler_cache(amb, AGORA) == '0.8.0'


@pytest.mark.parametrize('desligar', ['ambiente', 'configuracao'])
def test_desligado_nao_consulta(amb, desligar):
    if desligar == 'ambiente':
        amb['SAPYL_SEM_AVISO'] = '1'
    else:
        versao_nova.ligar_aviso(False, amb)
    versao_nova.salvar_cache('0.9.0', amb, AGORA)  # nem o cache é usado
    consulta = ConsultaFalsa()
    verificacao = _verificar(amb, consulta)
    assert not verificacao.consultou
    assert verificacao.resultado(ate=0) is None
    assert consulta.chamadas == 0


def test_mesma_versao_ou_instalada_mais_nova_nao_avisa(amb):
    assert _verificar(amb, ConsultaFalsa('0.6.0')).resultado(ate=time.monotonic() + 5) is None
    versao_nova.arquivo_cache(amb).unlink()
    dev = _verificar(amb, ConsultaFalsa('0.6.0'), instalada='0.7.0')
    assert dev.resultado(ate=time.monotonic() + 5) is None


@pytest.mark.parametrize('consulta', [ConsultaFalsa(None), ConsultaFalsa(erro=ValueError('x'))])
def test_falha_na_consulta_nao_avisa_nem_grava(amb, consulta):
    verificacao = _verificar(amb, consulta)
    assert verificacao.resultado(ate=time.monotonic() + 5) is None
    assert not versao_nova.arquivo_cache(amb).exists()


def test_resposta_atrasada_nao_segura_o_menu_mas_fica_guardada(amb):
    liberar = threading.Event()
    consulta = ConsultaFalsa('0.7.0', liberar=liberar)
    verificacao = _verificar(amb, consulta)
    inicio = time.monotonic()
    assert verificacao.resultado(ate=inicio + 0.05) is None
    assert time.monotonic() - inicio < 1
    assert not verificacao.concluida(0)
    liberar.set()
    assert verificacao.concluida(5)
    assert versao_nova.ler_cache(amb, AGORA) == '0.7.0'
    # na próxima execução, o cache responde na hora
    proxima = _verificar(amb, ConsultaFalsa())
    assert not proxima.consultou
    assert proxima.resultado(ate=0) is not None


def test_prazo_ja_passado_nao_espera(amb):
    liberar = threading.Event()
    verificacao = _verificar(amb, ConsultaFalsa(liberar=liberar))
    inicio = time.monotonic()
    assert verificacao.resultado(ate=inicio - 10) is None
    assert time.monotonic() - inicio < 0.5
    liberar.set()
    assert verificacao.concluida(5)


def test_padroes_do_modulo():
    assert versao_nova.URL_PYPI == 'https://pypi.org/pypi/sapyl/json'
    assert versao_nova.ESPERA_MAXIMA == 2.0
    assert versao_nova.INTERVALO == timedelta(hours=24)
    assert Path(versao_nova.arquivo_cache({'SAPYL_CONFIG': '/c'})) == Path('/c/versao.json')
