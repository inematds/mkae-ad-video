# CLAUDE.md — mkae-ad-video (Anúncio em Blocos)

- Autor dos commits: `inematds <inematds@gmail.com>`. Público em `inematds/mkae-ad-video`; guia em `guia/` (GitHub Pages por Actions).
- Só biblioteca padrão do Python e ffmpeg. Teste antes de commitar: `python3 -m unittest discover -s tests` (sem rede, sem chave).
- O plano (`plano.json`) nunca cita gerador. Tudo o que muda de um gerador para outro fica em `motores.json`, com fonte e data.
- `testado` só diz "sim" para o que foi rodado neste kit. Preço nunca entra no código: a pessoa digita.
- O kit não chama gerador de vídeo. Nenhum clipe pago é gerado sem o pedido explícito do dono da conta.
- Fonte original (prompts, imagens e vídeo do autor) não entra no repositório.
- Mudou o fluxo → README (PT/EN/ES), PLAYBOOK e guia no mesmo commit. Falha corrigida → uma linha no `FALHAS.md`.
