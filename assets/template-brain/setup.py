"""Build the declared Python CLI with its complete private runtime payload."""
from pathlib import Path
import shutil
import sys

from setuptools import setup
from setuptools.command.build_py import build_py

ROOT = Path(__file__).resolve().parent


class BuildRuntime(build_py):
    def run(self):
        super().run()
        sys.path.insert(0, str(ROOT / 'scripts'))
        from export_vault import copy_payload
        target = Path(self.build_lib) / 'google_flow_brain' / '_runtime'
        if target.exists():
            shutil.rmtree(target)
        copy_payload(target, include_fixture=True)


setup(cmdclass={'build_py': BuildRuntime})
