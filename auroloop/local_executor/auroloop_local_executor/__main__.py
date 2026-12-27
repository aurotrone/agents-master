"""`python -m auroloop_local_executor`, the autostart command when no
`auroloop-shim` console script can be found."""

from auroloop_local_executor.cli import main

if __name__ == "__main__":
    main()
