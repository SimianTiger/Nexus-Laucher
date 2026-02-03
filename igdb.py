import requests

CLIENT_ID = "0k8q56impu7rrwmtab49o1qz9kqre3"
CLIENT_SECRET = "9rne65cz9j3d18p9y4eqkjjmm7tybo"

_token = None


def get_token():
    global _token

    if _token:
        return _token

    r = requests.post(
        "https://id.twitch.tv/oauth2/token",
        params={
            "client_id": "0k8q56impu7rrwmtab49o1qz9kqre3",
            "client_secret": "9rne65cz9j3d18p9y4eqkjjmm7tybo",
            "grant_type": "client_credentials"
        }
    )

    r.raise_for_status()

    _token = r.json()["access_token"]
    return _token


def buscar_jogos(nome):
    token = get_token()

    headers = {
        "Client-ID": CLIENT_ID,
        "Authorization": f"Bearer {token}"
    }

    query = f'''
    search "{nome}";
    fields name, rating, summary, first_release_date;
    limit 5;
    '''

    r = requests.post(
        "https://api.igdb.com/v4/games",
        headers=headers,
        data=query
    )

    r.raise_for_status()

    return r.json()
