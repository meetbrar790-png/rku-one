import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from public_server import PublicOnlyHandler


class PublicOnlyServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        handler = partial(PublicOnlyHandler, directory=str(root))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_homepage_is_served(self):
        with urlopen(self.base + "/") as response:
            self.assertEqual(response.status, 200)
            self.assertIn(b"RKU ONE", response.read())

    def test_index_alias_is_served(self):
        with urlopen(self.base + "/index.html") as response:
            self.assertEqual(response.status, 200)
            self.assertIn(b"RKU ONE", response.read())

    def test_repository_source_is_not_served(self):
        for path in ("/registration.py", "/api.py", "/requirements.txt", "/.git/config"):
            with self.subTest(path=path), self.assertRaises(HTTPError) as error:
                urlopen(self.base + path)
            self.assertEqual(error.exception.code, 404)

    def test_directory_listing_is_not_served(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base + "/tests/")
        self.assertEqual(error.exception.code, 404)

    def test_encoded_traversal_is_not_served(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base + "/%2e%2e/registration.py")
        self.assertEqual(error.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
