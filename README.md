# Baixador de Mídias

![Baixador de Mídias](assets/banner.svg)

<p align="center"><img src="assets/logo.svg" alt="Logotipo Baixador de Mídias" width="120"></p>

CLI para baixar arquivos de **URLs diretas autorizadas**, organizando em pastas por tipo e registrando metadados em lote.

> **Status:** MVP funcional testado em 2026-12-17 — CLI em Python (só biblioteca padrão), 7 testes automatizados passando (servidor local, sem rede externa).

## ⚠️ Direitos autorais (leia antes)

Baixe somente conteúdo **próprio, autorizado ou livre**, respeitando os termos de uso de cada site. Esta ferramenta baixa apenas o arquivo que uma **URL direta** aponta: ela **não** extrai mídia de páginas de vídeo/redes sociais e **não** burla proteções, paywalls ou DRM.

## O que ela faz

- Baixa arquivos de URLs diretas `http://`, `https://` ou `file://` via `urllib` (biblioteca padrão).
- Organiza em subpastas por tipo: `imagens/`, `videos/`, `audios/`, `documentos/`, `outros/` (desligável com `--sem-organizar`).
- Registra **metadados** de cada download em `metadados.json`: URL, nome, caminho, categoria, tamanho em bytes, **hash SHA-256**, tipo de conteúdo e data/hora.
- **Lote**: arquivo texto com uma URL por linha (`--lote`), continuando mesmo se alguma falhar, com resumo no final.
- **Retomada simples** (`--retomar`): se já existe um arquivo parcial, pede só o restante ao servidor (cabeçalho Range HTTP); se o servidor não aceitar, baixa do zero.
- Sem sobrescrever por acidente: nomes repetidos viram `arquivo-1.ext`, `arquivo-2.ext`...

## Instalação

Requer apenas **Python 3.10+** — nenhuma dependência externa, nada para instalar com pip.

```bash
git clone https://github.com/AllisonGrativol/baixador-de-midias.git
cd baixador-de-midias
python3 src/main.py --help
```

## Uso

### 1. Baixar um arquivo de URL direta autorizada

```bash
python3 src/main.py "https://exemplo.com/arquivos/minha-foto.jpg" --destino downloads
```

### 2. Exemplo real executado (arquivo local via `file://`)

```bash
python3 src/main.py "file:///tmp/demo-baixador/origem/leia-me.txt" --destino /tmp/demo-baixador/downloads
```

Saída real:

```text
OK    documentos/leia-me.txt (36 bytes, sha256 bd889a1fc70d...)
Metadados salvos em /tmp/demo-baixador/downloads/metadados.json
Resumo: 1 baixado(s), 0 falha(s).
```

E o `metadados.json` gerado:

```json
[
  {
    "url": "file:///tmp/demo-baixador/origem/leia-me.txt",
    "nome": "leia-me.txt",
    "arquivo": "documentos/leia-me.txt",
    "categoria": "documentos",
    "tamanho_bytes": 36,
    "sha256": "bd889a1fc70d6730c13223a9d14fa2a89efb8a115ecd3cf1704b61f24c44038a",
    "tipo_conteudo": "text/plain",
    "baixado_em": "2026-12-17T23:50:10+00:00"
  }
]
```

### 3. Lote e retomada

```bash
# urls.txt: uma URL direta por linha, linhas com # são comentários
python3 src/main.py --lote urls.txt --destino downloads
python3 src/main.py "https://exemplo.com/video.mp4" --destino downloads --retomar
```

## Testes

7 testes com `unittest` (biblioteca padrão), **sem rede externa** — usam um servidor HTTP local em thread (incluindo suporte a Range para a retomada) e URLs `file://`:

```bash
python3 -m unittest discover -s tests -v
# Ran 7 tests ... OK
```

## Limites honestos

- Só URLs **diretas** de arquivo. Não interpreta páginas, não escolhe qualidade/formato de vídeo, não baixa playlists.
- Retomada depende de o servidor aceitar Range; sem isso, recomeça do zero. Não há downloads em paralelo nem limite de velocidade.
- Sem autenticação: URLs que exigem login/cookies não funcionam.
- A categoria é decidida pela extensão do nome (com palpite pelo Content-Type quando não há extensão) — pode classificar errado em casos raros.
- Quem usa é responsável por ter direito de baixar cada arquivo.

## Estrutura

```text
.
├── assets/banner.svg
├── docs/architecture.md
├── src/main.py          # CLI completa (biblioteca padrão)
├── tests/test_main.py   # 7 testes, servidor local
├── PROMPT-MUSE.md
├── .gitignore
├── LICENSE
└── README.md
```

## Roadmap

- [x] Definir o menor caso de uso funcional
- [x] Implementar o núcleo com testes
- [x] Adicionar exemplo reproduzível de uso
- [x] Revisar segurança, privacidade e limites
- [ ] Barra de progresso para arquivos grandes
- [ ] Verificação opcional de hash esperado por URL no lote

## PROMPT PARA COLOCAR NO MUSE

Copie o texto abaixo e cole no Muse para ele instalar, implementar, testar e deixar esta ferramenta funcionando no seu computador:

```text
Muse, instale e deixe funcionando neste computador a ferramenta Baixador de Mídias.

Repositório: https://github.com/AllisonGrativol/baixador-de-midias
O que ela é: CLI para organizar extração e download autorizado de mídia e metadados em lotes.
Topics do projeto: python, cli, automation, media, metadata, educacao

Faça tudo, nesta ordem, sem pular etapa:

1. ANALISE O REPOSITÓRIO INTEIRO antes de programar: README.md, docs/architecture.md, descrição, topics e estrutura de pastas. Entenda qual é a ferramenta, para quem ela serve e qual é o menor funcionamento real e útil dela. Se algo estiver ambíguo, escolha a opção mais simples e segura e me diga o que escolheu.

2. IMPLEMENTE O CÓDIGO COMPLETO E FUNCIONAL dentro de src/, certinho e organizado: ponto de entrada claro (ex.: src/main.py ou CLI equivalente), código limpo e comentado em português onde ajudar, mensagens de erro claras, sem senha/token/dado pessoal no código, e requirements.txt ou pyproject.toml quando houver dependências (prefira biblioteca padrão e ferramentas gratuitas). Nada de código de mentira, função vazia ou "TODO" no caminho principal.

3. CRIE TESTES em tests/ cobrindo o caminho principal e os erros mais comuns, e RODE os testes até todos passarem. Se um teste falhar, corrija o código, não o teste só para passar.

4. INSTALE A FERRAMENTA NESTE COMPUTADOR: baixe/clone o repositório, instale as dependências, configure o que for preciso e deixe um comando ou atalho pronto para eu usar. Peça minha confirmação antes de instalar algo fora da pasta do projeto ou que peça permissão de administrador, e não apague meus arquivos.

5. DOCUMENTE INSTALAÇÃO E USO passo a passo no README, em português brasileiro simples, com exemplos reais de comando (entrada e saída esperada), para qualquer pessoa saber utilizar a ferramenta certinho sem precisar adivinhar nada. Atualize o README somente com o que foi realmente implementado e testado — nunca apresente como pronto algo que não funciona.

6. ORGANIZE AS IMAGENS: mantenha o banner em assets/banner.svg referenciado no topo do README e, quando fizer sentido, adicione diagrama ou imagem de exemplo em assets/ explicando o fluxo da ferramenta. Deixe a estrutura profissional: README, PROMPT-MUSE.md, docs/architecture.md, LICENSE, .gitignore, src/, tests/ e assets/.

RESPONSABILIDADE: respeite direitos autorais, privacidade, consentimento das pessoas e os termos de uso dos serviços envolvidos. Não implemente nada para burlar proteções, coletar dados de terceiros sem consentimento ou usar a ferramenta de forma abusiva.

7. VERIFIQUE EXECUTANDO DE VERDADE: rode a ferramenta com um exemplo real, mostre a saída, rode os testes de novo e só considere pronto quando funcionar. No final, me entregue um resumo curto: o que a ferramenta faz, onde ficou instalada, o comando para usar, o que foi testado e passou, e como desinstalar se eu quiser.

Meta: sair de repositório só organizado para ferramenta nota 10 — funcionando, testada, documentada e bonita.

AUTONOMIA TOTAL (prompt único): este é um super prompt de ponta a ponta — eu mando uma vez só e você faz tudo lá dentro, sem eu precisar mandar vários comandos depois. Não pare no meio, não faça perguntas desnecessárias e decida sozinho todos os detalhes razoáveis (estrutura, nomes de arquivos, biblioteca gratuita, formato de saída). Só pare e me pergunte se houver bloqueio real de permissão/segurança ou uma decisão que só eu posso tomar. Se uma etapa falhar, tente outra forma segura antes de desistir, e continue até a ferramenta estar funcionando e testada.
```

## Licença

MIT. Consulte `LICENSE`.
