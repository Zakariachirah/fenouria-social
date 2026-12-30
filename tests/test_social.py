"""Tests sans réseau : faux Instagram local, faux Claude."""
import copy, datetime as dt, http.server, json, os, pathlib, sys, tempfile, threading, unittest, urllib.parse
from unittest import mock
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import dessin, instagram, publier, redaction
J = dt.date(2026, 12, 30)
BANQUE = json.loads((publier.R / 'contenus/reserve.json').read_text())
REG = json.loads((publier.R / 'reglages.json').read_text())
REG['actif'] = True   # les tests ne dépendent pas de la pause


class Faux(http.server.BaseHTTPRequestHandler):
    recu, publies, perdre, nom = [], [], False, 'fenouria'
    def log_message(self, *a): pass
    def rep(self, d, code=200):
        b = json.dumps(d).encode(); self.send_response(code); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if 'refresh_access_token' in self.path: return self.rep(dict(access_token='NOUVEAU', expires_in=5184000))
        if 'assigned_instagram_accounts' in self.path: return self.rep(dict(data=[dict(id='7', username='riad_bleu_azahraa'), dict(id='42', username=Faux.nom)]))
        if '/media?' in self.path: return self.rep(dict(data=Faux.publies))
        if 'content_publishing_limit' in self.path: return self.rep(dict(data=[dict(quota_usage=0)]))
        if '/me?' in self.path: return self.rep(dict(username=Faux.nom, user_id='1'))
        self.rep(dict(status_code='FINISHED', permalink='https://www.instagram.com/p/x/'))
    def do_POST(self):
        d = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers['Content-Length'])).decode()))
        Faux.recu.append((self.path, d))
        if self.path.endswith('media_publish'):
            Faux.publies.append(dict(id='99', caption=Faux.recu[-2][1]['caption'], timestamp=J.isoformat() + 'T18:00:00+0000', permalink='https://www.instagram.com/p/x/'))
            if Faux.perdre: return self.rep(dict(error=dict(message='panne', code=2)), 500)
        self.rep(dict(id=str(len(Faux.recu))))


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Faux); threading.Thread(target=cls.s.serve_forever, daemon=True).start()
        u = f'http://127.0.0.1:{cls.s.server_port}'
        cls.p = [mock.patch.object(instagram, 'API', u), mock.patch.object(instagram, 'V', u + '/v'), mock.patch.object(instagram, 'FB', u + '/fb'), mock.patch.object(instagram.time, 'sleep')]
        [x.start() for x in cls.p]
    @classmethod
    def tearDownClass(cls): [x.stop() for x in cls.p]; cls.s.shutdown(); cls.s.server_close()
    def setUp(self): Faux.recu, Faux.publies, Faux.perdre, Faux.nom = [], [], False, 'fenouria'


class Publication(Base):
    def test_carrousel(self):
        mid, lien = instagram.Instagram('J').publier('carrousel', ['https://a/1.jpg', 'https://a/2.jpg', 'https://a/3.jpg'], 'Bonjour', J)
        self.assertEqual(mid, '5'); self.assertEqual(Faux.recu[3][1]['children'], '1,2,3'); self.assertNotIn('caption', Faux.recu[0][1])
    def test_jeton_unifie(self):
        """Le jeton d'un portefeuille business vise @fenouria, jamais un autre compte."""
        ig = instagram.Instagram('EAAx'); self.assertEqual(ig.compte()['username'], 'fenouria')
        ig.publier('carrousel', ['https://a/1.jpg', 'https://a/2.jpg'], 'Bonjour', J)
        self.assertTrue(all(c.startswith('/fb/42/') for c, _ in Faux.recu))
        self.assertEqual(instagram.jeton_actuel('EAAx', '/inexistant', J), 'EAAx')
        Faux.nom = 'autre'
        with self.assertRaises(instagram.Erreur): instagram.Instagram('EAAx').compte()
    def test_verifier_ne_publie_rien(self):
        with mock.patch.object(redaction, 'claude', return_value=dict(numero=7, raison='x')), mock.patch.dict(os.environ, IG_TOKEN='EAAx'), mock.patch.object(sys, 'argv', ['p', '--verifier']):
            publier.main()
        self.assertEqual(Faux.recu, [])
    def test_reel(self):
        instagram.Instagram('J').publier('reel', ['https://a/reel.mp4', 'https://a/c.jpg'], 'Bonjour', J)
        self.assertEqual(Faux.recu[0][1]['media_type'], 'REELS')
    def test_reponse_perdue_sans_doublon(self):
        Faux.perdre = True
        mid, _ = instagram.Instagram('J').publier('reel', ['https://a/r.mp4', 'https://a/c.jpg'], 'Bonjour', J)
        self.assertEqual(mid, '99'); self.assertEqual(sum('publish' in c for c, _ in Faux.recu), 1)
    def test_journee_complete(self):
        """Deux passages le même jour ne publient qu'une fois ; un mauvais compte est refusé."""
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); (d / 'etat').mkdir(); (d / 'reglages.json').write_text(json.dumps(REG))
            f = lambda *a: (copy.deepcopy(dict(BANQUE[0], auteur='réserve')), [d / 'sortie' / '01.jpg'])
            def fab(*a): (d / 'sortie').mkdir(exist_ok=True); return f()
            with mock.patch.multiple(publier, R=d, JOURNAL=d / 'etat/journal.json', fabriquer=fab, heberger=lambda x: ['https://a/1.jpg', 'https://a/2.jpg']), mock.patch.dict(os.environ, IG_TOKEN='J'), mock.patch.object(sys, 'argv', ['p']):
                Faux.nom = 'riad_bleu_azahraa'
                with self.assertRaises(SystemExit): publier.main()
                self.assertEqual(Faux.recu, []); Faux.nom = 'fenouria'
                publier.main(); publier.main()
                self.assertEqual(sum('publish' in c for c, _ in Faux.recu), 1)
                self.assertEqual(len(json.loads((d / 'etat/journal.json').read_text())), 1)
                (d / 'reglages.json').write_text(json.dumps(dict(REG, actif=False))); (d / 'etat/journal.json').unlink(); publier.main()
                self.assertEqual(sum('publish' in c for c, _ in Faux.recu), 1)
    def test_jeton(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / 'j'
            self.assertEqual(instagram.jeton_actuel('ORIGINE', f, J), 'ORIGINE'); self.assertNotIn(b'ORIGINE', f.read_bytes())
            self.assertEqual(instagram.jeton_actuel('ORIGINE', f, J + dt.timedelta(days=8)), 'NOUVEAU')
            self.assertEqual(instagram.jeton_actuel('ORIGINE', f, J + dt.timedelta(days=9)), 'NOUVEAU')
            self.assertEqual(instagram.jeton_actuel('REMPLACE', f, J + dt.timedelta(days=9)), 'REMPLACE')


class Contenu(unittest.TestCase):
    def test_programme(self):
        j = [publier.programme(REG, J + dt.timedelta(days=i)) for i in range(28)]
        self.assertEqual({t for t, _ in j}, set(REG['themes']) | {'actu'}); self.assertEqual(sum(f == 'reel' for _, f in j), 14)
        self.assertNotEqual(j[0][1], j[7][1]); self.assertLessEqual(sum(t in ('ia', 'actu') for t, _ in j), 8)
    def test_reserve_couvre_les_sujets(self):
        self.assertEqual({p['theme'] for p in BANQUE}, set(REG['themes']))
    def test_reserve_conforme(self):
        faits = (publier.R / 'contenus/faits.md').read_text()
        for p in BANQUE:
            with self.subTest(p['id']):
                self.assertEqual(redaction.controler(p, p['format'], p['theme'], faits), []); self.assertLess(len(redaction.legende(p)), 2200)
    def test_reserve_ne_se_repete_pas(self):
        h = []
        for i in range(len(BANQUE)):
            p = redaction.reserve('ia', 'reel', J, h); self.assertNotIn(p['id'], [x['id'] for x in h]); h.append(dict(id=p['id'], date=J.isoformat()))
        with self.assertRaises(RuntimeError): redaction.reserve('ia', 'reel', J, h)
    def test_controles(self):
        p = copy.deepcopy(BANQUE[0]); p['diapos'][0]['texte'] = 'Gagnez 40 % pour 500 DH — garanti'
        self.assertGreaterEqual(len(redaction.controler(p, 'carrousel', 'actu', 'rien')), 3)
    def test_claude_corrige_puis_reussit(self):
        bon = {k: v for k, v in BANQUE[0].items() if k not in ('id', 'theme', 'format')}; mauvais = dict(bon, titre='Une révolution')
        rep = iter([mauvais, bon, dict(publiable=True, problemes=[])])
        with mock.patch.object(redaction, 'claude', lambda *a: copy.deepcopy(next(rep))):
            self.assertEqual(redaction.ecrire('ia', 'carrousel', J, [], REG, lambda p: None)['titre'], bon['titre'])
    def test_deux_langues(self):
        p = copy.deepcopy(BANQUE[0]); self.assertEqual(redaction.controler(p, 'carrousel', 'ia'), [])
        self.assertIn(p['legende_ar'], redaction.legende(p)); self.assertEqual(redaction.legende(p).count('#'), 5)
        p['diapos'][0].pop('texte_ar'); p['titre_ar'] = 'Bonjour'; p['diapos'][1]['lignes_ar'].pop()
        self.assertEqual(len(redaction.controler(p, 'carrousel', 'ia')), 3)
    def test_actu(self):
        a = [dict(nom='OpenAI', url='https://openai.com/x', date='2026-12-29', titre='T', resume='R' * 300)]
        bon = {k: v for k, v in BANQUE[0].items() if k not in ('id', 'theme', 'format')}
        rep = iter([dict(numero=0, raison='x'), bon, dict(publiable=True, problemes=[])])
        with mock.patch.object(redaction, 'claude', lambda *x: copy.deepcopy(next(rep))), mock.patch.object(redaction, 'articles', lambda *x: a), mock.patch.object(redaction, 'lire', side_effect=OSError):
            p = redaction.ecrire('actu', 'carrousel', J, [], REG, lambda p: None)
        self.assertIn('Source : OpenAI, 29 décembre 2026', redaction.legende(p))
    def test_panne_claude(self):
        with mock.patch.object(redaction, 'claude', side_effect=RuntimeError('panne')), tempfile.TemporaryDirectory() as d:
            p, f = publier.fabriquer('ia', 'carrousel', J, [], REG, d); self.assertEqual(p['auteur'], 'réserve'); self.assertEqual(len(f), 5)


class Rendu(unittest.TestCase):
    def test_tout_tient(self):
        with tempfile.TemporaryDirectory() as d:
            for p in BANQUE:
                q = publier.habiller(p, J)
                with self.subTest(p['id']): dessin.reel(q, d, controle=True) if p['format'] == 'reel' else dessin.carrousel(q, d)
    def test_texte_trop_long(self):
        p = copy.deepcopy(BANQUE[0]); p['diapos'][0]['texte'] = 'mot ' * 300
        with tempfile.TemporaryDirectory() as d, self.assertRaises(dessin.NeTientPas): dessin.carrousel(publier.habiller(p, J), d)


if __name__ == '__main__':
    unittest.main()
