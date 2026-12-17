#!/usr/bin/env python3
"""Baixador de Mídias — CLI para baixar arquivos de URLs diretas autorizadas.

Baixa mídia/arquivos de URLs DIRETAS (http, https ou file) que você tem
direito de baixar — conteúdo próprio, autorizado ou livre — organizando em
pastas por tipo e registrando metadados (nome, tamanho, hash SHA-256, data)
em ``metadados.json``. Suporta lote a partir de arquivo e retomada simples.

Limite honesto: esta ferramenta NÃO extrai mídia de páginas de vídeo/redes
sociais nem burla proteções, paywalls ou DRM. Ela só baixa o arquivo que a
URL direta aponta, respeitando direitos autorais e os termos de cada site.

Somente biblioteca padrão do Python 3. Nenhuma dependência externa.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ESQUEMAS_PERMITIDOS = {"http", "https", "file"}

CATEGORIAS = {
    "imagens": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"},
    "videos": {".mp4", ".mkv", ".webm", ".mov", ".avi"},
    "audios": {".mp3", ".wav", ".ogg", ".flac", ".m4a"},
    "documentos": {".pdf", ".txt", ".md", ".doc", ".docx", ".odt", ".epub"},
}

AVISO_DIREITOS = (
    "DIREITOS AUTORAIS: baixe somente conteúdo próprio, autorizado ou livre, "
    "respeitando os termos de uso de cada site. Esta ferramenta baixa apenas "
    "URLs diretas e não burla proteções, paywalls ou DRM."
)


def categoria_do_arquivo(nome: str) -> str:
    """Classifica o arquivo pela extensão para organizar em pastas."""
    extensao = Path(nome).suffix.lower()
    for categoria, extensoes in CATEGORIAS.items():
        if extensao in extensoes:
            return categoria
    return "outros"


def nome_seguro(url: str) -> str:
    """Extrai um nome de arquivo seguro a partir da URL direta."""
    caminho = urllib.parse.urlparse(url).path
    nome = urllib.parse.unquote(Path(caminho).name).strip()
    nome = re.sub(r"[^A-Za-z0-9._-]+", "_", nome).strip("._")
    if not nome:
        nome = "download.bin"
    elif "." not in nome:
        # Sem extensão no nome: tenta adivinhar depois pelo Content-Type.
        pass
    return nome


def validar_url(url: str) -> str:
    """Valida a URL; só http/https/file são aceitos."""
    partes = urllib.parse.urlparse(url.strip())
    if partes.scheme.lower() not in ESQUEMAS_PERMITIDOS:
        raise ValueError(
            f"URL não suportada: {url!r}. Use uma URL direta http://, "
            "https:// ou file:// de um arquivo que você pode baixar."
        )
    if partes.scheme.lower() in {"http", "https"} and not partes.netloc:
        raise ValueError(f"URL sem servidor: {url!r}")
    return url.strip()


def _destino_livre(pasta: Path, nome: str) -> Path:
    """Evita sobrescrever: foto.jpg -> foto-1.jpg -> foto-2.jpg ..."""
    destino = pasta / nome
    if not destino.exists():
        return destino
    base, extensao = Path(nome).stem, Path(nome).suffix
    contador = 1
    while (pasta / f"{base}-{contador}{extensao}").exists():
        contador += 1
    return pasta / f"{base}-{contador}{extensao}"


def baixar_url(url: str, pasta_base: str | Path, organizar: bool = True,
               retomar: bool = False, timeout: float = 30.0,
               abrir=urllib.request.urlopen) -> dict:
    """Baixa uma URL direta e retorna os metadados do arquivo baixado.

    Retomada simples: com ``retomar=True`` e um arquivo parcial já existente
    no destino, pede o restante ao servidor via cabeçalho Range (http/https);
    se o servidor não aceitar, baixa do zero sobrescrevendo o parcial.
    """
    url = validar_url(url)
    nome = nome_seguro(url)
    categoria = categoria_do_arquivo(nome)
    pasta = Path(pasta_base) / categoria if organizar else Path(pasta_base)
    pasta.mkdir(parents=True, exist_ok=True)

    if retomar:
        destino = pasta / nome  # retoma/sobrescreve o mesmo arquivo
    else:
        destino = _destino_livre(pasta, nome)

    ja_baixado = destino.stat().st_size if (retomar and destino.exists()) else 0
    requisicao = urllib.request.Request(
        url, headers={"User-Agent": "baixador-de-midias/1.0 (uso autorizado)"}
    )
    if ja_baixado and url.lower().startswith(("http://", "https://")):
        requisicao.add_header("Range", f"bytes={ja_baixado}-")

    hash_sha256 = hashlib.sha256()
    if ja_baixado:
        # O hash precisa cobrir o arquivo inteiro, inclusive a parte antiga.
        with destino.open("rb") as parcial:
            for bloco in iter(lambda: parcial.read(65536), b""):
                hash_sha256.update(bloco)

    tipo_conteudo = None
    tamanho = ja_baixado
    with abrir(requisicao, timeout=timeout) as resposta:
        cabecalhos = getattr(resposta, "headers", None)
        if cabecalhos is not None:
            tipo_conteudo = cabecalhos.get_content_type() \
                if hasattr(cabecalhos, "get_content_type") \
                else cabecalhos.get("Content-Type")
        status = getattr(resposta, "status", 200)
        retomando = bool(ja_baixado) and status == 206
        if ja_baixado and not retomando:
            # Servidor ignorou o Range: recomeça do zero.
            hash_sha256 = hashlib.sha256()
            tamanho = 0
        modo = "ab" if retomando else "wb"
        with destino.open(modo) as arquivo:
            for bloco in iter(lambda: resposta.read(65536), b""):
                arquivo.write(bloco)
                hash_sha256.update(bloco)
                tamanho += len(bloco)

    if "." not in destino.name and tipo_conteudo:
        extensao = mimetypes.guess_extension(tipo_conteudo.split(";")[0].strip())
        if extensao:
            novo = _destino_livre(pasta, destino.name + extensao) \
                if not retomar else pasta / (destino.name + extensao)
            destino.rename(novo)
            destino = novo
            categoria = categoria_do_arquivo(destino.name)

    return {
        "url": url,
        "nome": destino.name,
        "arquivo": str(destino.relative_to(Path(pasta_base)))
        if destino.is_relative_to(Path(pasta_base)) else str(destino),
        "categoria": categoria,
        "tamanho_bytes": tamanho,
        "sha256": hash_sha256.hexdigest(),
        "tipo_conteudo": tipo_conteudo,
        "baixado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def registrar_metadados(pasta_base: str | Path, novos: list[dict]) -> Path:
    """Acrescenta/atualiza registros em <pasta_base>/metadados.json."""
    pasta = Path(pasta_base)
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo = pasta / "metadados.json"
    registros: list[dict] = []
    if arquivo.exists():
        try:
            registros = json.loads(arquivo.read_text(encoding="utf-8"))
            if not isinstance(registros, list):
                registros = []
        except json.JSONDecodeError:
            registros = []
    for novo in novos:
        registros = [r for r in registros
                     if not (r.get("url") == novo["url"]
                             and r.get("arquivo") == novo["arquivo"])]
        registros.append(novo)
    arquivo.write_text(json.dumps(registros, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    return arquivo


def ler_lote(caminho: str | Path) -> list[str]:
    """Lê URLs de um arquivo (uma por linha; '#' comenta; vazias ignoradas)."""
    urls = []
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#"):
            urls.append(linha)
    return urls


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="baixador-de-midias",
        description=(
            "Baixa arquivos de URLs diretas autorizadas (http/https/file), "
            "organiza em pastas por tipo e salva metadados com hash SHA-256."
        ),
        epilog=AVISO_DIREITOS,
    )
    parser.add_argument("urls", nargs="*",
                        help="URL(s) direta(s) do(s) arquivo(s) a baixar")
    parser.add_argument("--lote", metavar="ARQUIVO",
                        help="arquivo texto com uma URL por linha")
    parser.add_argument("--destino", default="downloads", metavar="PASTA",
                        help="pasta de destino (padrão: downloads)")
    parser.add_argument("--sem-organizar", action="store_true",
                        help="não separar em subpastas por tipo de arquivo")
    parser.add_argument("--retomar", action="store_true",
                        help="retoma download parcial existente (Range HTTP) "
                             "em vez de criar arquivo novo")
    parser.add_argument("--timeout", type=float, default=30.0,
                        metavar="SEGUNDOS",
                        help="timeout de cada download (padrão: 30)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = criar_parser().parse_args(argv)
    urls = list(args.urls)
    if args.lote:
        try:
            urls.extend(ler_lote(args.lote))
        except OSError as erro:
            print(f"Erro ao ler o lote: {erro}", file=sys.stderr)
            return 2
    if not urls:
        print("Nenhuma URL informada. Passe URLs ou use --lote ARQUIVO. "
              "Veja --help.", file=sys.stderr)
        return 2

    baixados, falhas = [], 0
    for url in urls:
        try:
            meta = baixar_url(url, args.destino,
                              organizar=not args.sem_organizar,
                              retomar=args.retomar, timeout=args.timeout)
        except (ValueError, OSError, urllib.error.URLError) as erro:
            falhas += 1
            print(f"ERRO  {url}: {erro}", file=sys.stderr)
            continue
        baixados.append(meta)
        print(f"OK    {meta['arquivo']} ({meta['tamanho_bytes']} bytes, "
              f"sha256 {meta['sha256'][:12]}...)")

    if baixados:
        arquivo_meta = registrar_metadados(args.destino, baixados)
        print(f"Metadados salvos em {arquivo_meta}")
    print(f"Resumo: {len(baixados)} baixado(s), {falhas} falha(s).")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
