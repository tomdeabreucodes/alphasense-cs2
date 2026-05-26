# Triage report

## Assumptions
- The reported symptoms (e.g. "it hangs forever", "the answers are wrong") are past examples and possible leads, and are not necessarily all occurring in the context of this particular support case.
- The user is authenticating with valid credentials and the AlphaSense Agent API is at a normal operating status.

## Issues identified

Starting with the most impactful.

### 1. Infinite loop

- Inside the while loop which checks on progress, there is no exit condition for when progress equals 1.0 (100%)
- Assuming the client is set up correctly, and the search request succeeds, the loop will continue to loop indefinitely, presumably until the request times out and the script fails
    - This supports the symptom "it hangs forever"
- In order to test this I set up a mock client (`client.py`) which returns a completed dummy query with:
    - Progress: 1.0
    - Markdown: "This is a test markdown."
- When running the script, hooked up to the mock client, you can see the repeated print statement stuck on the first ticker despite it being at 100%. You can test this yourself by running `broken.py`:
```
[AAPL] Progress: 100%
[AAPL] Progress: 100%
[AAPL] Progress: 100%
```
- The fix is to change the comparator from `>1.0` to either `==1.0` or `>=1.0`. The latter is preferable, as a value of `>1.0` is plausible with rounding errors and would otherwise be missed.
- I have high confidence that this is a blocking bug with the users program and, as such, this would be the primary focus of my initial response

### 2. Client reuse scaling concerns

- The client is only initialised and authenticated once, then reused for multiple different queries.
- For a small number of tickers, this may work well, but it may suffer from scaling issues:
    - For a large number of tickers, or a longer running mode e.g. `deepResearch`, this could stack up and result in token expiry
    - On the surface, this could result in the symptoms of "slower than the docs say" or "it works for some tickers but not others"
    - This could be amplified by the lack of error handling/retry logic in the integration. It is unclear what happens in the event of a transient failure of `start_search` or `poll_conversation`

### 3. Optimisations/lack of API understanding

- The prompt is relatively generic. Context is essential when effectively using LLMs and I think "the answers are wrong" symptom could be indicative of this
    - LLMs are indeterministic by nature, and given insufficient context they can easily drift of course
    - The user may also wish to consider whether `useWebSearch` would be beneficial
    - Additionally, from the available code it appears the ticker is only passed in the prompt string. The client could theoretically extract it out and pass it as an actual filter in the request.
- This area is more subjective and lacks evidence from the details available in the script alone, but would be worthwhile next steps to pursue if the user was still facing issues after fixing the primary blocking bug

### Next steps

- If the customer came back confirming that the issue persisted, or a new one had cropped up, I would probe for more details, requesting the information outlined in [this section](https://developer.alpha-sense.com/agent-api/troubleshooting#getting-help) of the docs
- I would also consider the [debugging checklist](https://developer.alpha-sense.com/agent-api/troubleshooting#debug-checklist), and potentially requesting snippets of their client to verify the logic not covered by the integration