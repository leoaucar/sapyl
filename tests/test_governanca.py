"""Fatos repetidos em vários documentos, que não podem divergir (FR-11 da governança)."""

import ast
import re
from pathlib import Path

from sapyl import __version__

RAIZ = Path(__file__).resolve().parent.parent
SECAO = re.compile(r'^## \[(?P<nome>[^\]]+)\](?: - (?P<data>\d{4}-\d{2}-\d{2}))?\s*$', re.M)
NAO_LANCADO = 'Não lançado'


def _numero(versao):
    return tuple(int(p) for p in versao.split('.'))


def test_versao_do_pacote_e_a_mais_nova_do_changelog():
    secoes = [(m['nome'], m['data']) for m in SECAO.finditer(_ler('CHANGELOG.md'))]
    assert secoes[0] == (NAO_LANCADO, None), 'a primeira seção é "## [Não lançado]"'
    versoes = secoes[1:]
    assert versoes, 'nenhuma versão no CHANGELOG.md'
    assert versoes[0][0] == __version__, (
        f'sapyl/__init__.py diz {__version__}, o CHANGELOG.md começa em {versoes[0][0]}'
    )
    assert all(data for _, data in versoes), 'toda versão lançada tem data'
    numeros = [_numero(nome) for nome, _ in versoes]
    assert numeros == sorted(numeros, reverse=True), 'versões da mais nova para a mais antiga'
    datas = [data for _, data in versoes]
    assert datas == sorted(datas, reverse=True)


def _camadas_do_teste():
    arvore = ast.parse(_ler('tests/test_camadas.py'))
    for no in arvore.body:
        if isinstance(no, ast.Assign) and any(
            isinstance(alvo, ast.Name) and alvo.id == 'CAMADAS' for alvo in no.targets
        ):
            return [set(ast.literal_eval(conjunto)) for conjunto in no.value.elts]
    raise AssertionError('CAMADAS não encontrada em tests/test_camadas.py')


def _camadas_do_agents():
    texto = _ler('AGENTS.md')
    inicio = texto.index('**Layers**')
    fim = texto.index('\n- ', inicio)
    trechos = re.findall(r'`([a-z_]+(?:/[a-z_]+)*)`', texto[inicio:fim])
    return [set(trecho.split('/')) for trecho in trechos]


def test_camadas_do_agents_iguais_as_do_teste():
    assert _camadas_do_agents() == _camadas_do_teste()


def test_versao_da_constituicao_igual_ao_registro():
    texto = _ler('specs/constitution.md')
    [cabecalho] = re.findall(r'^- \*\*Version:\*\* (\d+\.\d+\.\d+)$', texto, re.M)
    registro = re.findall(r'^\| (\d+\.\d+\.\d+) \| (\d{4}-\d{2}-\d{2}) \|', texto, re.M)
    assert registro, 'registro de emendas vazio'
    assert [_numero(v) for v, _ in registro] == sorted(_numero(v) for v, _ in registro)
    assert registro[-1][0] == cabecalho, (
        f'cabeçalho {cabecalho}, última emenda registrada {registro[-1][0]}'
    )
    [emenda] = re.findall(r'^- \*\*Last amended:\*\* (\d{4}-\d{2}-\d{2})$', texto, re.M)
    assert emenda == registro[-1][1]


def _ler(caminho):
    return (RAIZ / caminho).read_text(encoding='utf-8')
