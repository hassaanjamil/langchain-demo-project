import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

import observability


class ObservabilityTests(unittest.TestCase):
    def test_noops_when_langfuse_is_not_configured(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(observability.langfuse_callbacks(), [])

            with observability.trace_agent_run("run-agent", input="question") as obs:
                self.assertIsNone(obs)

            observability.shutdown_langfuse()

    def test_get_client_configures_environment_and_span_filter(self):
        env = {
            "LANGFUSE_PUBLIC_KEY": "pk-lf-test",
            "LANGFUSE_SECRET_KEY": "sk-lf-test",
            "LANGFUSE_BASE_URL": "https://us.cloud.langfuse.com",
            "LANGFUSE_TRACING_ENVIRONMENT": "development",
        }
        with (
            patch.dict(os.environ, env, clear=True),
            patch.object(observability, "_client", None),
            patch.object(observability, "Langfuse") as langfuse_cls,
        ):
            client = observability.get_langfuse_client()

        self.assertIs(client, langfuse_cls.return_value)
        langfuse_cls.assert_called_once_with(
            public_key="pk-lf-test",
            secret_key="sk-lf-test",
            base_url="https://us.cloud.langfuse.com",
            environment="development",
            should_export_span=observability._should_export_span,
        )

    def test_langfuse_callbacks_returns_handler_when_configured(self):
        env = {
            "LANGFUSE_PUBLIC_KEY": "pk-lf-test",
            "LANGFUSE_SECRET_KEY": "sk-lf-test",
        }
        with (
            patch.dict(os.environ, env, clear=True),
            patch.object(observability, "_client", Mock()),
            patch.object(observability, "CallbackHandler") as handler_cls,
        ):
            callbacks = observability.langfuse_callbacks()

        self.assertEqual(callbacks, [handler_cls.return_value])

    def test_trace_agent_run_sets_root_observation_and_trace_attributes(self):
        fake_observation = MagicMock()
        fake_client = MagicMock()
        fake_client.start_as_current_observation.return_value.__enter__.return_value = (
            fake_observation
        )
        propagation_context = MagicMock()
        propagation_context.__enter__.return_value = None

        env = {
            "LANGFUSE_PUBLIC_KEY": "pk-lf-test",
            "LANGFUSE_SECRET_KEY": "sk-lf-test",
            "LANGFUSE_TRACING_ENVIRONMENT": "development",
        }
        metadata = {"agent": "approval", "feature": "approval-agent"}
        with (
            patch.dict(os.environ, env, clear=True),
            patch.object(observability, "_client", fake_client),
            patch.object(
                observability,
                "propagate_attributes",
                return_value=propagation_context,
            ) as propagate_attributes,
        ):
            with observability.trace_agent_run(
                "run-approval-agent",
                input="What time is it?",
                metadata=metadata,
                tags=["approval-agent"],
            ) as observation:
                self.assertIs(observation, fake_observation)
                observation.update(output="Current time in UTC: ...")

        fake_client.start_as_current_observation.assert_called_once_with(
            as_type="agent",
            name="run-approval-agent",
            input="What time is it?",
            metadata=metadata,
        )
        propagate_attributes.assert_called_once_with(
            trace_name="run-approval-agent",
            metadata=metadata,
            tags=["approval-agent"],
            environment="development",
        )
        fake_observation.update.assert_called_once_with(
            output="Current time in UTC: ..."
        )

    def test_span_filter_drops_duplicate_provider_and_middleware_spans(self):
        anthropic_span = SimpleNamespace(
            name="anthropic.messages.create",
            instrumentation_scope=SimpleNamespace(name="com.anthropic.sdk.python"),
        )
        middleware_span = SimpleNamespace(
            name="PatchToolCallsMiddleware.before_agent",
            instrumentation_scope=SimpleNamespace(name="langfuse-sdk"),
        )
        agent_span = SimpleNamespace(
            name="run-approval-agent",
            instrumentation_scope=SimpleNamespace(name="langfuse-sdk"),
        )

        self.assertFalse(observability._should_export_span(anthropic_span))
        self.assertFalse(observability._should_export_span(middleware_span))
        self.assertTrue(observability._should_export_span(agent_span))

    def test_shutdown_flushes_and_shuts_down_client(self):
        fake_client = Mock()
        env = {
            "LANGFUSE_PUBLIC_KEY": "pk-lf-test",
            "LANGFUSE_SECRET_KEY": "sk-lf-test",
        }
        with (
            patch.dict(os.environ, env, clear=True),
            patch.object(observability, "_client", fake_client),
        ):
            observability.shutdown_langfuse()

        fake_client.flush.assert_called_once_with()
        fake_client.shutdown.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
