"""Claude's lane: protection and emergency-close primitives for a future live Perps path.

Nothing in this package is wired into a running service. ``protection`` never opens or closes a position;
``closer`` can only close (reduce-only) and only through the gated ``PerpsLiveExecutionGateway``, so while live
trading is locked it sends nothing: see ``live_bot/README_HE.md``.
"""
