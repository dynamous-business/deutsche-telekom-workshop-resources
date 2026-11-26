# Land policy

Start in shadow. The land gate asks before every merge and tells you what this policy WOULD have done. Compare
that with your own calls for a few weeks before you let it act.

## May merge without asking (once the shadow agrees with you)
- EXAMPLE: A change limited to one UI area, with its tests, when:
  - the full test suite passes at the change's latest commit;
  - the change touches nothing outside that area;
  - all three checks approved it.

## Always asks
- EXAMPLE: Anything that adds a service, a database or a dependency.
- EXAMPLE: Anything touching authentication, billing or permissions.

## After it merges
- The test suite passes on the branch. If it doesn't, a fix is ordered automatically.
- Merge as one squashed commit.
