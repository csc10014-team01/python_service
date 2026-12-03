# Lab 08 – H2: Reading

I had not considered role-playing prompt injection, where an attacker attempts to make the assistant adopt an unauthorized role and bypass its original rules.

Our deterministic injection guard in `src/assistant_core/guard.py` can block recognized role-playing patterns before the request reaches the retrieval system or LLM.

## References

- [pytest – Get Started](https://docs.pytest.org/en/stable/getting-started.html)
- [OWASP – LLM01: Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)