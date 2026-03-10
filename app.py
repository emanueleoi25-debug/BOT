import requests
import time
import random
import threading

class BotGioco:
    def __init__(self, nome, num_thread_sparo=50):
        self.nome = nome
        self.code = None
        self.listanomi = []
        self.num_thread_sparo = num_thread_sparo
        self.ping_session = requests.Session()   
        self.sparo_session = requests.Session() 

    def autenticati(self):
        risposta = requests.get(f"https://sososisi.isonlab.net/api/auth?name={self.nome}")
        dati = risposta.json()
        self.code = dati['code']
        self.nome = dati['name']

    def thread_ping(self):
        while True:
            time.sleep(3.8)
            ping = self.ping_session.get(f"https://sososisi.isonlab.net/api/ping?code={self.code}&visible=visible")
            print("[PING]", ping.json())

    def thread_sparo(self):
        while True:
            lista = self.sparo_session.get(f"https://sososisi.isonlab.net/api/players?code={self.code}")
            risposta_http = lista.json()

            if not risposta_http.get('ok'):
                continue

            self.listanomi = []
            for player in risposta_http['players']:
                if player['canBeShot'] and player['name'] != self.nome:
                    self.listanomi.append(player['name'])

            if self.listanomi:
                for _ in range(20):
                    target = random.choice(self.listanomi)
                    shoot = self.sparo_session.get(f"https://sososisi.isonlab.net/api/fire?code={self.code}&target={target}")
                    risposta_sparo = shoot.json()
                    print(f"[SPARO - {threading.current_thread().name}]", risposta_sparo)

                    if not risposta_sparo.get('ok'):
                        print("Bersaglio sparito")
                        break
            else:
                print("Nessun bersaglio disponibile...")

    def avvia(self):
        self.autenticati()

        threading.Thread(target=self.thread_ping, daemon=True, name="Ping").start()

        for i in range(self.num_thread_sparo):
            threading.Thread(target=self.thread_sparo, daemon=True, name=f"Sparo-{i+1}").start()

        while True:
            time.sleep(0.1)


bot = BotGioco("Franco_jr", num_thread_sparo=50)
bot.avvia()