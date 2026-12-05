"""Validação M1–M8 da v0.5.0 num terminal de verdade (pty), sem sites reais.

Uso: python validar_pasta.py <pasta_temporaria> <python_do_venv> <copia_de_pasta_antiga>

Tudo acontece dentro de <pasta_temporaria>: HOME (com `XDG_DOCUMENTS_DIR`
apontando para ~/Documentos), as configurações (SAPYL_CONFIG) e um
`xdg-open` falso que só anota o que o programa pediu para abrir (e, para uma
planilha, escreve uma palavra-chave nela, como se a pessoa tivesse
preenchido). Cada passo espera o texto na tela antes de mandar teclas; nada
chega aos sites do SAPL (a retomada da pasta antiga é cancelada na
confirmação).
"""

import fcntl
import json
import os
import pty
import re
import select
import shutil
import signal
import struct
import sys
import termios
import time
from pathlib import Path

BASE, PYTHON, ANTIGA = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
CASA = BASE / 'home'
CONFIG = BASE / 'config'
BIN = BASE / 'bin'
ABERTOS = BASE / 'abertos.txt'
SAIDA = BASE / 'validacao.log'
BAIXO, ENTER, CTRL_C = '\x1b[B', '\r', '\x03'
ANSI = re.compile(r'\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b[()][0-9A-Za-z]|\x1b[=>]')
resultados: list[tuple[str, bool, str]] = []


def log(texto: str) -> None:
    with open(SAIDA, 'a', encoding='utf-8') as arquivo:
        arquivo.write(texto + '\n')


def conferir(id_: str, ok: bool, detalhe: str = '') -> None:
    resultados.append((id_, ok, detalhe))
    log(f'[{"OK" if ok else "FALHOU"}] {id_} {detalhe}')


def preparar() -> None:
    (CASA / '.config').mkdir(parents=True, exist_ok=True)
    (CASA / '.config' / 'user-dirs.dirs').write_text(
        'XDG_DOCUMENTS_DIR="$HOME/Documentos"\n', encoding='utf-8'
    )
    (CASA / 'Documentos').mkdir(exist_ok=True)
    CONFIG.mkdir(exist_ok=True)
    BIN.mkdir(exist_ok=True)
    falso = BIN / 'xdg-open'
    falso.write_text(
        '#!/bin/sh\n'
        f'echo "$1" >> {ABERTOS}\n'
        'case "$1" in *.xlsx) '
        f'{PYTHON} -c "import sys, pandas as pd; '
        "pd.DataFrame({'Palavras': ['plano diretor']}).to_excel(sys.argv[1], index=False)\" "
        '"$1.tmp.xlsx" && mv "$1.tmp.xlsx" "$1";; esac\n',
        encoding='utf-8',
    )
    falso.chmod(0o755)


class Terminal:
    def __init__(self, nome: str, pasta: Path) -> None:
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.chdir(pasta)
            os.environ.update(
                HOME=str(CASA),
                SAPYL_CONFIG=str(CONFIG),
                PATH=f'{BIN}:{os.environ["PATH"]}',
                TERM='xterm-256color',
                COLUMNS='120',
                LINES='40',
            )
            os.environ.pop('SAPYL_PASTA', None)
            os.execv(PYTHON, [PYTHON, '-m', 'sapyl'])
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack('HHHH', 40, 120, 0, 0))
        self.bruto = ''
        self.marca = 0
        log(f'\n===== {nome} =====')

    def ler(self, segundos: float) -> bool:
        fim = time.time() + segundos
        while time.time() < fim:
            r, _, _ = select.select([self.fd], [], [], 0.1)
            if not r:
                continue
            try:
                dados = os.read(self.fd, 65536).decode('utf-8', 'replace')
            except OSError:
                return False
            if '\x1b[6n' in dados:
                os.write(self.fd, b'\x1b[1;1R')
            self.bruto += dados
        return True

    def tela(self, desde: int | None = None) -> str:
        return ANSI.sub('', self.bruto[self.marca if desde is None else desde :])

    def esperar(self, texto: str, segundos: float = 30) -> None:
        fim = time.time() + segundos
        while time.time() < fim:
            if texto in self.tela():
                return
            if not self.ler(0.3):
                break
        log(f'!! não apareceu: {texto!r}\n{self.tela()[-3000:]}')
        self.matar()
        raise SystemExit(f'não apareceu: {texto!r}')

    def enviar(self, teclas: str, descricao: str) -> None:
        log(f'>> {descricao}')
        self.marca = len(self.bruto)
        os.write(self.fd, teclas.encode())
        self.ler(0.6)

    def apontar(self, alvo: str, maximo: int = 30) -> None:
        for _ in range(maximo):
            linhas = [
                linha for linha in self.tela(len(self.bruto) - 4000).splitlines() if '»' in linha
            ]
            if linhas and alvo in linhas[-1]:
                return
            os.write(self.fd, BAIXO.encode())
            self.ler(0.3)
        self.matar()
        raise SystemExit(f'cursor não chegou em {alvo!r}')

    def escolher(self, alvo: str) -> None:
        self.apontar(alvo)
        self.enviar(ENTER, alvo)

    def matar(self) -> None:
        try:
            os.kill(self.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    def fim(self, segundos: float = 20) -> int:
        self.ler(1)
        fim = time.time() + segundos
        while time.time() < fim:
            pid, status = os.waitpid(self.pid, os.WNOHANG)
            if pid:
                log(self.tela(0)[-4000:])
                return os.waitstatus_to_exitcode(status)
            self.ler(0.3)
        self.matar()
        return -1


def m1_m2() -> Path:
    padrao = CASA / 'Documentos' / 'SAPyL'
    t = Terminal('M1: primeiro uso', BASE)
    t.esperar('Onde o SAPyL deve guardar os seus arquivos?')
    sugerida = str(padrao) in t.tela(0)
    t.escolher('Usar esta pasta')
    t.esperar('O que você quer fazer?')
    titulo = f'Pasta de trabalho: {padrao}' in t.tela(0)
    t.escolher('Sair')
    codigo = t.fim()
    arquivos = sorted(p.name for p in padrao.iterdir()) if padrao.is_dir() else []
    conferir(
        'M1',
        sugerida
        and titulo
        and codigo == 0
        and arquivos == ['LEIA-ME.txt', 'dados_internos', 'exemplos', 'palavras_chave.xlsx'],
        f'sugerida={sugerida} titulo={titulo} código={codigo} arquivos={arquivos}',
    )
    outra = BASE / 'outra_pasta'
    outra.mkdir(exist_ok=True)
    t = Terminal('M2: de novo, de outra pasta', outra)
    t.esperar('O que você quer fazer?')
    sem_pergunta = 'Onde o SAPyL deve guardar' not in t.tela(0)
    titulo = f'Pasta de trabalho: {padrao}' in t.tela(0)
    t.escolher('Sair')
    conferir('M2', sem_pergunta and titulo and t.fim() == 0, f'título={titulo}')
    return padrao


def m3_m4(padrao: Path) -> Path:
    nova = BASE / 'segunda' / 'SAPyL'
    t = Terminal('M3/M4: opção Pasta de trabalho', BASE)
    t.esperar('O que você quer fazer?')
    t.escolher('Pasta de trabalho')
    t.esperar('O que fazer?')
    t.escolher('Abrir a pasta')
    t.esperar('O que fazer?')
    aberta = ABERTOS.is_file() and str(padrao) in ABERTOS.read_text(encoding='utf-8')
    conferir('M3', aberta, f'abertos={ABERTOS.read_text() if ABERTOS.exists() else ""!r}')
    t.escolher('Usar outra pasta')
    t.esperar('Caminho da pasta')
    t.enviar(str(nova) + ENTER, 'caminho novo')
    t.esperar('O que você quer fazer?')
    pronto = 'Pronto.' in t.tela(0)
    t.escolher('Sair')
    t.fim()
    t = Terminal('M4: começa na pasta nova', BASE)
    t.esperar('O que você quer fazer?')
    titulo = f'Pasta de trabalho: {nova}' in t.tela(0)
    t.escolher('Sair')
    t.fim()
    guardada = json.loads((CONFIG / 'config.json').read_text())['pasta_de_trabalho']
    conferir(
        'M4',
        pronto and titulo and (nova / 'palavras_chave.xlsx').is_file() and guardada == str(nova),
        f'pronto={pronto} titulo={titulo} guardada={guardada}',
    )
    return nova


def m5_m6(pasta: Path) -> None:
    t = Terminal('M5: planilha vazia, abrir e ler de novo', BASE)
    t.esperar('O que você quer fazer?')
    t.escolher('Novo projeto')
    t.esperar('De onde vêm as palavras-chave?')
    tela = ' '.join(t.tela().split())  # a mensagem longa quebra em várias linhas
    log(t.tela())
    explica = 'não tem nenhuma palavra-chave' in tela
    sem_usar = 'Usar a planilha' not in tela
    t.escolher('Abrir a planilha de palavras-chave')
    t.esperar('Preencha a coluna Palavras')
    # o xdg-open falso "preenche" a planilha em segundo plano: espera ele acabar
    planilha = pasta / 'palavras_chave.xlsx'
    antes = planilha.stat().st_mtime_ns
    fim = time.time() + 30
    while planilha.stat().st_mtime_ns == antes and time.time() < fim:
        t.ler(0.3)
    t.enviar(ENTER, 'Enter depois de "preencher"')
    t.esperar('Usar a planilha (1 busca)')
    lista = '1. plano diretor' in t.tela()
    abriu = str(pasta / 'palavras_chave.xlsx') in ABERTOS.read_text(encoding='utf-8')
    t.escolher('← Voltar')
    t.esperar('O que você quer fazer?')
    t.escolher('Sair')
    conferir(
        'M5',
        explica and sem_usar and abriu and lista and t.fim() == 0,
        f'explica={explica} sem_usar={sem_usar} abriu={abriu} lista={lista}',
    )

    t = Terminal('M6: digitar, com < e linha vazia', BASE)
    t.esperar('O que você quer fazer?')
    t.escolher('Novo projeto')
    t.esperar('De onde vêm as palavras-chave?')
    t.escolher('Digitar as palavras agora')
    t.esperar('Busca 1')
    t.enviar('<' + ENTER, '< volta')
    t.esperar('De onde vêm as palavras-chave?')
    t.escolher('Digitar as palavras agora')
    t.esperar('Busca 1')
    t.enviar('lei orgânica' + ENTER, 'busca 1')
    t.esperar('Busca 2')
    t.enviar('orçamento, emenda impositiva' + ENTER, 'busca 2')
    t.esperar('Busca 3')
    t.enviar(ENTER, 'linha vazia termina')
    t.esperar('Nome do projeto')
    juntos = 'orçamento + emenda impositiva (juntos na mesma matéria)' in t.tela(0)
    t.enviar(ENTER, 'nome vazio = ← Voltar (às palavras)')
    t.esperar('De onde vêm as palavras-chave?')
    t.escolher('← Voltar')
    t.esperar('O que você quer fazer?')
    t.escolher('Sair')
    projetos = list(pasta.glob('*_proj'))
    conferir('M6', juntos and t.fim() == 0 and not projetos, f'juntos={juntos} projetos={projetos}')


def m7() -> None:
    copia = BASE / 'antiga'
    shutil.copytree(ANTIGA, copia)
    t = Terminal('M7: pasta antiga (arquivos_csv/)', copia)
    t.esperar('O que você quer fazer?')
    antigo = 'formato antigo: arquivos_csv/' in t.tela(0)
    t.escolher('Retomar um projeto')
    t.esperar('Qual projeto retomar?')
    t.ler(1)
    lista = t.tela()
    t.escolher('v04 —')
    t.esperar('Continuar este projeto?')
    t.escolher('Cancelar')
    codigo = t.fim()
    sem_internos = not (copia / 'v04_proj' / 'dados_internos').exists()
    conferir(
        'M7',
        antigo and 'v04 — ' in lista and codigo == 0 and sem_internos,
        f'antigo={antigo} código={codigo} sem_internos={sem_internos} lista={lista[-300:]!r}',
    )


def m8() -> None:
    (CONFIG / 'config.json').write_text('{', encoding='utf-8')
    t = Terminal('M8: configurações estragadas', BASE)
    t.esperar('Onde o SAPyL deve guardar os seus arquivos?')
    t.escolher('Sair')
    codigo = t.fim()
    conferir('M8', codigo == 0 and 'Traceback' not in t.tela(0), f'código={codigo}')


if __name__ == '__main__':
    preparar()
    padrao = m1_m2()
    nova = m3_m4(padrao)
    m5_m6(nova)
    m7()
    m8()
    log('\n===== resultados =====')
    for id_, ok, detalhe in resultados:
        log(f'{id_}: {"OK" if ok else "FALHOU"}  {detalhe}')
    print('\n'.join(f'{i}: {"OK" if ok else "FALHOU"}  {d}' for i, ok, d in resultados))
