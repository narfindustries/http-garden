import io
import subprocess
import unittest
from contextlib import redirect_stdout
from unittest.mock import mock_open, patch

import yaml

from tools import update


class UpdateTest(unittest.TestCase):
    def test_branch_name_is_matched_literally(self) -> None:
        compose = """\
services:
  eclipse_jetty:
    build:
      args:
        APP_REPO: https://example.invalid/jetty
        APP_BRANCH: jetty-12.1.x
        APP_VERSION: old
"""
        exact_sha = "a" * 40
        other_sha = "b" * 40
        refs = f"{other_sha}\trefs/heads/jetty-12-1-x\n{exact_sha}\trefs/heads/jetty-12.1.x\n"
        output = io.StringIO()

        with (
            patch("builtins.open", mock_open(read_data=compose)),
            patch.object(
                update.subprocess,
                "run",
                return_value=subprocess.CompletedProcess([], 0, refs.encode("ascii")),
            ),
            redirect_stdout(output),
        ):
            update.main()

        services = yaml.safe_load(output.getvalue())["services"]
        args = services["eclipse_jetty"]["build"]["args"]
        self.assertEqual(args["APP_VERSION"], exact_sha)
