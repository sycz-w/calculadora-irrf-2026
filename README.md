# Calculadora IRRF 2026

Calculadora de salário líquido, INSS e IRRF para 2026, com a redução progressiva da
Lei 15.270/2025 e a tabela de INSS da Portaria Interministerial MPS/MF 13/2026.
O INSS é truncado por faixa, em centavos, do mesmo modo que a folha de pagamento,
para que o resultado bata com o holerite.

- `Calc_INSS_IRRF.html` é a calculadora (fonte). Abre direto no navegador.
- `app/` é a versão app (PWA), instalável e com uso offline, publicada no GitHub Pages.
- `app/build_app.py` regenera a pasta `app/` a partir de `Calc_INSS_IRRF.html`.

Ao alterar a calculadora: rode `python app/build_app.py` e envie para a branch `main`.
O build gera sozinho o número de versão (data + número do commit), mostra no rodapé do app
e usa no cache do service worker, então os apps instalados atualizam sozinhos. O GitHub
Pages publica sozinho.
