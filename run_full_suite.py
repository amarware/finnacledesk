import subprocess
import sys

result = subprocess.run([sys.executable, '-m', 'pytest', '-v'], 
                       capture_output=True, text=True, timeout=300)

with open('full_suite_results.txt', 'w', encoding='utf-8') as f:
    f.write(result.stdout)
    f.write("\n" + result.stderr)
    
# Print summary
lines = result.stdout.split('\n')
for line in lines[-20:]:
    print(line)
    
sys.exit(result.returncode)
