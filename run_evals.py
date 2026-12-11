import os
import subprocess
import sys

os.environ['MODEL_MODE'] = 'replay'
result = subprocess.run([sys.executable, '-m', 'pytest', 'evals', '-v'], 
                       capture_output=True, text=True)

with open('eval_results.txt', 'w', encoding='utf-8') as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")

print(f"Evals saved to eval_results.txt. Return code: {result.returncode}")
