# Baixador de Mídias

CLI para organizar extração e download autorizado de mídia e metadados em lotes.

> **Status:** estrutura inicial e desenho do projeto em desenvolvimento. Este repositório ainda não deve ser tratado como ferramenta pronta para produção.

## Objetivo

Construir uma solução pequena, testável e documentada, evoluindo por entregas verificáveis em vez de promessas genéricas.

## Escopo planejado

- Fila de urls autorizadas, metadados, retomada de lotes e relatórios.
- Interface simples, mensagens de erro claras e configuração por arquivo de exemplo.
- Testes automatizados para o comportamento principal.
- Documentação de instalação, uso, limites e decisões técnicas.

## Stack planejada

- Python 3.11+
- Git e GitHub para versionamento e revisão

## Estrutura

```text
.
├── docs/
│   └── architecture.md
├── src/
├── tests/
├── .gitignore
├── LICENSE
└── README.md
```

## Instalação e uso

A instalação executável será publicada junto do primeiro MVP. Até lá, use `docs/architecture.md` como referência do desenho e acompanhe o roadmap abaixo.

```bash
git clone https://github.com/AllisonGrativol/baixador-de-midias.git
cd baixador-de-midias
```

## Roadmap

- [ ] Definir o menor caso de uso funcional
- [ ] Implementar o núcleo com testes
- [ ] Adicionar exemplo reproduzível de uso
- [ ] Revisar segurança, privacidade e limites
- [ ] Publicar a primeira versão utilizável

## PROMPT PARA COLOCAR NO MUSE

Copie o texto abaixo e cole no Muse para continuar este projeto:

```text
Você é o Muse e vai me ajudar a construir o projeto "Baixador de Mídias" (`baixador-de-midias`).

Objetivo do projeto: CLI para organizar extração e download autorizado de mídia e metadados em lotes.

Antes de programar, leia o README.md e o docs/architecture.md deste repositório e me explique, em português simples e passo a passo, o que você entendeu e qual será o menor primeiro passo funcional (MVP).

Depois, com a minha confirmação, implemente esse MVP com código completo e organizado, testes automatizados e um exemplo de uso que eu consiga rodar. Atualize o README somente com o que realmente foi implementado e testado — não apresente ideia ou estrutura inicial como ferramenta pronta.

Regras:
- Fale comigo em português brasileiro simples e educativo, explicando o porquê de cada etapa.
- Prefira soluções gratuitas e que rodem no meu equipamento atual.
- Não coloque senhas, tokens ou dados pessoais no código ou nos exemplos.
- Respeite direitos autorais, privacidade, termos de uso dos serviços e consentimento das pessoas. Não crie funções para burlar proteções, coletar dados sem permissão ou prejudicar terceiros.
- Se faltar alguma decisão importante, pergunte antes de continuar; se for um detalhe pequeno, escolha a opção mais simples e me avise.
- No final, me entregue um resumo do que foi feito, como rodar, como testar e qual é o próximo passo.
```

## Licença

MIT. Consulte `LICENSE`.
