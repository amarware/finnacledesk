import yaml

with open('evals/scenarios.yaml', 'r', encoding='utf-8') as f:
    data = yaml.safe_load(f)
    
print(f"Total cases: {len(data['cases'])}")
print(f"Last two case IDs: {[c['id'] for c in data['cases'][-2:]]}")

# Check the specific cases
for case in data['cases'][-2:]:
    print(f"\nCase: {case['id']}")
    print(f"  from: {case.get('from')}")
    print(f"  receipt: {case.get('receipt')}")
    print(f"  confirm: {case.get('confirm')}")
    print(f"  expect: {case.get('expect')}")
