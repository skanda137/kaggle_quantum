"""Run an official verifier script unchanged. argv: <kickmix_dir> <verifier.py> [verifier args...]"""
import runpy, sys
kickmix_dir, script = sys.argv[1], sys.argv[2]
sys.path.insert(0, kickmix_dir)
sys.argv = [script] + sys.argv[3:]
runpy.run_path(script, run_name="__main__")
