"""Lancer l’application sur cet ordinateur et ouvrir le navigateur."""
import asyncio
import webbrowser

import uvicorn

ADRESSE = "127.0.0.1"
PORT = 8000


class ServeurLocal(uvicorn.Server):
    async def startup(self, sockets=None):
        await super().startup(sockets=sockets)
        if self.started:
            url = f"http://{ADRESSE}:{PORT}"
            print(f"Ouvrir {url} dans le navigateur.", flush=True)
            asyncio.create_task(asyncio.to_thread(webbrowser.open, url))


if __name__ == "__main__":
    ServeurLocal(uvicorn.Config("app.serveur:app", host=ADRESSE, port=PORT)).run()
