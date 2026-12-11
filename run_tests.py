import os
import subprocess
import sys

os.environ['MODEL_MODE'] = 'replay'
result = subprocess.run([sys.executable, '-m', 'pytest', 'tests/test_module6.py', '-v'], 
                       capture_output=False)
sys.exit(result.returncode)
