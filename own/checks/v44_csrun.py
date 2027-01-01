"""v44 (our code): entry point inside the sandbox for the OpenSalt chem_codesign CLI (unchanged).
argv: <src dir> <cli args...>; kickmix and the official verifiers come from $VQCC_COMP."""
import os, sys
sys.path[:0] = [sys.argv[1], os.environ["VQCC_COMP"] + "/kickmix", os.environ["VQCC_COMP"] + "/verifiers"]
from chem_codesign.cli import main
main(sys.argv[2:])
