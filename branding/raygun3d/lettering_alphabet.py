"""genlogos.py rewrites its files on import, so load a private copy of it."""
import contextlib
import importlib.util
import io
import os
import shutil
import tempfile


def load():
    tmp = tempfile.mkdtemp()
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "genlogos.py"), tmp)
    spec = importlib.util.spec_from_file_location("g2", os.path.join(tmp, "genlogos.py"))
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    shutil.rmtree(tmp, ignore_errors=True)
    return m
