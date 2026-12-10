"""Run with: PYTHONPATH=src python -m unittest discover tests"""

import unittest
from unittest import mock

import httpx

from bitbucket_client import BitbucketClient
from config import BitbucketConfig

CFG = BitbucketConfig("https://api.bitbucket.org/2.0", "t", None, None, "ws")


class Client(unittest.TestCase):
    def setUp(self):
        self.client = BitbucketClient(CFG)
        self.resp = mock.Mock(**{"json.return_value": {"values": []}})

    def test_steps_are_not_cut_at_ten(self):
        with mock.patch.object(self.client._client, "get", return_value=self.resp) as get:
            self.client.list_pipeline_steps("ws", "repo", "p")
        self.assertEqual(get.call_args.kwargs["params"], {"pagelen": 100})

    def test_merge_strategy_is_sent_as_bitbucket_spells_it(self):
        with mock.patch.object(self.client._client, "post", return_value=self.resp) as post:
            self.client.merge_pull_request("ws", "repo", "1", strategy="merge-commit")
        self.assertEqual(post.call_args.kwargs["json"], {"merge_strategy": "merge_commit"})

    def test_an_error_carries_bitbucket_s_reason(self):
        reason = {"type": "error", "error": {"message": "You can't merge until you have at least 1 approval."}}
        self.client._client._transport = httpx.MockTransport(lambda req: httpx.Response(400, json=reason))
        with self.assertRaisesRegex(httpx.HTTPStatusError, "400 .*at least 1 approval"):
            self.client.merge_pull_request("ws", "repo", "1")


if __name__ == "__main__":
    unittest.main()
