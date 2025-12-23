# _*_ coding: utf-8 _*_

import subprocess
import sys

# Probar ayuda
result = subprocess.run([sys.executable, 'run.py', '--help'])
print(f"Exit code: {result.returncode}")

# Probar versión
result = subprocess.run([sys.executable, 'run.py', '--version'])

# Probar info
result = subprocess.run([sys.executable, 'run.py', '--info'])

