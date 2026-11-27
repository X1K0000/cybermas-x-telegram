# Bot X → Telegram

Cada vez que fazes um post no X, este bot envia-o para o teu canal do Telegram (verifica de 5 em 5 minutos).

## 1. Telegram — criar o canal e o bot

1. No Telegram, cria um **Novo Canal** e põe-no **Público**, com um nome de utilizador, por exemplo `@x1k0000canal`.
2. Fala com o **@BotFather** → escreve `/newbot` → escolhe um nome e um nome de utilizador acabado em `bot`.
3. O BotFather dá-te um **token** (parece `123456:ABC-...`). Guarda-o: é o `TELEGRAM_BOT_TOKEN`.
4. No canal: **Administradores → Adicionar administrador** → procura o teu bot → dá-lhe permissão para **Publicar mensagens**.
5. O `TELEGRAM_CHAT_ID` é o @ do canal, por exemplo `@x1k0000canal`.

## 2. X — obter a chave da API

1. Vai a **console.x.com** e entra com a tua conta do X.
2. Cria um **Project** (projeto) e uma **App** (aplicação) dentro dele.
3. Em **Billing / Credits** (Pagamento / Créditos), carrega o mínimo de créditos. Põe um **Spending limit** (limite de gastos) baixo, por exemplo 5 dólares, para nunca gastares mais do que isso.
4. Na App, em **Keys and tokens** (Chaves e tokens), gera o **Bearer Token**. Esse é o `X_BEARER_TOKEN`.

## 3. GitHub — pôr o bot a correr

1. Cria um repositório **público** novo (nos públicos, o GitHub Actions é grátis sem limite de minutos).
2. Envia para lá os ficheiros `bot.py` e `.github/workflows/bot.yml`.
3. Vai a **Settings → Secrets and variables → Actions → New repository secret** (Definições → Segredos → Novo segredo) e cria estes 4 segredos:
   - `X_BEARER_TOKEN` – o Bearer Token do X
   - `X_USERNAME` – o teu @ do X (por exemplo `X1K0000`)
   - `TELEGRAM_BOT_TOKEN` – o token do BotFather
   - `TELEGRAM_CHAT_ID` – o @ do canal
4. Separador **Actions** → **X para Telegram** → **Run workflow** (Correr). Na primeira vez, o bot só memoriza o teu último post e não envia nada.
5. Faz um post de teste no X. Em 5 a 15 minutos, aparece no canal.

## Notas

- Os segredos ficam escondidos, mesmo com o repositório público. Nunca escrevas os tokens dentro dos ficheiros.
- Respostas e reposts não são enviados. Para enviar também as respostas, adiciona um segredo `INCLUDE_REPLIES` com o valor `sim` e acrescenta essa linha ao `bot.yml`.
- O GitHub às vezes atrasa as execuções agendadas alguns minutos. É normal.
