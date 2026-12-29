"""Testes do kit, sem internet, sem chave e sem gerador. Os de vídeo pedem ffmpeg."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import anuncio as A  # noqa: E402

FF = shutil.which("ffmpeg") and shutil.which("ffprobe")


def cli(*a, env=None):
    import os
    r = subprocess.run([sys.executable, str(RAIZ / "anuncio.py"), *map(str, a)], capture_output=True, text=True, env={**os.environ, **(env or {})})
    return r.returncode, r.stdout + r.stderr


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], check=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.p = self.t / "an"
        self.p.mkdir()
        shutil.copy(RAIZ / "exemplo/plano.json", self.p)

    def tearDown(self):
        shutil.rmtree(self.t)

    def plano(self, muda=None):
        d = json.loads((self.p / "plano.json").read_text())
        if muda:
            muda(d)
            (self.p / "plano.json").write_text(json.dumps(d))
        return d


class Plano(Base):
    def test_exemplo_certo(self):
        self.assertEqual(cli("confere", self.p)[0], 0)

    def test_modelo_novo_avisa_o_que_falta(self):
        self.assertEqual(cli("novo", self.t / "n")[0], 0)
        cod, s = cli("confere", self.t / "n")
        self.assertEqual(cod, 1)
        self.assertIn("TROCAR", s)
        self.assertEqual(cli("novo", self.t / "n")[0], 1)  # não escreve por cima

    def test_mostra_todos_os_erros_juntos(self):
        def m(d):
            d["cenas"][0]["segundos"] = 0
            d["cenas"][1]["camera"] = "voa"
            d["blocos"][3] = ["07"]
        self.plano(m)
        s = cli("confere", self.p)[1]
        for x in ("cena 01", "voa", "cena 08"):
            self.assertIn(x, s)

    def test_fala_longa_demais(self):
        self.plano(lambda d: d["cenas"][7].update(fala="uma fala comprida demais para caber em tão pouco tempo de cena, sem chance"))
        self.assertIn("não cabem", cli("confere", self.p)[1])

    def test_json_quebrado_diz_a_linha(self):
        (self.p / "plano.json").write_text('{\n"a": \n}')
        cod, s = cli("confere", self.p)
        self.assertEqual(cod, 1)
        self.assertIn("linha", s)
        self.assertNotIn("Traceback", s)


class Motores(Base):
    def test_fichas_completas(self):
        for k, m in A.motores().items():
            for c in ("nome", "onde", "corte_interno", "som", "duracoes", "entrada", "idioma", "avisos", "fonte", "conferido_em", "testado"):
                self.assertIn(c, m, k)
            self.assertIn(m["som"], ("nativo", "boca", "nao"))

    def test_duracao_menor_que_serve(self):
        self.assertEqual(A.duracao({"nome": "x", "duracoes": [5, 10]}, 5.5), 10)
        self.assertEqual(A.duracao({"nome": "x", "duracoes": {"min": 4, "max": 9}}, 2), 4)
        with self.assertRaises(A.Erro):
            A.duracao({"nome": "x", "duracoes": [8]}, 9)

    def test_pedidos_em_todos(self):
        for k, m in A.motores().items():
            cod, s = cli("pedidos", self.p, "--motor", k)
            self.assertEqual(cod, 0, s)
            lista = (self.p / f"pedidos/LISTA-{k}.md").read_text()
            d = self.p / f"pedidos/2-clipes-{k}"
            if m["entrada"] == "nenhuma":
                self.assertFalse(d.exists())
                continue
            arqs = sorted(d.glob("*.txt"))
            self.assertEqual(len(arqs), 4 if m["corte_interno"] else 8)
            for a in arqs:
                t = a.read_text()
                self.assertIn(a.stem + ".mp4", lista)
                self.assertNotIn("{{", t)
                self.assertEqual("CORTE SECO" in t, m["corte_interno"])
                if m["som"] == "nao":
                    self.assertNotIn("Fala, em", t)

    def test_respeita_o_limite_de_imagens(self):
        _, p = A.abrir(self.p)
        for limite, n, imgs in ((3, 4, 3), (2, 8, 2), (1, 8, 1)):
            m = {**A.motores()["kling"], "refs_max": limite}
            cl = A.clipes(p, m)
            self.assertEqual(len(cl), n)
            self.assertEqual({len(A.refs_clipe(m, c)) for _, c, _ in cl}, {imgs})
            self.assertEqual("Imagem 1 é QUEM" in A.pedido_clipe(p, m, *cl[0][1:]), imgs > 1)

    def test_ficha_incompleta_diz_o_que_falta(self):
        kit = self.t / "kit"
        shutil.copytree(RAIZ, kit, ignore=shutil.ignore_patterns(".git", "guia", "exemplo", "handoffs", "capa"))
        d = json.loads((kit / "motores.json").read_text())
        d["kling"].pop("refs_max")  # opcional: vale 3
        d["veo"].pop("som")
        d["seedance"]["refs_max"] = 2
        (kit / "motores.json").write_text(json.dumps(d))

        def roda(*a):
            r = subprocess.run([sys.executable, str(kit / "anuncio.py"), *map(str, a)], capture_output=True, text=True)
            return r.returncode, r.stdout + r.stderr
        self.assertIn("4 clipes", roda("custo", self.p, "--motor", "kling")[1])
        cod, s = roda("custo", self.p, "--motor", "veo")
        self.assertEqual(cod, 1)
        self.assertIn("não tem: som", s)
        self.assertNotIn("Traceback", s)
        cod, lista = roda("motores")
        self.assertEqual(cod, 0)
        self.assertIn("1 cena por clipe", lista.split("kling")[0])  # com 2 imagens, avisa antes
        self.assertIn("ficha incompleta", lista)
        self.assertIn("camera", lista)  # uma ficha ruim não esconde as outras
        self.assertIn("8 clipes", roda("custo", self.p, "--motor", "seedance")[1])

    def test_receita_nao_fala_de_um_servico_so(self):
        cli("pedidos", self.p, "--motor", "kling")
        for a in (self.p / "pedidos/2-clipes-kling").glob("*.txt"):
            self.assertIsNone(re.search(r"higgsfield|seedance", a.read_text(), re.I))

    def test_motor_desconhecido_e_variavel(self):
        self.assertEqual(cli("pedidos", self.p, "--motor", "nada")[0], 1)
        self.assertIn("Veo", cli("custo", self.p, env={"INEMA_VIDEO_MOTOR": "veo"})[1])

    def test_custo(self):
        s = cli("custo", self.p, "--motor", "seedance", "--preco", "7")[1]
        self.assertIn("Sem refazer: 168", s)  # 24 s x 7
        self.assertEqual(cli("custo", self.p, "--motor", "seedance", "--preco", "-1")[0], 1)


@unittest.skipUnless(FF, "precisa do ffmpeg")
class Video(Base):
    def clipe(self, saida, partes, som=True):
        """Clipe falso: uma cor por parte, com tom diferente."""
        saida.parent.mkdir(parents=True, exist_ok=True)
        e, f = [], ""
        for i, (cor, s) in enumerate(partes):
            e += ["-f", "lavfi", "-i", f"color={cor}:s=320x180:r=24:d={s}"]
            f += f"[{i}:v]"
        total = sum(s for _, s in partes)
        e += ["-f", "lavfi", "-i", f"sine=440:d={total}"]
        ff(*e, "-filter_complex", f"{f}concat=n={len(partes)}:v=1[v]", "-map", "[v]", *(["-map", f"{len(partes)}:a"] if som else []),
           "-pix_fmt", "yuv420p", "-c:a", "aac", saida)

    def curto(self):
        def m(d):
            d["blocos"] = [["01", "02"]]
            d["cenas"] = d["cenas"][:2]
            d["cenas"][0].update(segundos=2.5, fala="Anúncio do pão até as cinco.")
        self.plano(m)

    def test_acha_o_corte_adiantado(self):
        self.curto()
        self.clipe(self.p / "clipes/seedance/bloco-1.mp4", [("red", 2), ("blue", 3)])
        cod, s = cli("monta", self.p, "--motor", "seedance")
        self.assertEqual(cod, 0, s)
        self.assertIn("o corte veio em 2,0 s", s)
        dur, tipos = A.info(self.p / "anuncio-seedance.mp4")
        self.assertAlmostEqual(dur, 2 + 2.5 + 3, delta=0.2)
        self.assertEqual(tipos, {"video", "audio"})
        self.assertAlmostEqual(A.volume(self.p / "anuncio-seedance.mp4"), -14, delta=1.5)

    def test_falta_clipe(self):
        cod, s = cli("monta", self.p, "--motor", "kling")
        self.assertEqual(cod, 1)
        self.assertIn("bloco-1.mp4", s)

    def test_camera_ponta_a_ponta(self):
        self.curto()
        for i, c in (("01", "orange"), ("02", "teal")):
            (self.p / "quadros").mkdir(exist_ok=True)
            ff("-f", "lavfi", "-i", f"color={c}:s=640x360", "-frames:v", 1, self.p / f"quadros/cena-{i}.jpg")
        (self.p / "voz").mkdir(exist_ok=True)
        ff("-f", "lavfi", "-i", "sine=300:d=3", self.p / "voz/cena-01.wav")
        self.assertEqual(cli("camera", self.p)[0], 0)
        self.assertAlmostEqual(A.info(self.p / "clipes/camera/cena-01.mp4")[0], 3.45, delta=0.1)  # a cena espera a fala
        cod, s = cli("monta", self.p, "--motor", "camera")
        self.assertEqual(cod, 0, s)
        self.assertIn("cena 02: falta a voz", s)

    @unittest.skipUnless(A.fonte(), "precisa de uma fonte")
    def test_cartela_nao_perde_letra_com_acento(self):
        larg = []
        for titulo in ("ooooooH", "óóóóóóH"):  # mesma largura, com e sem acento
            p = {"marca": {"nome": "x", "site": "x", "produto": "x", "cartela": {"titulo": titulo, "segundos": 0.2}}}
            A.fazer_cartela(self.t, p, self.t / "c.mp4", 640, 360, self.t)
            q = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.t / "c.mp4"), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                               capture_output=True).stdout
            col = [i % 640 for i, v in enumerate(q) if v > 120]
            larg.append(max(col) - min(col))
        self.assertAlmostEqual(larg[0], larg[1], delta=6)

    def test_troca_so_refaz_a_marca(self):
        for i in range(1, 9):
            (self.p / "quadros").mkdir(exist_ok=True)
            (self.p / f"quadros/cena-{i:02}.jpg").write_text("x")
            (self.p / "clipes/veo").mkdir(parents=True, exist_ok=True)
            (self.p / f"clipes/veo/cena-{i:02}.mp4").write_text("x")
        m = self.t / "m.json"
        m.write_text(json.dumps({"nome": "Café da Esquina", "site": "cafe.example", "produto": "café coado", "cartela": {"titulo": "Café"}}))
        cod, s = cli("troca", self.p, self.t / "novo", "--marca", m, "--motor", "veo")
        self.assertEqual(cod, 0, s)
        tem = {f.stem for f in (self.t / "novo/clipes/veo").iterdir()}
        self.assertEqual(tem, {f"cena-{i:02}" for i in (1, 2, 5, 6, 8)})
        self.assertIn("cena-03.jpg", {f.name for f in (self.t / "novo/quadros").iterdir()})  # só a fala muda
        self.assertNotIn("cena-04.jpg", {f.name for f in (self.t / "novo/quadros").iterdir()})
        self.assertIn("café coado", (cli("pedidos", self.t / "novo", "--motor", "veo"), (self.t / "novo/pedidos/2-clipes-veo/cena-07.txt").read_text(), (self.t / "novo/pedidos/1-imagens/cena-07.txt").read_text())[2])


if __name__ == "__main__":
    unittest.main()
