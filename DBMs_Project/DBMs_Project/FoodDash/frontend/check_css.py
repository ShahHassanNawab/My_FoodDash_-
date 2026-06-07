import re

with open(r'e:\2nd Semester\Data Base Management Syatem\DBMs_Project\FoodDash\frontend\style.css', encoding='utf-8') as f:
    content = f.read()

issues = []

# 1. Check for duplicate selectors
selectors = re.findall(r'^([.#\w][^{]+)\s*\{', content, re.MULTILINE)
seen = {}
for s in selectors:
    s = s.strip()
    if s in seen:
        issues.append(f"DUPLICATE SELECTOR: {s}")
    seen[s] = True

# 2. Check for missing semicolons before closing brace
missing_semi = re.findall(r'[^;{}\s]\s*\}', content)
if missing_semi:
    issues.append(f"POSSIBLE MISSING SEMICOLONS: {len(missing_semi)} instances")

# 3. Check @import is first
lines = content.split('\n')
for i, line in enumerate(lines[:10]):
    if '@import' in line:
        if i > 3:
            issues.append(f"@import not at top of file (line {i+1})")
        break

# 4. Check for empty rules
empty = re.findall(r'[.#\w][^{]*\{\s*\}', content)
for e in empty:
    issues.append(f"EMPTY RULE: {e.strip()[:60]}")

if issues:
    print("ISSUES FOUND:")
    for issue in issues:
        print(" -", issue)
else:
    print("No issues found - CSS looks clean!")

print(f"\nTotal lines: {len(lines)}")
print(f"File size: {len(content)} chars")
