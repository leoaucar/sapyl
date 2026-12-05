"""Validação R1–R4 da v0.5.0 num terminal de verdade (pty), COM sites reais.

Uso: python validar_sites.py <pasta_temporaria> <python_do_venv>

Rode só com o acordo de quem cuida do projeto. Usa a mesma pasta temporária
(HOME, SAPYL_CONFIG, `xdg-open` falso) de `validar_pasta.py`, mas o
`xdg-open` aqui só anota o que foi aberto. Casas do Acre, palavra
`plano diretor`, sem PDFs:

- R1: projeto novo `r1` com 10 casas; "E agora?" abre a planilha e a pasta.
- R2: coluna `Relevante` acrescentada no .xlsx (2 linhas marcadas, salvo de
  novo pelo LibreOffice), "Atualizar um projeto", só as relevantes.
- R3: autoria e tramitação do `r1`.
- R4: projeto novo `r4` com todas as casas do Acre (das duas listas).
"""

import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

BASE, PYTHON = Path(sys.argv[1]), sys.argv[2]
# validar_pasta lê a pasta, o python e uma pasta antiga (não usada aqui) de sys.argv
sys.argv = [sys.argv[0], str(BASE), PYTHON, '-']
sys.path.insert(0, str(Path(__file__).parent))
import validar_pasta as vp  # noqa: E402

ESPACO, RODANDO = ' ', 30 * 60  # tempo máximo de uma execução
ultimo: vp.Terminal


def xdg_open_que_so_anota() -> None:
    falso = vp.BIN / 'xdg-open'
    falso.write_text(f'#!/bin/sh\necho "$1" >> {vp.ABERTOS}\n', encoding='utf-8')
    falso.chmod(0o755)


def abertos() -> list[str]:
    return vp.ABERTOS.read_text(encoding='utf-8').splitlines() if vp.ABERTOS.exists() else []


def depois(t: vp.Terminal, abrir: bool = False) -> None:
    """Responde não à oferta da autoria (se houver) e, no "E agora?", abre e sai."""
    fim = time.time() + RODANDO
    while time.time() < fim:
        tela = t.tela()
        if 'Buscar agora a autoria' in tela:
            t.escolher('Não')
        if 'E agora?' in t.tela():
            break
        t.ler(2)
    t.esperar('E agora?', 5)
    if abrir:
        t.escolher('Abrir a planilha do resultado')
        t.esperar('E agora?')
        t.escolher('Abrir a pasta do resultado')
        t.esperar('E agora?')
    t.escolher('Sair')


def novo(nome: str, quantas: str, primeiro: bool) -> int:
    t = vp.Terminal(f'{nome}: projeto novo, AC, {quantas}', vp.BASE)
    if primeiro:
        t.esperar('Onde o SAPyL deve guardar os seus arquivos?')
        t.escolher('Usar esta pasta')
    t.esperar('O que você quer fazer?')
    t.escolher('Novo projeto')
    t.esperar('De onde vêm as palavras-chave?')
    t.escolher('Digitar as palavras agora')
    t.esperar('Busca 1')
    t.enviar('plano diretor' + vp.ENTER, 'plano diretor')
    t.esperar('Busca 2')
    t.enviar(vp.ENTER, 'fim das palavras')
    t.esperar('Nome do projeto')
    t.enviar(nome + vp.ENTER, nome)
    t.esperar('Em quais estados buscar?')
    t.apontar(' AC')
    t.enviar(ESPACO, 'marca AC')
    t.enviar(vp.ENTER, 'confirma estados')
    t.esperar('Quantas casas?')
    t.escolher(quantas)
    t.esperar('Baixar os textos originais')
    t.escolher('Não')
    t.esperar('Cancelar')
    t.escolher('Começar')
    depois(t, abrir=primeiro)
    global ultimo
    ultimo = t
    return t.fim()


def marcar_relevantes(planilha: Path) -> None:
    """Como uma pessoa faria: coluna Relevante com 2 linhas marcadas, salva pelo LibreOffice."""
    livro = load_workbook(planilha)
    folha = livro.active
    coluna = folha.max_column + 1
    folha.cell(1, coluna, 'Relevante')
    folha.cell(2, coluna, 'x')
    folha.cell(3, coluna, 'x')
    editada = planilha.with_name('editada.xlsx')
    livro.save(editada)
    saida = BASE / 'lo'
    subprocess.run(
        [
            'soffice',
            f'-env:UserInstallation=file://{BASE}/perfil_lo',
            '--headless',
            '--convert-to',
            'xlsx:Calc MS Excel 2007 XML',
            '--outdir',
            str(saida),
            str(editada),
        ],
        check=True,
        capture_output=True,
        timeout=180,
    )
    editada.unlink()
    (saida / 'editada.xlsx').replace(planilha)  # salva por cima, mais nova que o .csv


def r2() -> int:
    t = vp.Terminal('R2: atualizar só as relevantes', vp.BASE)
    t.esperar('O que você quer fazer?')
    t.escolher('Atualizar um projeto')
    t.esperar('r1 —')
    t.escolher('r1 —')
    t.esperar('Atualizar só as matérias marcadas')
    t.escolher('Sim')
    t.esperar('Baixar os textos originais')
    t.escolher('Não')
    t.esperar('Cancelar')
    t.escolher('Continuar')
    depois(t)
    return t.fim()


def r3() -> int:
    t = vp.Terminal('R3: autoria e tramitação', vp.BASE)
    t.esperar('O que você quer fazer?')
    t.escolher('Autoria e tramitação')
    t.esperar('De onde vêm as matérias?')
    t.escolher('r1 —')
    t.esperar('Cancelar')
    t.escolher('Continuar')
    depois(t)
    return t.fim()


if __name__ == '__main__':
    vp.preparar()
    xdg_open_que_so_anota()
    pasta = vp.CASA / 'Documentos' / 'SAPyL'
    projeto = pasta / 'r1_proj'

    codigo = novo('r1', 'Teste com 10', primeiro=True)
    topo = sorted(p.name for p in projeto.iterdir())
    xlsx = projeto / 'r1_resultado_final.xlsx'
    resumo = 'r1_resultado_final.xlsx' in vp.ANSI.sub('', ultimo.bruto)
    vp.conferir(
        'R1',
        codigo == 0
        and topo == ['dados_internos', 'r1_resultado_final.csv', 'r1_resultado_final.xlsx']
        and abertos() == [str(xlsx), str(projeto)]
        and resumo,
        f'código={codigo} topo={topo} abertos={abertos()} resumo={resumo} '
        f'linhas={len(pd.read_excel(xlsx))}',
    )

    marcar_relevantes(xlsx)
    codigo = r2()
    [novo_xlsx] = projeto.glob('r1_resultado_final_ATUALIZADO_*.xlsx')
    atualizada = pd.read_excel(novo_xlsx, dtype=str)
    vp.conferir(
        'R2',
        codigo == 0 and 'Relevante' in atualizada.columns and len(atualizada) == 2,
        f'código={codigo} arquivo={novo_xlsx.name} linhas={len(atualizada)} '
        f'colunas_extra={[c for c in atualizada.columns if c == "Relevante"]}',
    )

    codigo = r3()
    topo = sorted(p.name for p in projeto.iterdir())
    internos = sorted(p.name for p in (projeto / 'dados_internos').iterdir())
    saidas = [n for n in topo if 'autoria' in n]
    vp.conferir(
        'R3',
        codigo == 0
        and sorted(n.rsplit('.', 1)[1] for n in saidas) == ['csv', 'xlsx']
        and any('autoria' in n for n in internos),
        f'código={codigo} topo={topo} internos={internos}',
    )

    codigo = novo('r4', 'Todas as casas', primeiro=False)
    casas = pd.read_csv(pasta / 'r4_proj' / 'dados_internos' / 'casas_resultado.csv', dtype=str)
    vp.conferir('R4', codigo == 0, f'código={codigo} casas={len(casas)}')
    print('\n'.join(f'{i}: {"OK" if ok else "FALHOU"}  {d}' for i, ok, d in vp.resultados))
