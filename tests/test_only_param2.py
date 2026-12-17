"""Run: python -m unittest. Fails if the product contacts any host but Param 2, or ships a model library."""
import re, socket, unittest
from pathlib import Path
from unittest import mock
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent


class OnlyParam2(unittest.TestCase):
    def test_hosts(self):
        from src import param2, search
        allowed, seen, real = urlparse(param2.URL).hostname, set(), socket.getaddrinfo
        def spy(host, *a, **k):
            seen.add(host.decode() if isinstance(host, bytes) else host); return real(host, *a, **k)
        with mock.patch("socket.getaddrinfo", spy), mock.patch.object(search, "embed", wraps=param2.embed):
            ix = search.Index()
            param2.post(["test"], purpose="test", retries=1); ix.answer("pagar nahi mili")
        self.assertEqual(seen, {allowed})

    def test_no_model_libraries(self):
        bad = r"openai|anthropic|transformers|torch|sentence|onnx|tensorflow|sklearn|fasttext|langchain|cohere|gemini"
        for f in [*ROOT.glob("requirements*.txt"), *(ROOT / "src").rglob("*.py"), *(ROOT / "src").rglob("*.html")]:
            for line in f.read_text(encoding="utf8").splitlines():
                if re.match(r"\s*(import|from)\s", line) or f.name.startswith("requirements"):
                    self.assertIsNone(re.search(bad, line, re.I), f"{f}: {line}")

    def test_pages_use_no_speech_service(self):
        for f in (ROOT / "src/static").glob("*.[hj]*"): self.assertNotRegex(f.read_text(encoding="utf8"), r"SpeechRecognition|speechSynthesis|getUserMedia", f.name)

    def test_one_place_calls_the_network(self):
        users = [f.name for f in (ROOT / "src").rglob("*.py") if re.search(r"httpx|requests|urllib|aiohttp", f.read_text(encoding="utf8"))]
        self.assertEqual(users, ["param2.py"])


if __name__ == "__main__":
    unittest.main()
