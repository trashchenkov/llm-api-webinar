"""Check request structure and correlation without calling any provider."""
import contextlib
import io
import json
import os
import unittest
from pathlib import Path
from unittest.mock import Mock

import httpx

ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC = json.loads((ROOT / "tests/fixtures/tool-contracts.json").read_text())
EXPECTED = {"level_id": "training-1", "boxes": 1, "undo_enabled": False}


def run(filename, namespace):
    code = ROOT / "notebook" / filename
    exec(compile(code.read_text(), str(code), "exec"), namespace)


class ToolContracts(unittest.TestCase):
    def setUp(self):
        original = Path.cwd()
        os.chdir(ROOT)
        self.addCleanup(os.chdir, original)
        self.namespace = {
            "json": json, "TOKEN": "test-token",
            "project_env": {"GPT2GIGA_API_KEY": "test-proxy"}, "studio_key": lambda: "test-studio",
            "CLASSIC_MODEL": "classic-example", "STUDIO_MODEL": "studio-example",
            "CLASSIC_V1": "https://api.giga.chat/v1", "CLASSIC_V2": "https://api.giga.chat/v2",
            "STUDIO": "https://api.aistudio.giga.chat/v1",
            "classic_tls": True,
        }
        run("tool-example.py", self.namespace)
        run("tool-http.py", self.namespace)
        self.exchanges = []

        def exchange(route, step, url, body, *, headers, **kwargs):
            self.assertTrue(headers)
            self.exchanges.append((route, step, url, body))
            return SYNTHETIC[route][str(step)]

        self.namespace["model_exchange"] = exchange

    def test_http_failure_is_not_replaced_by_a_response(self):
        ns = {"json": json}
        run("tool-http.py", ns)
        url = "https://example.org/v1/chat/completions"
        request = httpx.Request("POST", url)
        ns["httpx"] = Mock()
        ns["httpx"].post.return_value = httpx.Response(503, request=request)
        headers, body = {"Authorization": "Bearer test-secret"}, {"model": "test"}
        with contextlib.redirect_stdout(io.StringIO()) as output, self.assertRaises(httpx.HTTPStatusError):
            ns["model_exchange"]("chat-completions", 1, url, body, headers=headers)
        ns["httpx"].post.assert_called_once_with(url, headers=headers, json=body, verify=True, timeout=60)
        self.assertNotIn("test-secret", output.getvalue())

    def test_function_rejects_unexpected_operations_and_arguments(self):
        f = self.namespace["execute_tool"]
        self.assertEqual(f("get_level_stats", {"level_id": "training-1"}), EXPECTED)
        for name, args in (("exec", {"level_id": "training-1"}), ("get_level_stats", {}),
                           ("get_level_stats", {"level_id": "training-2"}),
                           ("get_level_stats", {"level_id": ["training-1"]})):
            with self.subTest(name=name, args=args), self.assertRaises(ValueError):
                f(name, args)
        with self.assertRaises(ValueError):
            self.namespace["single_call"]([])
        with self.assertRaises(ValueError):
            self.namespace["single_call"]([{}, {}])

    def test_studio_step_one_does_not_execute_the_tool(self):
        executions = []
        execute = self.namespace["execute_tool"]

        def record(name, args):
            executions.append((name, args))
            return execute(name, args)

        self.namespace["execute_tool"] = record
        with contextlib.redirect_stdout(io.StringIO()):
            run("tool-ai-studio.py", self.namespace)
            self.assertEqual([x[1] for x in self.exchanges], [1])
            self.assertEqual(executions, [])
            run("tool-ai-studio-result.py", self.namespace)
            self.assertEqual([x[1] for x in self.exchanges], [1])
            self.assertEqual(executions, [("get_level_stats", {"level_id": "training-1"})])
            run("tool-ai-studio-reply.py", self.namespace)
        self.assertEqual([x[1] for x in self.exchanges], [1, 2])
        self.assertEqual(len(executions), 1)

    def test_five_requests_and_results(self):
        names = ("tool-classic-v1.py", "tool-classic-v2.py", "tool-ai-studio.py",
                 "tool-ai-studio-result.py", "tool-ai-studio-reply.py", "tool-responses.py", "tool-messages.py")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            for name in names:
                run(name, self.namespace)
                self.assertEqual(self.namespace["result"], EXPECTED, name)
        self.assertEqual(out.getvalue().count("Ответ модели: В уровне один ящик"), 5)
        self.assertEqual([row[1] for row in self.exchanges], [1, 2] * 5)
        paths = [self.exchanges[i][2] for i in range(0, 10, 2)]
        self.assertEqual(paths, [
            "https://api.giga.chat/v1/chat/completions", "https://api.giga.chat/v2/chat/completions",
            "https://api.aistudio.giga.chat/v1/chat/completions",
            "http://127.0.0.1:8090/v1/responses", "http://127.0.0.1:8090/v1/messages",
        ])
        bodies = [row[3] for row in self.exchanges]
        spec = self.namespace["TOOL_SPEC"]
        self.assertEqual(bodies[0]["functions"], [spec])
        self.assertEqual(bodies[2]["tools"], [{"functions": {"specifications": [spec]}}])
        self.assertEqual(bodies[4]["tools"], [{"type": "function", "function": spec}])
        self.assertEqual(bodies[6]["tools"], [{"type": "function", **spec}])
        self.assertEqual(bodies[8]["tools"][0]["input_schema"], spec["parameters"])
        v1, v2, chat, responses, messages = bodies[1::2]
        self.assertEqual(v1["messages"][1]["functions_state_id"], "example_state_v1")
        self.assertEqual(v1["messages"][-1]["role"], "function")
        self.assertEqual(json.loads(v1["messages"][-1]["content"]), EXPECTED)
        self.assertEqual(v2["messages"][1]["tool_state_id"], "example_state_v2")
        self.assertEqual(v2["messages"][-1]["role"], "tool")
        self.assertEqual(v2["messages"][-1]["content"][0]["function_result"]["result"], EXPECTED)
        self.assertEqual(chat["messages"][-1]["tool_call_id"], chat["messages"][1]["tool_calls"][0]["id"])
        self.assertEqual(json.loads(chat["messages"][-1]["content"]), EXPECTED)
        self.assertEqual(responses["input"][-1]["call_id"], responses["input"][1]["call_id"])
        self.assertNotEqual(responses["input"][-1]["call_id"], responses["input"][1]["id"])
        self.assertFalse(responses["store"])
        self.assertEqual(json.loads(responses["input"][-1]["output"]), EXPECTED)
        self.assertEqual(messages["messages"][-1]["role"], "user")
        self.assertEqual(messages["messages"][-1]["content"][0]["tool_use_id"],
                         messages["messages"][1]["content"][0]["id"])
        self.assertEqual(json.loads(messages["messages"][-1]["content"][0]["content"]), EXPECTED)


if __name__ == "__main__":
    unittest.main()
