"""Bundle the canonical engineering schemas in the wheel."""

from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildWithSchemas(build_py):
    def run(self):
        super().run()
        destination = Path(self.build_lib) / "reqspindle" / "schemas"
        self.mkpath(str(destination))
        for schema in sorted(Path("schemas").glob("*.json")):
            self.copy_file(str(schema), str(destination / schema.name))


setup(cmdclass={"build_py": BuildWithSchemas})
