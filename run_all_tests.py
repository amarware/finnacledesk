import os
import subprocess
import sys

result = subprocess.run([sys.executable, '-m', 'pytest'], 
                       capture_output=True, text=True)

with open('all_tests_results.txt', 'w', encoding='utf-8') as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")

print(f"All tests saved to all_tests_results.txt. Return code: {result.returncode}")
