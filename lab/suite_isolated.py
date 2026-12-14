"""Run upstream tests with fresh output directory for the hardcoded /tmp."""
import os
import sys
import tempfile
from mamba.cli import main
with tempfile.TemporaryDirectory() as temp:
    real_join, real_listdir = os.path.join, os.listdir
    def join(path, *parts):
        return real_join(temp if path == '/tmp' else path, *parts)
    def listdir(path=None):
        return real_listdir(temp if path == '/tmp' else path)
    os.path.join, os.listdir = join, listdir
    try:
        sys.exit(main())
    finally:
        os.path.join, os.listdir = real_join, real_listdir
