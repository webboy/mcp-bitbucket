"""Run with: PYTHONPATH=src python -m unittest discover tests"""

import unittest
from unittest import mock

from bitbucket_client import BitbucketClient
from config import BitbucketConfig


class Pipelines(unittest.TestCase):
    def setUp(self):
        self.client = BitbucketClient(BitbucketConfig("https://api.bitbucket.org/2.0", "t", None, None, "ws"))
        self.resp = mock.Mock(**{"json.return_value": {"values": []}, "text": "log"})

    def test_runs_are_newest_first_with_filters(self):
        with mock.patch.object(self.client._client, "get", return_value=self.resp) as get:
            self.client.list_pipelines("ws", "repo", limit=5, target_branch="main")
        self.assertEqual(get.call_args.args[0], "/repositories/ws/repo/pipelines/")
        self.assertEqual(get.call_args.kwargs["params"], {"pagelen": 5, "target.branch": "main", "sort": "-created_on"})

    def test_step_logs_follow_the_redirect_as_octet_stream(self):
        with mock.patch.object(self.client._client, "get", return_value=self.resp) as get:
            self.assertEqual(self.client.get_pipeline_step_logs("ws", "repo", "p", "s"), "log")
        self.assertEqual(get.call_args.kwargs["headers"], {"Accept": "application/octet-stream"})
        self.assertTrue(get.call_args.kwargs["follow_redirects"])


if __name__ == "__main__":
    unittest.main()
