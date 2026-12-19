# E-Futebol Collector (GitHub Actions)

Coleta automatica de dados E-Futebol (sportId 234) a cada 5 minutos.

## Como funciona
- GitHub Actions roda `efut_collector_ci.py` a cada 5 min.
- O script faz auth + fetch dos eventos ao vivo.
- Grava uma linha JSONL em `data/collector_log.jsonl`.
- Faz commit e push automaticamente.

## Baixar os dados
Va na aba `data/collector_log.jsonl` e clique em "Download" (icone de seta pra baixo).
Ou clone o repo: `git clone https://github.com/SEU_USUARIO/efut-collector.git`

## Rodar manualmente
Va na aba "Actions", selecione "E-Futebol Collector" e clique "Run workflow".
