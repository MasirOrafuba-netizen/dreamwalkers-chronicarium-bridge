# -*- coding: utf-8 -*-
"""Serveur local du G.S.M. Next Gen (sans dependance, reseau local uniquement).
  http://localhost:8090/       : regie MJ (navigateur du PC)
  http://<IP du PC>:8090/pad   : manette, a ouvrir sur le telephone (meme wifi)
Le serveur ne decide rien : il transmet au moteur, qui fait autorite."""
import json
import re
import os
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ICI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(ICI, 'web')
# images des cartes de La Donne (base + skins), servies aux telephones
CARTES = os.path.normpath(os.path.join(ICI, '..', '..', '..', 'Sources_CC0', 'cartes'))
PORT = 8090


def ips_locales():
    out = []
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith('127.') and ip not in out:
                out.append(ip)
    except Exception:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
        s.close()
        if ip not in out and not ip.startswith('127.'):
            out.insert(0, ip)
    except Exception:
        pass
    return out


def fabriquer(moteur):
    class Gestion(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *a):
            pass

        def _envoi(self, code, corps, type_='application/json; charset=utf-8'):
            if isinstance(corps, str):
                corps = corps.encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', type_)
            self.send_header('Content-Length', str(len(corps)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(corps)

        def _fichier(self, nom):
            try:
                with open(os.path.join(WEB, nom), 'rb') as f:
                    self._envoi(200, f.read(), 'text/html; charset=utf-8')
            except Exception:
                self._envoi(404, 'introuvable', 'text/plain')

        def _local(self):
            return self.client_address[0] in ('127.0.0.1', '::1')

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            p = u.path
            if p in ('/', '/mj'):
                if not self._local():  # la regie reste sur le PC du MJ
                    return self._fichier('pad.html')
                return self._fichier('mj.html')
            if p == '/pad':
                return self._fichier('pad.html')
            if p == '/etat-pad':
                pid = (q.get('id') or [''])[0][:32]
                if not pid:
                    return self._envoi(400, '{}')
                if pid not in moteur.PADS:
                    moteur.entree('pad', {'t': 'join', 'id': pid, 'n': len(moteur.PADS) + 1})
                else:
                    moteur.PADS[pid]['vu'] = moteur.horloge
                return self._envoi(200, json.dumps(moteur.vue_pad(pid), ensure_ascii=False))
            if p == '/etat-mj':
                if not self._local():
                    return self._envoi(403, '{}')
                return self._envoi(200, json.dumps(moteur.vue_mj(), ensure_ascii=False))
            if p == '/minijeux.js':
                try:
                    with open(os.path.join(WEB, 'minijeux.js'), 'rb') as f:
                        return self._envoi(200, f.read(), 'text/javascript; charset=utf-8')
                except Exception:
                    return self._envoi(404, 'introuvable', 'text/plain')
            if p.startswith('/cartes/'):
                nom = p[len('/cartes/'):]
                if re.fullmatch(r'[A-Za-z0-9_]+\.png', nom) and os.path.isfile(os.path.join(CARTES, nom)):
                    with open(os.path.join(CARTES, nom), 'rb') as f:
                        data = f.read()
                    self.send_response(200)
                    self.send_header('Content-Type', 'image/png')
                    self.send_header('Cache-Control', 'max-age=3600')
                    self.send_header('Content-Length', str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return
            return self._envoi(404, 'introuvable', 'text/plain')

        def do_POST(self):
            u = urlparse(self.path)
            n = int(self.headers.get('Content-Length') or 0)
            try:
                m = json.loads(self.rfile.read(min(n, 100000)) or b'{}')
            except Exception:
                return self._envoi(400, '{}')
            if u.path == '/input' and isinstance(m, dict) and m.get('t') in ('move', 'act', 'pick', 'carte', 'abattre', 'minijeu', 'tirer') and isinstance(m.get('id'), str):
                moteur.entree('pad', m)
                return self._envoi(200, '{}')
            if u.path == '/mj' and self._local() and isinstance(m, dict):
                moteur.entree('mj', m)
                return self._envoi(200, '{}')
            return self._envoi(403, '{}')
    return Gestion


class Serveur:
    def __init__(self, moteur, port=PORT):
        self.moteur = moteur
        self.port = port
        self.http = None
        self.fil = None

    def demarrer(self):
        if self.http:
            return
        # Windows : sans cela, un ancien serveur et le nouveau peuvent ecouter le meme port en meme temps
        ThreadingHTTPServer.allow_reuse_address = False
        self.http = ThreadingHTTPServer(('0.0.0.0', self.port), fabriquer(self.moteur))
        self.http.daemon_threads = True
        self.fil = threading.Thread(target=self.http.serve_forever, name='gsm-serveur', daemon=True)
        self.fil.start()
        ips = ips_locales()
        self.moteur.net_url = ('http://%s:%d/pad' % (ips[0], self.port)) if ips else ''

    def arreter(self):
        if self.http:
            try:
                self.http.shutdown()
                self.http.server_close()
            except Exception:
                pass
            self.http = None
