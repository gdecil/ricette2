import unittest

from fastapi.testclient import TestClient

from app import app, is_local_client


class LocalWriteGuardTests(unittest.TestCase):
    def test_local_client_addresses(self):
        for address in ("192.168.1.25", "::ffff:192.168.1.25", "127.0.0.1", "::1"):
            with self.subTest(address=address):
                self.assertTrue(is_local_client(address))

        for address in ("10.0.0.2", "172.16.0.2", "192.167.1.2", "203.0.113.5", None):
            with self.subTest(address=address):
                self.assertFalse(is_local_client(address))

    def test_remote_writes_are_rejected_even_with_forwarded_local_ip(self):
        client = TestClient(app, client=("203.0.113.5", 1234))
        headers = {
            "X-Forwarded-For": "192.168.1.25",
            "X-Real-IP": "192.168.1.25",
        }

        for method in ("POST", "PUT", "PATCH", "DELETE"):
            with self.subTest(method=method):
                response = client.request(method, "/api/recipes", headers=headers, json={})
                self.assertEqual(response.status_code, 403)

    def test_local_write_reaches_route_validation(self):
        client = TestClient(app, client=("192.168.1.25", 1234))

        response = client.post("/api/recipes", json={})

        self.assertEqual(response.status_code, 422)

    def test_remote_read_request_remains_available(self):
        client = TestClient(app, client=("203.0.113.5", 1234))

        response = client.get("/")

        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
