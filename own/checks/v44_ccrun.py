"""v44 (our code): entry point inside the sandbox. Puts the extracted OpenSalt source on sys.path and runs its
chem_compiler CLI unchanged. argv: <src dir> <cli args...>"""
import sys
sys.path.insert(0, sys.argv[1])
from chem_compiler.cli import main
sys.exit(main(sys.argv[2:]))
