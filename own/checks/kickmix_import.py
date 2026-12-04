import hashlib, socket, sys, sysconfig
so_dir = sys.argv[1]
print("python", sys.version.split()[0], "cache_tag", sys.implementation.cache_tag,
      "EXT_SUFFIX", sysconfig.get_config_var("EXT_SUFFIX"))
try:
    socket.create_connection(("1.1.1.1", 443), timeout=3)
    print("NETWORK: reachable (isolation FAILED)")
except OSError as e:
    print("NETWORK: blocked", type(e).__name__)
so = so_dir + "/kickmix.so"
print("kickmix.so sha256", hashlib.sha256(open(so, "rb").read()).hexdigest())
sys.path.insert(0, so_dir)
try:
    import kickmix
except Exception as e:
    print("IMPORT FAILED:", type(e).__name__, e)
    raise SystemExit(1)
print("IMPORT OK:", kickmix.__file__)
for attr in ("__version__", "version", "VERSION"):
    if hasattr(kickmix, attr):
        v = getattr(kickmix, attr)
        print(attr, v() if callable(v) else v)
print("public names:", sorted(n for n in dir(kickmix) if not n.startswith("_")))
