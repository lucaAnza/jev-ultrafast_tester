<img src="docs/banner.svg" alt="Jev Ultrafast · Browser Use × TypeSafe" width="100%" />

# Jev Ultrafast ⚡

> [!IMPORTANT]
> **BU Ultrafast, Browser Use Cloud's own hosted agent, is live on every plan.** Set `model: "bu-ultrafast"` to use it.
> **[Learn more](https://browser-use.com/ultrafast?utm_source=github&utm_medium=readme&utm_campaign=jev-ultrafast)** · **[Open Browser Use Cloud](https://cloud.browser-use.com?utm_source=github&utm_medium=readme&utm_campaign=jev-ultrafast)**

**An end-to-end website tester with a dynamic, indexed action space.**

Enter a website URL and one testing goal, then choose a System One decision model. [TypeSafe's Jev](https://docs.typesafe.ai/introduction) or Drex Max through OpenRouter picks an operation and an observed element. A small LLM writes text only when the operation is `TYPE_TEXT`, while the inspector records each action and its observed result.

[Read the loop](jev_ultrafast/agent.py) · [Historical measurements](docs/performance.md)

## The action space

Every observation produces a new element table:

```text
[1] button    Change ticket type · Round trip
[2] combobox  Where from?        · San Francisco
[3] combobox  Where to?          · empty
[4] textbox   Departure          · empty
...
```

The operations are `CLICK`, `TYPE_TEXT`, `SELECT`, `SCROLL_UP`, `SCROLL_DOWN`, `WAIT`, `DONE`, and `BLOCKED`. Only supported operations and targets are offered.

```text
                     one System One request
                     ┌───────────────────────────┐
page → element table → operation                 │
                     │ click_target              │
                     │ type_text_target          │
                     │ select_target, if present │
                     └─────────────┬─────────────┘
                         use the matching target
                                   │
                    CLICK [7] ─────┤──→ browser
                TYPE_TEXT [3] ─────┘
                          ↓
                   small LLM → text → browser
```

Target questions are speculative. If the operation is `CLICK`, only `click_target` can execute. Two decisions, **one network round trip**. Each target head contains only compatible elements. Native dropdown choices carry an observed element/option index.

There are no site-specific action scripts or prepared field strings in the policy. The Flights example supplies a goal and independently verifies the outcome. The screenshot renderer adds labels afterward; it does not drive the browser.

## Try it

```bash
git clone https://github.com/browser-use/jev-ultrafast.git
cd jev-ultrafast
uv sync
cp .env.example .env
# Add the selected decision-provider key and TEXT_MODEL_API_KEY.
uv run jev
```

Open **http://127.0.0.1:8766** and choose a testing mode. **Classic Jev Ultrafast** accepts one website URL and one goal, then exposes **Start test → Run automatically** along with the full inspector. **End-to-End Tester** accepts a website URL and a JSON file containing `tests`, where every test has a unique `id` and a natural-language `description`. It can run one test or the complete suite, shows each choice while it runs, and keeps every result and Browser Harness action list in server memory. One `jev_ultrafast/logs/jev-suite-<timestamp>.log` file contains all suite decisions under `TEST_0`, `TEST_1`, and subsequent headings.

The classic inspector shows numbered elements, operation probabilities, target probabilities, executed actions, and a Browser Harness command trail. **Choose next** pauses before execution; **Execute choice** previews the command while it is in flight.

Both screenshot options are off by default. **Send current view to Jev** adds the current JPEG once to the shared TypeSafe state for every decision request, alongside the structured page and indexed elements. The setting is applied again before every prediction, so it can be changed during a run; the label confirms whether it is active. It uses TypeSafe's experimental [image request format](https://docs.typesafe.ai/images) and is available only with **Jev AI · TypeSafe**. **Save each step screenshot** stores the initial view and every observed action result in a separate `jev_ultrafast/logs/jev-screenshots-<timestamp>/` directory; it can be enabled independently.

Every **Start test** creates a separate `jev_ultrafast/logs/jev-decisions-<timestamp>.log` file. The exact request is written immediately before it is sent, including image asset data when enabled, the provider URL, and non-secret feature headers. Authorization tokens are never logged. Each decision response follows as `Decision N - <selected element>`, with its input/output token counts, cumulative counts, and structured JSON output. The same per-request token counts are printed in the server terminal.

Chrome connects through [Browser Harness](https://github.com/browser-use/browser-harness), installed by `uv sync`. Run `uv run browser-harness --doctor` if it needs connecting. Allow remote debugging in Chrome when prompted.

`TEXT_MODEL_API_KEY` is an OpenRouter key in the example configuration. The sample configuration uses `google/gemma-4-31b-it:free` with reasoning disabled; `inception/mercury-2.5`, GLM, and DeepSeek can also use the OpenAI-compatible text helper when configured with the appropriate model and endpoint.

At the start of each test, choose **Jev AI · TypeSafe** or **Drex Max · OpenRouter** in the inspector. The choice selects the matching server-side model and endpoint; credentials remain in `.env`:

```dotenv
TYPESAFE_API_KEY=your_typesafe_key
OPENROUTER_API_KEY=your_openrouter_key
```

Drex Max is a System One decision model, not a chat/text model. The adapter sends the same page state and typed operation/target heads to OpenRouter's `POST /api/alpha/decisions` endpoint. `TYPE_TEXT` still uses the separately configured text helper.

## Use the library

```python
from jev_ultrafast import Agent

with Agent(
    "http://127.0.0.1:8000/",
    "Test the login flow end to end using clearly synthetic data. "
    "Stop when the authenticated page is visible or a functional bug blocks progress.",
    model_screenshots=False,
) as agent:
    for state in agent.run():
        print(state["elapsed_ms"], state["status"])
```

Run with `uv run --env-file .env python your_script.py`. The same policy can run a different task:

```bash
uv run --env-file .env python examples/run.py \
  --url http://127.0.0.1:8000/ \
  --goal 'Test the primary user flow end to end and stop at the first functional bug.'
```

## Why it moves

- **One request per decision cycle.** Operation and target heads share the same observed state.
- **No model screenshots by default.** Jev consumes structured state unless image mode is explicitly enabled. The inspector's live preview and optional saved step images remain separate concerns.
- **One browser call per snapshot.** Read visible controls, their names, values, and text atomically. Keep references to the actual DOM nodes.
- **Validate the selected target.** Clicks check the document, form values, target, and nearby context. Animation alone does not force another prediction. Resolve current geometry and reject covered controls before input.
- **Wait for useful state.** After typing into a combobox, wait for visible suggestions, capped at 200 ms. Other interactions get at most two animation frames or 50 ms. These reads happen after execution is logged.
- **Keep hidden tabs rendering.** Focus emulation prevents background animation throttling without switching Chrome's visible tab.
- **Send visible text.** Offscreen article bodies and footers do not fill the model context.
- **Reuse an interrupted text request.** A generated value survives a stale-page retry only if the entire text-helper input is unchanged.

Every executed target is resolved from an observed node. The executor rechecks page freshness and click occlusion. Model output never becomes selectors, coordinates, shell commands, or executable JavaScript. Text-helper output must parse as a small JSON object before typing.

## Small enough to read

| File | Job |
| --- | --- |
| [agent.py](jev_ultrafast/agent.py) | The complete loop and text-helper handoff |
| [snapshot.js](jev_ultrafast/snapshot.js) | Atomic DOM snapshot, indexed controls, freshness guards |
| [browser.py](jev_ultrafast/browser.py) | Browser connection, current geometry, execution |
| [model.py](jev_ultrafast/model.py) | Dynamic operation/target heads and text generation |
| [config.py](jev_ultrafast/config.py) | Project configuration and `.env` loading |
| [run_log.py](jev_ultrafast/run_log.py) | Model request and response logs |
| [questions.py](jev_ultrafast/questions.py) | Model instructions |
| [demo.py](jev_ultrafast/demo.py) | Local end-to-end test inspector |
| [test_suite.py](jev_ultrafast/test_suite.py) | JSON suite validation and in-memory test results |

## Evidence and limits

The archived benchmark video is a **7,073 ms** Google Flights run from the earlier general-purpose demo. Timing starts after initial page observation and includes model calls, generated text, browser work, stale decisions, and loading waits. A fresh independent check verified the route, date, and visible results. The current UI is dedicated to end-to-end software testing and accepts an explicit starting URL instead of preset scenarios.

In six alternating runs with identical models and settings, both versions passed **3/3**. Median task time went from **9.450 s → 7.092 s**, a **25% reduction**; median browser protocol calls went from **1,092 → 101**. This is three repeats of one task on one browser profile, not a general reliability benchmark.

The same policy opened the requested Wikipedia article in **2.798 s** and passed a local hotel search/filter task in **1.896 s**. Runs, failures, source hashes, and measurement boundaries are in [performance.md](docs/performance.md).

A `DONE` choice still requires independent outcome verification. The DOM reader handles common HTML and ARIA controls, not the full accessible-name specification. Shadow roots, frames, canvas, uploads, pop-up tabs, nested scrolling, and arbitrary keyboard widgets remain outside this MVP. Owned tabs share the existing Chrome profile.

## Development

Use the [Django playground](django_playground/README.md) for a local shop with deliberate navigation, cart, and checkout bugs and a ready-to-upload Jev suite.

```bash
uv run ruff check .
uv run pytest
node --check jev_ultrafast/static/app.js
node --check jev_ultrafast/snapshot.js
uv build
```

Tests under `jev_ultrafast/tests/` are offline. Recording helpers can make paid API calls. `uv run python jev_ultrafast/scripts/render_demo.py <recording-folder>` renders a verified Flights run at 1× and crops out the Google account strip. Credentials and raw traces stay ignored.

---

[Browser Use](https://github.com/browser-use/browser-use) · [Browser Harness](https://github.com/browser-use/browser-harness) · [TypeSafe speculative fan-out](https://docs.typesafe.ai/patterns/fan-out)
