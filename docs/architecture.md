# Arquitetura — Baixador de Mídias

## Visão geral

CLI para baixar arquivos de URLs diretas autorizadas, organizar em pastas por
tipo e registrar metadados em lote. MVP funcional em um único arquivo
`src/main.py`, somente biblioteca padrão do Python 3 (testado em 2026-12-17).

## Componentes

- **Entrada e validação**: `argparse` em português; `validar_url()` aceita só
  `http`, `https` e `file`; `nome_seguro()` extrai um nome de arquivo seguro
  da URL; `ler_lote()` lê URLs de arquivo ignorando comentários e vazias.
- **Núcleo**: `baixar_url()` faz streaming em blocos de 64 KiB com
  `urllib.request`, calculando SHA-256 durante o download. A função de
  abertura é injetável, o que permite testes com servidor local.
- **Organização**: `categoria_do_arquivo()` classifica pela extensão em
  `imagens/`, `videos/`, `audios/`, `documentos/` ou `outros/`; nomes
  repetidos ganham sufixo `-1`, `-2`... em vez de sobrescrever.
- **Retomada**: com `--retomar`, arquivo parcial existente gera requisição com
  cabeçalho `Range`; resposta 206 anexa ao parcial (o hash cobre o arquivo
  inteiro), qualquer outra resposta recomeça do zero.
- **Metadados**: `registrar_metadados()` mantém `metadados.json` na pasta de
  destino com URL, nome, caminho, categoria, tamanho, SHA-256, tipo de
  conteúdo e data/hora UTC de cada download.

## Fluxo

```text
URLs (argumentos ou --lote) -> validação -> download em streaming
  -> pasta por categoria -> metadados.json -> resumo (OK/falhas)
```

## Limites

Somente URLs diretas; sem extração de páginas, sem autenticação, sem
paralelismo. Ver "Limites honestos" no README.

## Princípios

- Respeitar direitos autorais: só conteúdo próprio, autorizado ou livre.
- Não sobrescrever arquivos do usuário por acidente.
- Falha em um item do lote não interrompe os demais.
