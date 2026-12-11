import subprocess
import sys

result = subprocess.run(
    [sys.executable, '-m', 'pytest', '-q', '--tb=line'],
    capture_output=True,
    text=True,
    timeout=180
)

print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)
print(f"\nReturn code: {result.returncode}")

with open('pytest_summary.txt', 'w') as f:
    f.write(result.stdout)
    if result.stderr:
        f.write("\nSTDERR:\n" + result.stderr)
    f.write(f"\nReturn code: {result.returncode}")
