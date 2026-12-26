"""24.9.70: the offline GeoNames lookup (reverse_geocoder, CC BY) for the nightly jobs.
On the GitHub runner the package is missing; a pip install made while Python runs went into a site folder Python had not
put on its path, so the import still failed and the curated directory shrank to the places already geocoded (10,513 of
~99,700). It is now installed into a fixed folder that is put on the path explicitly."""
import os, sys, subprocess, importlib
DIR = os.path.join(os.environ.get('RUNNER_TEMP') or '/tmp', 'dm-pylib')
def load():
    try: import reverse_geocoder as rg; return rg
    except ImportError: pass
    if DIR not in sys.path: sys.path.insert(0, DIR)
    try: import reverse_geocoder as rg; return rg
    except ImportError: pass
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--target', DIR, 'reverse_geocoder'], timeout=240)
    importlib.invalidate_caches()
    import reverse_geocoder as rg
    return rg
