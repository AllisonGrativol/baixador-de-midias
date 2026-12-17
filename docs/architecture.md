# Arquitetura — Baixador de Mídias

## Visão geral

CLI para organizar extração e download autorizado de mídia e metadados em lotes.

## Componentes planejados

- Entrada e validação: fila de URLs autorizadas, metadados, retomada de lotes e relatórios.
- Núcleo: regras isoladas da interface, para facilitar testes.
- Saída: resultados legíveis para pessoas e, quando fizer sentido, formato estruturado para automação.
- Observabilidade: logs sem segredos e mensagens acionáveis.

## Princípios

- Começar pelo menor fluxo completo.
- Não coletar nem enviar dados sem necessidade explícita.
- Falhar de forma segura e explicar o limite encontrado.
- Manter exemplos reproduzíveis e testes junto do código.
