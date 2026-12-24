import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class PDBTemporaryFileTest(unittest.TestCase):
    def test_corrected_pdb_is_removed_when_process_exits(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            script = f"""
from pathlib import Path
from plip.structure.preparation import PDBComplex

pdb = ''.join([
    'ATOM      1  N   ALA A   1      11.000  12.000  13.000  1.00 20.00           N\\n',
    'ATOM      3  CA  ALA A   1      12.000  12.000  13.000  1.00 20.00           C\\n',
    'END\\n',
])
complex_ = PDBComplex()
complex_.output_path = {directory!r}
complex_.load_pdb(pdb, as_string=True)
files = list(Path(complex_.output_path).glob('plipfixed.*'))
assert len(files) == 1
assert files[0].is_file()
"""
            subprocess.run([sys.executable, "-c", script], check=True)
            self.assertEqual(list(Path(directory).glob("plipfixed.*")), [])

    def test_unchanged_pdb_creates_no_temporary_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            script = f"""
from pathlib import Path
from plip.basic import config
from plip.structure.preparation import PDBComplex

config.NOHYDRO = True
pdb = 'ATOM      1  N   ALA A   1      11.000  12.000  13.000  1.00 20.00           N\\nEND\\n'
complex_ = PDBComplex()
complex_.output_path = {directory!r}
complex_.load_pdb(pdb, as_string=True)
"""
            subprocess.run([sys.executable, "-c", script], check=True)
            self.assertEqual(list(Path(directory).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
