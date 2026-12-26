import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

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
        for path in ("/%2e%2e/registration.py", "/%2e%2e%2fregistration.py"):
            with self.subTest(path=path), self.assertRaises(HTTPError) as error:
                urlopen(self.base + path)
            self.assertEqual(error.exception.code, 404)

    def test_query_string_does_not_expand_allowlist(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base + "/registration.py?download=1")
        self.assertEqual(error.exception.code, 404)
        with urlopen(self.base + "/index.html?view=1") as response:
            self.assertEqual(response.status, 200)

    def test_head_requests_obey_the_same_allowlist(self):
        with urlopen(Request(self.base + "/", method="HEAD")) as response:
            self.assertEqual(response.status, 200)
        with self.assertRaises(HTTPError) as error:
            urlopen(Request(self.base + "/api.py", method="HEAD"))
        self.assertEqual(error.exception.code, 404)

    def test_write_method_cannot_read_repository_files(self):
        request = Request(self.base + "/api.py", data=b"", method="POST")
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 501)


if __name__ == "__main__":
    unittest.main()
