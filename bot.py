"""Bot que envia para um canal do Telegram cada post novo de uma conta do X."""
import json
import os
import sys
import urllib.parse
import urllib.request
import urllib.error

X_BEARER = os.environ["X_BEARER_TOKEN"]
X_USERNAME = os.environ["X_USERNAME"].lstrip("@")
TG_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TG_CHAT = os.environ["TELEGRAM_CHAT_ID"]
TG_THREAD = os.environ.get("TELEGRAM_THREAD_ID", "").strip()
INCLUDE_REPLIES = os.environ.get("INCLUDE_REPLIES", "nao").lower() in ("sim", "yes", "1")
STATE_FILE = "state.json"


def http_json(url, headers=None, data=None):
    req = urllib.request.Request(url, headers=headers or {}, data=data)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        print(f"Erro {e.code} em {url.split('?')[0]}: {body}")
        if e.code == 429:
            print("Limite do X atingido; tenta de novo na próxima ronda.")
            sys.exit(0)
        raise


def x_get(path, params=None):
    url = "https://api.x.com/2" + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    return http_json(url, {"Authorization": f"Bearer {X_BEARER}"})


def send_telegram(text):
    fields = {
        "chat_id": TG_CHAT,
        "text": text,
        "disable_web_page_preview": "false",
    }
    if TG_THREAD:
        fields["message_thread_id"] = TG_THREAD  # tópico "Posts" do grupo
    data = urllib.parse.urlencode(fields).encode()
    http_json(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", data=data)


def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def main():
    state = load_state()
    if state.get("username") != X_USERNAME or "user_id" not in state:
        user = x_get(f"/users/by/username/{X_USERNAME}")["data"]
        state = {"username": X_USERNAME, "user_id": user["id"]}

    params = {"max_results": 5, "tweet.fields": "created_at"}
    excl = ["retweets"] if INCLUDE_REPLIES else ["retweets", "replies"]
    params["exclude"] = ",".join(excl)
    first_run = "last_id" not in state
    if not first_run:
        if state["last_id"] != "0":
            params["since_id"] = state["last_id"]
        params["max_results"] = 20

    resp = x_get(f"/users/{state['user_id']}/tweets", params)
    posts = resp.get("data", [])

    if first_run:
        # Na primeira vez só memoriza o último post, para não reenviar posts antigos.
        if posts:
            state["last_id"] = posts[0]["id"]
        else:
            state["last_id"] = "0"
        print("Primeira execução: guardei o último post, a partir de agora envio os novos.")
        save_state(state)
        return

    for post in sorted(posts, key=lambda p: int(p["id"])):
        link = f"https://x.com/{X_USERNAME}/status/{post['id']}"
        send_telegram(f"{post['text']}\n\n🔗 {link}")
        print("Enviado:", link)
        state["last_id"] = post["id"]

    if not posts:
        print("Sem posts novos.")
    save_state(state)


if __name__ == "__main__":
    main()
