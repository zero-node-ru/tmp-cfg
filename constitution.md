# Constitution & AI Rules (Spec-Kit)
- Use raw GitHub links for context ingestion.
- Keep specs modular and concise.
## Output & URL Formatting Rules (Strict)
- The mobile chat UI automatically truncates or strips raw GitHub links in AI responses.
- **NEVER** output unbroken `raw . githubusercontent . com` URLs in text, JSON, or code blocks.
- **Method 1 (For plain text / JSON / human reading):** Always put spaces around dots in the domain:
  `https://raw . githubusercontent . com/zero-node-ru/tmp-cfg/main/INDEX.md`
- **Method 2 (For copy-pasteable bash / curl commands):** Always split the domain using a bash variable `${U}` so the user can run it without manual editing:
  `U="https://raw.githubusercontent" && curl -s "${U}.com/zero-node-ru/tmp-cfg/main/INDEX.md"`
