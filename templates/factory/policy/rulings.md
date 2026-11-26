# Rulings

One entry per question your maintainers already answered. Every step reads this before it asks a person
anything. A question answered here is settled: cite the ruling and move on. A ruling about one piece of work goes
on that piece of work, not here.

Format: **the question** - the answer. Rests on: the document it comes from, if any.

- **Where does a new background service live?** EXAMPLE: In `services/<name>/`, with its own Dockerfile and README.
  Rests on: `docs/architecture.md`.
- **May an agent change the existing test suite?** EXAMPLE: Only to add tests. Changing or deleting an existing test
  is a question for a person.
- **How are true/false values stored?** EXAMPLE: Lowercase `true` and `false`.
- **Which units do we show users?** EXAMPLE: The units the product team picked in `docs/style.md`, converted where
  they're shown, stored as the source reports them.
