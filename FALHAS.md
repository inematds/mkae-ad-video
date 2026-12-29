# Falhas

| data | o que quebrou | menor correção | prompt ou infra |
|---|---|---|---|
| 29/12/2026 | a cartela perdia a última letra ("uma tard") quando o texto tinha acento | espaços no fim do texto quando o ffmpeg é 6.1 (defeito do drawtext) + teste de largura | infra |
| 29/12/2026 | a troca de marca não via a fala que cita o nome da marca | cena com `{{nome}}` na fala entra na lista do que refazer + teste | prompt |
