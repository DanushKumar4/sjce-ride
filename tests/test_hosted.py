"""Exercise the hosted adapter without writing to a real Blob store."""

import unittest
from unittest.mock import patch
from api import index
from student_teacher_driver import ride


class HostedTests(unittest.TestCase):
    def setUp(self):
        self.files = {}
        self.env = {"HTTP_X_RIDE_SPACE": "a" * 48, "REMOTE_ADDR": "test-suite"}
        self.conflict = False
        mock = patch.object(index, "stored_request", self.request)
        mock.start()
        self.addCleanup(mock.stop)

    def request(self, path, body=None, etag=None):
        old, version = self.files.get(path, (None, None))
        if body is None:
            return old, version
        if self.conflict:
            self.conflict = False
            raise index.Conflict()
        self.assertEqual(version, etag)
        self.files[path] = body, (version or 0) + 1

    def call(self, action, token="", **params):
        return index.run(
            action,
            {"direction": "college", **params},
            {**self.env, "HTTP_AUTHORIZATION": "Bearer " + token},
        )

    def login(self, role, uid):
        return self.call("login", role=role, id=uid, password="RideDemo!26")["token"]

    def test_profile_session_and_isolation(self):
        token = self.login("driver", "9000000012")
        state = self.call("state", token)
        self.assertEqual(state["user"]["name"], "Rajasekar")
        self.assertEqual(state["buses"]["12"], "TN 07 AB 4521")
        self.assertEqual(next(iter(self.files.values()))[1], 1)
        self.env["HTTP_X_RIDE_SPACE"] = "b" * 48
        with self.assertRaises(ride.Problem):
            self.call("state", token)
        self.assertIsNone(ride.REQUEST_DB.get())

    def test_shared_ride_and_conflict_retry(self):
        d = self.login("driver", "9000000012")
        t = self.login("teacher", "FAC-402")
        self.call("start", d, routes=["04"], bus="12")
        self.conflict = True
        self.call("pickup", t, status="waiting")
        self.assertEqual(self.call("state", d)["counts"]["Perumbakkam"]["teacher"], 1)
        self.assertEqual(self.call("state", t)["trip"]["bus"], "12")
        self.call("logout", d)
        with self.assertRaises(ride.Problem):
            self.call("state", d)
