# Ideas and future features

A running log of ideas for the Karamjit digital twin. New ideas go at the top. Each one notes where it came from, when it would make sense, and how we'd test it.

## Local fine-tuned model for the script rewriter

- **Raised by:** Bhanu, 10 December 2026
- **Status:** Parked until the daily workflow is finalised and the pilot has run
- **Idea:** Swap the hosted model behind the rewriter for an open-source model that runs locally on an NVIDIA DGX Spark and is fine-tuned to this workflow. Building a model from scratch is ruled out, because the data and compute needed are far beyond what this project has.
- **When:** After the pilot, once there are roughly 50 to 100 scripts Karamjit has approved or revised himself. His own revisions are the most valuable training signal; his 1,233 articles teach style but not his spoken voice.
- **Approach:**
  1. Pick an open model in the 8 to 70 billion parameter range and LoRA fine-tune it on his articles plus the approved draft-to-final pairs (`approved/` in the project files).
  2. Run it locally on the DGX Spark.
  3. Blind-test it against the current rewriter on new scripts, with Karamjit picking the better version without knowing which is which.
  4. Keep a frontier model for the fact-check step either way, since accuracy matters more than cost there.
- **Optional later:** Test open-source voice and lip-sync models on the Spark as a cost saver against the paid avatar and voice tools.
- **What would make it worth switching:** Karamjit prefers the local model's drafts at least as often as the current rewriter's, and his edit time per script doesn't go up.
