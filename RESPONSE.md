I'm sorry to hear your workflow has stopped working. I'll be working with you to get you back up and running as quickly as possible.

Having reviewed the code snippet shared, I suspect the issue is with this condition:
```
if result.progress > 1.0:
```

Your break conditions check for `<1.0`, and `>1.0`, but a completed search will return a progress of exactly `1.0`, which is not captured here. As such, the loop will continue indefinitely (or the request eventually times out) and the rest of the code will never run, even if the markdown is available.

I reproduced this issue locally and was able to successfully generate responses after patching the above condition to:
```
if result.progress >= 1.0:
```

Please could you update the condition and retry your script. Let me know if the issue persists, or if there are any other problems you are actively facing and I will be happy to assist.

Best,
Tom