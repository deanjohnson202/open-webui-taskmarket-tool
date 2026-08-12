import asyncio
import json
import unittest
import urllib.parse

from taskmarket_tool import API_ORIGIN, MAX_RESPONSE_BYTES, Tools


TASK_ID = "0x" + "a" * 64


class FakeResponse:
    def __init__(self, payload):
        self.body = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, amount):
        if amount != MAX_RESPONSE_BYTES + 1:
            raise AssertionError("response read was not bounded")
        return self.body


class FakeOpener:
    def __init__(self, payload):
        self.payload = payload
        self.requests = []

    def open(self, request, timeout):
        self.requests.append((request, timeout))
        return FakeResponse(self.payload)


class TaskmarketToolTests(unittest.TestCase):
    def test_browse_is_fixed_to_safe_host_and_bounded_filters(self):
        opener = FakeOpener({"tasks": [{"id": TASK_ID, "description": "data"}]})
        tool = Tools(opener=opener)
        result = json.loads(
            asyncio.run(tool.taskmarket_browse_open_tasks("bounty", "0.5", "4", 7))
        )
        request, timeout = opener.requests[0]
        parsed = urllib.parse.urlsplit(request.full_url)
        query = urllib.parse.parse_qs(parsed.query)
        self.assertEqual(f"{parsed.scheme}://{parsed.netloc}", API_ORIGIN)
        self.assertEqual(request.method, "GET")
        self.assertEqual(timeout, 10)
        self.assertEqual(query["minReward"], ["500000"])
        self.assertEqual(query["maxReward"], ["4000000"])
        self.assertEqual(query["limit"], ["7"])
        self.assertTrue(result["untrusted_remote_content"])

    def test_task_id_rejects_path_and_query_injection(self):
        tool = Tools(opener=FakeOpener({}))
        for invalid in ("../../wallet", TASK_ID + "?admin=true", "0x1234"):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    asyncio.run(tool.taskmarket_get_task(invalid))

    def test_review_returns_metadata_without_storage_locations(self):
        opener = FakeOpener(
            [
                {
                    "id": "submission-1",
                    "workerAddress": "0xworker",
                    "fileUrl": "s3://secret/location",
                    "artifacts": [
                        {
                            "id": "artifact-1",
                            "fileName": "result.md",
                            "mimeType": "text/markdown",
                            "mediaKind": "text",
                            "sizeBytes": 42,
                            "storageUri": "s3://secret/location",
                        }
                    ],
                }
            ]
        )
        result = asyncio.run(Tools(opener=opener).taskmarket_review_submissions(TASK_ID))
        self.assertNotIn("storageUri", result)
        self.assertNotIn("fileUrl", result)
        self.assertIn("artifact_content_downloaded", result)
        self.assertIn("requires_human_review", result)

    def test_request_plan_enforces_maximum_spend_and_never_acts(self):
        tool = Tools(opener=FakeOpener({}))
        with self.assertRaises(ValueError):
            asyncio.run(
                tool.taskmarket_prepare_request(
                    "A sufficiently detailed task description",
                    "5",
                    24,
                    "report.md",
                    "4.99",
                )
            )
        result = json.loads(
            asyncio.run(
                tool.taskmarket_prepare_request(
                    "A sufficiently detailed task description",
                    "5",
                    24,
                    "report.md",
                    "5",
                )
            )
        )
        self.assertFalse(result["action_performed"])
        self.assertFalse(result["wallet_accessed"])
        self.assertTrue(result["fresh_user_authorization_required"])

    def test_no_money_or_submission_methods_are_exposed(self):
        names = {name for name in dir(Tools) if name.startswith("taskmarket_")}
        forbidden = {"create", "fund", "accept", "reject", "submit", "sign", "wallet"}
        self.assertFalse(any(word in name for name in names for word in forbidden))


if __name__ == "__main__":
    unittest.main()
