"""Comando `sapyl`, `python -m sapyl` e o atalho `programa.py` (FR-2, TR-5)."""

import re
import subprocess
import sys
from pathlib import Path

from sapyl import __version__
from sapyl.interface.principal import executar

RAIZ = Path(__file__).resolve().parent.parent


def test_executar_version(capsys):
    assert executar(['--version']) == 0
    assert capsys.readouterr().out.strip() == f'sapyl {__version__}'


def test_executar_argumento_desconhecido_mostra_o_uso(capsys):
    assert executar(['--qualquer']) == 2
    assert 'Uso: sapyl' in capsys.readouterr().out


def _rodar(*comando):
    # processo separado: não herda o bloqueio de rede do conftest, mas
    # `--version` sai antes de qualquer pergunta ou requisição
    return subprocess.run(
        [sys.executable, *comando, '--version'],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_python_m_sapyl_version():
    resultado = _rodar('-m', 'sapyl')
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.strip() == f'sapyl {__version__}'


def test_programa_py_version():
    resultado = _rodar('programa.py')
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.strip() == f'sapyl {__version__}'


# --- Workflow de publicação (FR-4, FR-5) ---------------------------------------

PUBLICAR = (RAIZ / '.github' / 'workflows' / 'publicar.yml').read_text(encoding='utf-8')


def _jobs(texto):
    """{nome: texto} de cada job (linhas com dois espaços de recuo depois de `jobs:`)."""
    corpo = texto.split('\njobs:\n', 1)[1]
    partes = re.split(r'^  ([\w-]+):\n', corpo, flags=re.M)
    return dict(zip(partes[1::2], partes[2::2], strict=True))


def test_publicar_tem_os_tres_jobs():
    assert set(_jobs(PUBLICAR)) == {'construir', 'pypi', 'testpypi'}


def test_publicar_dispara_na_release_e_a_mao():
    cabecalho = PUBLICAR.split('\njobs:\n', 1)[0]
    assert re.search(r'^  release:\n    types: \[published\]$', cabecalho, re.M)
    assert re.search(r'^  workflow_dispatch:$', cabecalho, re.M)
    assert 'options: [testpypi]' in cabecalho
    assert re.search(r'^permissions:\n  contents: read$', cabecalho, re.M)


def test_pypi_so_na_release_e_testpypi_so_a_mao():
    jobs = _jobs(PUBLICAR)
    assert "if: github.event_name == 'release'" in jobs['pypi']
    assert 'name: pypi\n' in jobs['pypi']
    assert 'repository-url' not in jobs['pypi']
    assert "if: github.event_name == 'workflow_dispatch'" in jobs['testpypi']
    assert 'name: testpypi\n' in jobs['testpypi']
    assert 'repository-url: https://test.pypi.org/legacy/' in jobs['testpypi']
    for nome in ('pypi', 'testpypi'):
        assert 'needs: construir' in jobs[nome]
        assert 'pypa/gh-action-pypi-publish@release/v1' in jobs[nome]
        assert 'password' not in jobs[nome] and 'secrets.' not in jobs[nome]


def test_so_os_jobs_de_envio_tem_id_token():
    jobs = _jobs(PUBLICAR)
    assert 'id-token' not in PUBLICAR.split('\njobs:\n', 1)[0]
    assert 'id-token' not in jobs['construir']
    for nome in ('pypi', 'testpypi'):
        assert 'permissions:\n      id-token: write' in jobs[nome]


def test_construir_confere_a_tag_com_a_versao_do_pacote():
    construir = _jobs(PUBLICAR)['construir']
    passo = construir.split('- name: Conferir a versão com a tag', 1)[1].split('- name:', 1)[0]
    assert "if: github.event_name == 'release'" in passo
    assert 'sapyl/__init__.py' in passo
    assert 'test "${GITHUB_REF_NAME}" = "v${VERSAO}"' in passo


def test_construir_faz_a_versao_dev_so_no_ensaio():
    construir = _jobs(PUBLICAR)['construir']
    passo = construir.split('- name: Versão de ensaio para o TestPyPI', 1)[1].split('- name:', 1)[0]
    assert "if: github.event_name == 'workflow_dispatch'" in passo
    assert '.dev${GITHUB_RUN_NUMBER}' in passo


def test_construir_confere_o_pacote_antes_de_enviar():
    construir = _jobs(PUBLICAR)['construir']
    for trecho in (
        'uv build',
        'uvx twine check --strict dist/*',
        'uv tool install --python 3.12 dist/*.whl',
        'sapyl" --version',
        'actions/upload-artifact@',
    ):
        assert trecho in construir, trecho
