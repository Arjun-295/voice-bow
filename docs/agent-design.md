# VoicePilot Agent Design

## ReAct Cycle
1. **Observe**: Receive page state (URL, title, interactable elements mapped to `e1`, `e2`, ...).
2. **Reason**: LLM evaluates current state against user goal, decides whether task is complete, needs more interaction, or requires human confirmation.
3. **Act**: LLM emits a single validated tool call (`open_url`, `click`, `type`, `press_key`, `scroll`).
4. **Observe**: Extension performs the action and responds with execution success + updated DOM state.

## Safety & Grounding
- The LLM never writes raw selectors or JavaScript strings.
- Element IDs are generated dynamically by `elementMapper.ts` on each DOM observation.
- High-risk operations (form submission with money/email/deletion) halt execution until confirmed via popup UI.
