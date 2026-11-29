import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from openai import OpenAI

from agents.approval import chat
from agents.approval.pydantic.types import AIModel
from llm import build_ai_model, build_openai_anthropic_api_client


class ApprovalChatTests(unittest.TestCase):
    def test_api_client_does_not_receive_model_at_initialization(self):
        required_env = {
            "CLAUDE_API_KEY": "test-key",
        }
        with (
            patch(
                "llm._required_env",
                side_effect=lambda name: required_env[name],
            ),
            patch("llm.OpenAI") as openai_client,
        ):
            build_openai_anthropic_api_client()

        openai_client.assert_called_once_with(
            api_key="test-key",
            base_url="https://api.anthropic.com/v1/",
        )

    def test_ask_passes_model_and_question_to_chat_completion(self):
        client = OpenAI(api_key="test-key")
        response = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="The answer."))]
        )
        create_completion = Mock(return_value=response)

        with (
            patch.object(chat, "build_ai_model", return_value=client),
            patch.object(chat, "_required_env", return_value="claude-model"),
            patch.object(
                client.chat.completions,
                "create",
                create_completion,
            ),
        ):
            answer = chat.ask("A custom question")

        self.assertEqual(answer, "The answer.")
        create_completion.assert_called_once_with(
            model="claude-model",
            messages=[
                {"role": "system", "content": chat.SYSTEM_PROMPT},
                {"role": "user", "content": "A custom question"},
            ],
        )

    def test_build_ai_model_returns_anthropic_openai_client(self):
        client = OpenAI(api_key="test-key")
        with patch(
            "llm.build_openai_anthropic_api_client",
            return_value=client,
        ):
            self.assertIs(
                build_ai_model(AIModel.OPENAI_ANTHROPIC_CHAT_API),
                client,
            )


if __name__ == "__main__":
    unittest.main()
