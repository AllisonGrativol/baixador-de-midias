"""Testes do Baixador de Mídias — sem rede externa (servidor local)."""

import contextlib
import hashlib
import http.server
import importlib.util
import io
import json
import tempfile
import threading
import unittest
from pathlib import Path

CAMINHO = Path(__file__).resolve().parents[1] / "src" / "main.py"
spec = importlib.util.spec_from_file_location("baixador_main", CAMINHO)
main_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_mod)

CONTEUDO = b"conteudo de teste do baixador\n" * 10


class Manipulador(http.server.BaseHTTPRequestHandler):
    """Serve CONTEUDO e aceita Range, para testar a retomada."""

    def do_GET(self):
        if self.path == "/nao-existe.txt":
            self.send_response(404)
            self.end_headers()
            return
        inicio = 0
        faixa = self.headers.get("Range")
        if faixa and faixa.startswith("bytes="):
            inicio = int(faixa.removeprefix("bytes=").rstrip("-"))
            self.send_response(206)
        else:
            self.send_response(200)
        corpo = CONTEUDO[inicio:]
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):  # silencia o servidor nos testes
        pass


class TestBaixador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = http.server.ThreadingHTTPServer(
            ("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def url(self, caminho="/nota.txt"):
        return f"http://127.0.0.1:{self.porta}{caminho}"

    def test_categoria_e_nome_seguro(self):
        self.assertEqual(main_mod.categoria_do_arquivo("foto.JPG"), "imagens")
        self.assertEqual(main_mod.categoria_do_arquivo("video.mp4"), "videos")
        self.assertEqual(main_mod.categoria_do_arquivo("x.xyz"), "outros")
        self.assertEqual(
            main_mod.nome_seguro("https://exemplo.com/a/minha foto!.png?x=1"),
            "minha_foto_.png")
        self.assertEqual(main_mod.nome_seguro("https://exemplo.com/"),
                         "download.bin")

    def test_url_invalida_e_esquema_proibido(self):
        for ruim in ["ftp://exemplo.com/a.txt", "javascript:alert(1)", ""]:
            with self.assertRaises(ValueError):
                main_mod.validar_url(ruim)

    def test_download_organiza_e_gera_metadados(self):
        with tempfile.TemporaryDirectory() as tmp:
            meta = main_mod.baixar_url(self.url("/nota.txt"), tmp)
            destino = Path(tmp) / "documentos" / "nota.txt"
            self.assertTrue(destino.exists())
            self.assertEqual(destino.read_bytes(), CONTEUDO)
            self.assertEqual(meta["tamanho_bytes"], len(CONTEUDO))
            self.assertEqual(meta["sha256"],
                             hashlib.sha256(CONTEUDO).hexdigest())
            self.assertEqual(meta["categoria"], "documentos")
            self.assertIn("baixado_em", meta)

            arquivo_meta = main_mod.registrar_metadados(tmp, [meta])
            registros = json.loads(arquivo_meta.read_text(encoding="utf-8"))
            self.assertEqual(len(registros), 1)
            self.assertEqual(registros[0]["nome"], "nota.txt")

    def test_sem_organizar_e_sem_sobrescrever(self):
        with tempfile.TemporaryDirectory() as tmp:
            m1 = main_mod.baixar_url(self.url("/nota.txt"), tmp,
                                     organizar=False)
            m2 = main_mod.baixar_url(self.url("/nota.txt"), tmp,
                                     organizar=False)
            self.assertEqual(m1["nome"], "nota.txt")
            self.assertEqual(m2["nome"], "nota-1.txt")
            self.assertTrue((Path(tmp) / "nota-1.txt").exists())

    def test_retomada_com_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp) / "documentos"
            pasta.mkdir(parents=True)
            (pasta / "nota.txt").write_bytes(CONTEUDO[:50])  # parcial
            meta = main_mod.baixar_url(self.url("/nota.txt"), tmp,
                                       retomar=True)
            self.assertEqual((pasta / "nota.txt").read_bytes(), CONTEUDO)
            self.assertEqual(meta["sha256"],
                             hashlib.sha256(CONTEUDO).hexdigest())

    def test_lote_e_cli_com_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem = Path(tmp) / "origem.mp3"
            origem.write_bytes(b"audio falso de teste")
            lote = Path(tmp) / "urls.txt"
            lote.write_text(f"# comentário\n{origem.as_uri()}\n\n",
                            encoding="utf-8")
            self.assertEqual(main_mod.ler_lote(lote), [origem.as_uri()])

            destino = Path(tmp) / "downloads"
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                codigo = main_mod.main(
                    ["--lote", str(lote), "--destino", str(destino)])
            self.assertEqual(codigo, 0)
            self.assertIn("OK", saida.getvalue())
            self.assertTrue((destino / "audios" / "origem.mp3").exists())
            self.assertTrue((destino / "metadados.json").exists())

    def test_cli_sem_url_e_com_falha(self):
        erros = io.StringIO()
        with contextlib.redirect_stderr(erros):
            self.assertEqual(main_mod.main([]), 2)
        with tempfile.TemporaryDirectory() as tmp:
            saida, erros = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(saida), \
                    contextlib.redirect_stderr(erros):
                codigo = main_mod.main(
                    [self.url("/nao-existe.txt"), "--destino", tmp])
            self.assertEqual(codigo, 1)
            self.assertIn("ERRO", erros.getvalue())
            self.assertIn("1 falha(s)", saida.getvalue())


if __name__ == "__main__":
    unittest.main()
