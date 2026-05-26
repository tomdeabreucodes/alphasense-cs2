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
- The fix is to change the comparator from `> 1.0` to either `== 1.0` or `>= 1.0`. The latter is preferable, as a returned value greater than 1.0 is plausible due to floating point rounding and would otherwise be missed.
- I have high confidence that this is a blocking bug with the user's program and, as such, this would be the primary focus of my initial response.

### 2. Client reuse scaling concerns

- The client is only initialised and authenticated once, then reused for multiple different queries.
- For a small number of tickers, this may work well, but it may suffer from scaling issues:
  - For a large number of tickers, or a longer running mode e.g. `deepResearch`, this could exceed the token lifetime resulting in unexpected behaviour or delays
  - On the surface, this could result in the symptoms of "slower than the docs say" or "it works for some tickers but not others"
  - This could be amplified by the lack of error handling/retry logic in the integration. It is unclear what happens in the event of a transient failure of `start_search` or `poll_conversation`
  - Could consider batching tickers and authenticating at the start of each batch
- I am reasonably confident that there are actionable improvements the user can make here, but I cannot say with confidence that this is resulting in their workflow breaking without seeing how the client handles failures under the hood.

### 3. Optimisations/lack of API understanding

- The prompt is relatively generic. Context is essential when effectively using LLMs and I think "the answers are wrong" symptom could be indicative of this. I would explain the following to the user to coach them towards a better performing query:
  - LLMs are non-deterministic by nature, and given insufficient context they can easily drift off course
  - Consider using `useWebSearch` to expand the search beyond the AlphaSense content library
  - The available code demonstrates the ticker is passed in the prompt string. You could consider using the filters section to explicitly filter specific [companies](https://developer.alpha-sense.com/agent-api/gensearch#company-filters) if your client does not already handle this.
- This area is more subjective and lacks evidence from the details available in the script alone, but would be worthwhile next steps to pursue if the user was still facing issues after fixing the primary blocking bug
- Similarly to #2, from what's available, I think there is room to improve and optimise this workflow, but insufficient evidence that any of this is directly leading to a critical failure.

## Ruled out

1. Invalid ticker symbols
   - The tickers are hard coded in plaintext, so I considered the possibility of invalid tickers contributing to the search "working for some tickers but not for others"
   - The hardcoded tickers (AAPL, MSFT, NVDA, GOOGL, AMZN) are all valid major US equities, so I discounted this as a possible cause
2. Citations
   - There was no evidence in the script of logic related to citations
   - I would require example markdown to create test cases with and explore further

## Prevention

- I would consider adding a docs entry in the [GenSearch Issues](https://developer.alpha-sense.com/agent-api/troubleshooting#gensearch-issues) section of the troubleshooting page. There are already multiple references to issues relating to checking the progress value, so this would be a natural opportunity to highlight the error to the user and prevent a future ticket of this nature.
> **Polling loop never exits** - progress reaches exactly 1.0 on completion. Exit when progress >= 1.0; a > 1.0 check will never match and the loop will run until timeout.