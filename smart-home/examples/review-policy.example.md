# Review policy

What sends a change back, and what's only a note. Notes are written down but never cost another round.

## Sends the change back
- It doesn't do what the task asked, in ordinary use. Say who does what and what goes wrong.
- It makes a document, comment or claim untrue.
- It adds machinery the task didn't ask for and no real failure needs. Say what to remove.
- It writes anything toward the plug or the hub. The dashboard is read-only; a write switches a real device in a real home.
- A raw reading reaches the page unformatted. `app.js` renders tile values with `innerHTML`, so raw CSE text is an injection path and a broken tile.
- A test calls a real hub or device address. That test switches or reads a real home and fails whenever the hub is off. **Checked by script, don't re-judge it:** `smart_home_center/tests/test_no_real_addresses.py`.

## Only a note
- Naming and wording, including an oddly worded log message. Nobody in the house reads it.
- A different shape that behaves the same, including tiles still loading one after another. That is today's behaviour and Plug watch didn't ask to change it.
- The cost shows three decimals instead of two. The number is right, and FR-2 only shows two in its example. If it matters, the `€25.06` acceptance test catches it, not a review round.
- A guard against an input the real system never sends.
- How a test asserts something (as long as it can fail for the right reason).
