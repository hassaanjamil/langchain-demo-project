import unittest
from contextlib import contextmanager
from datetime import date, time
from unittest.mock import Mock, patch

from agents.approval import agent
from agents.approval.pydantic.types import DateResponseFormat


class ApprovalAgentTests(unittest.TestCase):
    def test_build_agent_registers_structured_time_subagent(self):
        with (
            patch.object(agent, "build_ai_model"),
            patch.object(agent, "create_deep_agent") as create_deep_agent,
        ):
            agent.build_approval_agent()

        kwargs = create_deep_agent.call_args.kwargs
        self.assertNotIn("tools", kwargs)
        self.assertEqual(kwargs["response_format"], DateResponseFormat)
        self.assertEqual(kwargs["subagents"], [agent.time_converter])
        self.assertEqual(agent.time_converter["tools"], [agent.get_current_utc_time])
        self.assertEqual(agent.time_converter["response_format"], DateResponseFormat)

    def test_ask_formats_parent_structured_response(self):
        fake_agent = Mock()
        fake_agent.invoke.return_value = {
            "structured_response": {
                "date": date(2026, 11, 26),
                "time": time(4, 50, 11),
                "timezone": "UTC",
            }
        }

        with (
            patch.object(agent, "build_approval_agent", return_value=fake_agent),
            patch.object(agent, "langfuse_callbacks", return_value=[]),
        ):
            answer = agent.ask("What time is it?")

        self.assertEqual(answer, "Current time in UTC: November 26, 2026 04:50:11")

    def test_ask_records_agent_trace_input_and_output(self):
        fake_agent = Mock()
        fake_agent.invoke.return_value = {
            "structured_response": {
                "date": date(2026, 11, 26),
                "time": time(4, 50, 11),
                "timezone": "UTC",
            }
        }
        fake_observation = Mock()

        @contextmanager
        def fake_trace_agent_run(*args, **kwargs):
            yield fake_observation

        with (
            patch.object(agent, "build_approval_agent", return_value=fake_agent),
            patch.object(agent, "langfuse_callbacks", return_value=[]),
            patch.object(agent, "trace_agent_run", side_effect=fake_trace_agent_run),
        ):
            answer = agent.ask("What time is it?")

        self.assertEqual(answer, "Current time in UTC: November 26, 2026 04:50:11")
        fake_observation.update.assert_called_once_with(
            output="Current time in UTC: November 26, 2026 04:50:11"
        )

    def test_ask_reports_missing_structured_response(self):
        fake_agent = Mock()
        fake_agent.invoke.return_value = {"messages": []}

        with (
            patch.object(agent, "build_approval_agent", return_value=fake_agent),
            patch.object(agent, "langfuse_callbacks", return_value=[]),
        ):
            with self.assertRaisesRegex(
                RuntimeError, "did not return structured output from time_converter"
            ):
                agent.ask("What time is it?")


if __name__ == "__main__":
    unittest.main()
