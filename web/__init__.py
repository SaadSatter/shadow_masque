"""Browser build (T14): web/bridge.py runs the game in Pyodide; main.js draws it."""

try:                                    # only a `--rival tr3` build ships this module (P02-TR3-BUILD, #300)
    import sm_playtest
except ImportError:
    pass
else:
    sm_playtest.install()               # a no-op unless the build's rival.json (or SM_RIVAL) says tr3
