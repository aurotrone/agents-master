"""What the standalone `auroloop-tray` runs (auroloop-shim.spec): the tray
program, which on Windows is a windowed program beside `auroloop-shim`.

Setup and the updater start this program for a moment's work of their own
(auroloop_local_executor/tray/hooks.py), which is answered first, before the
tray itself is loaded."""

import sys

from auroloop_local_executor.tray import hooks

answered = hooks.answer(sys.argv[1:])
if answered is None:
    from auroloop_local_executor.tray.app import main

    answered = main()
raise SystemExit(answered)
