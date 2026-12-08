# Gerador de QR Code Dinâmico

Protótipo de QR codes dinâmicos hospedado no **GitHub Pages**. O QR aponta para um link curto (`.../codigo`), e o destino real fica no `links.json`. Para mudar o destino, edite o JSON. O QR impresso continua o mesmo.

## Como funciona

| Arquivo | Função |
|---|---|
| `index.html` | Painel: cria QR codes, edita destinos, baixa PNG/SVG (cores, estilo, logo). Salva no `links.json` via API do GitHub. |
| `404.html` | Redirecionador: o GitHub Pages devolve essa página para qualquer caminho inexistente. Ela lê o código da URL, busca no `links.json` e redireciona. |
| `links.json` | Mapa `codigo → { url, nome, criado }`. |

## Configuração

1. **Settings → Pages**: Source = *Deploy from a branch*, branch `main`, pasta `/ (root)`.
2. Acesse `https://rafaelrriva.github.io/GeradorQRDinamico/`.
3. Crie um **fine-grained token** (GitHub → Settings → Developer settings) com acesso só a este repositório e permissão **Contents: Read and write**. Cole no painel, em ⚙️ Conexão.
4. Teste: `https://rafaelrriva.github.io/GeradorQRDinamico/exemplo`.

## Domínio próprio (recomendado antes de imprimir)

Configure um subdomínio (ex.: `qr.seudominio.com.br`) em Settings → Pages → Custom domain e atualize a **URL base** no painel. Assim os QRs não dependem de `github.io`, e dá para trocar de hospedagem sem reimprimir.

## Limitações

- O redirect acontece no navegador: há um pequeno atraso e não é um 302 de servidor.
- Depois de salvar, o novo destino leva cerca de 1–2 min para valer (build/cache do Pages).
- Não há contagem de leituras. Dá para adicionar Google Analytics no `404.html`.
- O token fica no `localStorage` do navegador de quem usa o painel.

## Rastreamento (Google Tag Manager)

O `404.html` carrega o contêiner **GTM-TP687QX8** e envia à camada de dados o evento `qr_scan`, com `qr_code`, `qr_nome` e `qr_destino`. O redirecionamento espera as tags terminarem (no máximo cerca de 1 s).

Configuração no GTM:
1. **Variáveis** → Variável da camada de dados: `qr_code`, `qr_nome`, `qr_destino`.
2. **Acionador** → Evento personalizado, nome do evento `qr_scan`.
3. **Tags** → Google Tag (ID `G-…`) e "Google Analytics: evento do GA4" com o nome `qr_scan` e os três parâmetros, usando o acionador acima.
4. **Publicar** o contêiner.
