"""Black-box checks shared between local execution and CI."""
import subprocess
import sys
from pathlib import Path

jar = Path(sys.argv[1] if len(sys.argv) > 1 else "target/shipment-batches.jar")
assert jar.is_file(), jar
cases = [
    (["17", "6"], "cartons=3 full=2 remainder=5"),
    (["12", "6"], "cartons=2 full=2 remainder=0"),
    (["0", "7"], "cartons=0 full=0 remainder=0"),
    (["5", "8"], "cartons=1 full=0 remainder=5"),
    (["9223372036854775807","2"], "cartons=4611686018427387904 full=4611686018427387903 remainder=1"),
    (["-1", "3"], None), (["5", "0"], None), (["3.1","5"],None),
    (["9223372036854775808","1"],None), (["2"],None),
]
for args, expected in cases:
    p = subprocess.run(["java", "-jar", str(jar), *args], capture_output=True, text=True, timeout=8)
    if expected is not None:
        assert (p.returncode, p.stdout.strip(), p.stderr) == (0,expected,""), (args,p)
    else:
        assert p.returncode == 2 and not p.stdout and p.stderr.strip(), (args,p)
    print("PASS", *args, "=>", p.returncode, (p.stdout or p.stderr).strip())
print(f"{len(cases)}/{len(cases)} passed")
