"""Run the real `python -m server` with one injected TR-3 inference error (evidence only; the server code is unchanged)."""
import sys, os
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.dirname(__file__))
import inject; inject.install()
from server.__main__ import main
sys.exit(main(sys.argv[1:]))
