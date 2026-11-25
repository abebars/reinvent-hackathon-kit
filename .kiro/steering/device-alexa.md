---
inclusion: manual
---

# Device: Echo / Alexa

- Use the classic custom skill in `devices/alexa/` (Lambda + `interaction_model.json`, invocation "hack kit"). Alexa+ add-on paths are in Preview and need allowlisting, so don't depend on them today.
- Steps: create a custom skill in the Alexa developer console, paste the interaction model, deploy `lambda_function.py` as a Python 3.13 Lambda with `HACKKIT_API_URL` set and an Alexa Skills Kit trigger, set the skill endpoint to the Lambda ARN, enable testing, test in the simulator, then on the Echo (same Amazon account).
- Alexa allows about 8 seconds per reply. Keep agent replies short; do slow work after replying via `device_send`.
- Echo Show: `device_send(action="show")` + the dashboard in the Silk browser is the quickest visual.
