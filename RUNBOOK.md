# Polling loop never exits on completed query

## Summary

When a user reports issues with their workflow never completing or hanging on the first query, verify their conditional logic validates 100% progress as expected.

## Symptoms

- "My query never finishes"
- "Search hangs forever"
- "Request stuck on 100%"

## Diagnosis

- Ask the customer to share their polling loop or progress check.
- Look for any comparator that excludes `1.0` (typically `> 1.0` or `< 1.0` patterns).
- If you see `if result.progress > 1.0`, this is almost certainly your issue.

## Fix

Change the polling exit condition from:

```python
if result.progress > 1.0:
    break
```

to:

```python
if result.progress >= 1.0:
    break
```

## Why this happens

It is common for condition guards to check against the wrong boundary. The expected value for a completed search is exactly `1.0`, so a guard like `> 1.0` will never trigger and the loop will continue indefinitely.

Arguably, the check could instead use `== 1.0`. However, in the event of rounding errors this may result in an edge case where a completed search is missed, leaving the loop running indefinitely, unless you separately guard against `> 1.0`. Using `>= 1.0` covers both cases.
