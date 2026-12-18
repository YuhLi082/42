"""Answer generation with a small local language model."""

import re
from typing import Any, Dict, List, Tuple

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.utils import logging as hf_logging

from src.models import MinimalSource

DEFAULT_MODEL = "Qwen/Qwen3-0.6B"
SYSTEM_PROMPT = (
    "You answer questions about the vLLM codebase. Use only the "
    "provided context. Quote exact names of functions, classes, "
    "options and endpoints from the context. If the context does "
    "not contain the answer, say that you do not know. Answer in a "
    "few sentences."
)
_THINK = re.compile(r"<think>.*?</think>", re.DOTALL)


def read_span(source: MinimalSource, cache: Dict[str, str]) -> str:
    """Return the text a source points to, reading each file once.

    Args:
        source: File path and character range.
        cache: File contents already read, keyed by path.

    Returns:
        The referenced text, or an empty string if unreadable.
    """
    if source.file_path not in cache:
        try:
            with open(source.file_path, encoding="utf-8",
                      newline="") as f:
                cache[source.file_path] = f.read()
        except (OSError, UnicodeDecodeError):
            cache[source.file_path] = ""
    text = cache[source.file_path]
    return text[source.first_character_index:source.last_character_index]


class Generator:
    """Wraps the language model and the prompt strategy."""

    def __init__(
        self,
        model_name: str,
        max_context_tokens: int = 2500,
        max_new_tokens: int = 256,
    ) -> None:
        """Load the tokenizer and model on CPU.

        Args:
            model_name: Hugging Face model id.
            max_context_tokens: Token budget for retrieved snippets.
            max_new_tokens: Maximum length of a generated answer.
        """
        hf_logging.set_verbosity_error()
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model: Any = AutoModelForCausalLM.from_pretrained(model_name)
        self.model.eval()
        self.max_context_tokens = max_context_tokens
        self.max_new_tokens = max_new_tokens

    def _build_context(self, contexts: List[Tuple[str, str]]) -> str:
        """Join snippets, best first, until the token budget is used.

        Args:
            contexts: (file_path, text) pairs in ranking order.

        Returns:
            Context block for the prompt.
        """
        parts: List[str] = []
        used = 0
        for path, text in contexts:
            block = f"[Source: {path}]\n{text}\n"
            size = len(self.tokenizer.encode(block))
            if used + size > self.max_context_tokens:
                break
            parts.append(block)
            used += size
        return "\n".join(parts)

    def answer(self, question: str, contexts: List[Tuple[str, str]]) -> str:
        """Generate an answer grounded in the given snippets.

        Args:
            question: The user question.
            contexts: (file_path, text) pairs in ranking order.

        Returns:
            The model's answer as plain text.
        """
        context = self._build_context(contexts)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",
             "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ]
        prompt = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True,
            enable_thinking=False,
        )
        inputs = self.tokenizer(prompt, return_tensors="pt")
        with torch.no_grad():
            output = self.model.generate(
                **inputs,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
                temperature=None, top_p=None, top_k=None,
            )
        new_tokens = output[0][inputs["input_ids"].shape[1]:]
        text = str(self.tokenizer.decode(new_tokens,
                                         skip_special_tokens=True))
        return _THINK.sub("", text).strip()
