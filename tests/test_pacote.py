"""Metadados do pacote, conteúdo da sdist e o README como página do PyPI (FR-1 a FR-3).

Lê os arquivos como texto (o Python 3.10 não tem `tomllib`). A construção do
pacote e o `twine check --strict` rodam no CI (`publicar.yml`).
"""

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PYPROJECT = (RAIZ / 'pyproject.toml').read_text(encoding='utf-8')
README = (RAIZ / 'README.md').read_text(encoding='utf-8')

CLASSIFICADORES = [
    'Development Status :: 4 - Beta',
    'Environment :: Console',
    'Intended Audience :: Science/Research',
    'Natural Language :: Portuguese (Brazilian)',
    'Operating System :: OS Independent',
    'Programming Language :: Python :: 3',
    *(f'Programming Language :: Python :: 3.{n}' for n in range(10, 15)),
    'Topic :: Scientific/Engineering :: Information Analysis',
    'Topic :: Sociology',
]


def _bloco(nome):
    """Linhas da tabela `[nome]` do pyproject.toml, até a próxima tabela."""
    achado = re.search(rf'^\[{re.escape(nome)}\]\n(.*?)(?=^\[|\Z)', PYPROJECT, re.M | re.S)
    assert achado, f'[{nome}] não encontrado'
    return achado.group(1)


def test_nome_python_minimo_e_licenca():
    projeto = _bloco('project')
    assert re.search(r'^name = "sapyl"$', projeto, re.M)
    assert re.search(r'^requires-python = ">=3\.10"$', projeto, re.M)
    assert re.search(r'^license = "AGPL-3\.0-only"$', projeto, re.M)
    assert re.search(r'^readme = "README\.md"$', projeto, re.M)
    # PEP 639: com a expressão SPDX, nenhum classificador de licença
    assert 'License ::' not in PYPROJECT


def test_classificadores():
    for classificador in CLASSIFICADORES:
        assert f'"{classificador}"' in _bloco('project'), classificador


def test_palavras_chave():
    linha = re.search(r'^keywords = \[(.*)\]$', _bloco('project'), re.M)
    assert linha
    for palavra in ('sapl', 'interlegis', 'legislativo', 'câmaras municipais', 'raspador'):
        assert f'"{palavra}"' in linha.group(1)


def test_enderecos_do_projeto():
    urls = _bloco('project.urls')
    for chave, endereco in [
        ('Pagina', 'https://leoaucar.github.io/sapyl/'),
        ('Repositorio', 'https://github.com/leoaucar/sapyl'),
        ('Mudancas', 'https://github.com/leoaucar/sapyl/blob/main/CHANGELOG.md'),
        ('Problemas', 'https://github.com/leoaucar/sapyl/issues'),
    ]:
        assert f'{chave} = "{endereco}"' in urls


def test_manifest_deixa_a_sdist_pequena():
    linhas = (RAIZ / 'MANIFEST.in').read_text(encoding='utf-8').splitlines()
    assert 'include AUTHORS.md CHANGELOG.md' in linhas
    for pasta in ('tests', 'specs', 'docs', 'Visual_Identity'):
        assert f'prune {pasta}' in linhas


def test_readme_sem_links_relativos_para_arquivos_do_repositorio():
    # No PyPI só funcionam links absolutos; as âncoras da própria página continuam
    alvos = re.findall(r'\]\(([^)\s]+)\)', README)
    relativos = [a for a in alvos if not a.startswith(('https://', 'http://', '#', 'mailto:'))]
    assert relativos == []
    assert 'https://github.com/leoaucar/sapyl/blob/main/AUTHORS.md' in README
