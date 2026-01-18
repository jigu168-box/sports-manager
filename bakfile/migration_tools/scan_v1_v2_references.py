#!/usr/bin/env python3
"""扫描V1/V2引用"""
import os
import re

def scan_files(directory, extensions):
    results = []
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in ['node_modules', '__pycache__', '.git', 'dist', 'build']]
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        lines = content.split('\n')
                        for i, line in enumerate(lines, 1):
                            if re.search(r'[vV]1|[vV]2|v1|v2|V1|V2', line):
                                results.append({
                                    'file': filepath,
                                    'line': i,
                                    'content': line.strip()
                                })
                except:
                    pass
    return results

print("扫描前端V1/V2引用...")
frontend = scan_files('sports-web/src', ['.js', '.jsx'])
print(f"前端: {len(frontend)} 处引用\n")

print("扫描后端V1/V2引用...")
backend = scan_files('sports-api', ['.py'])
print(f"后端: {len(backend)} 处引用\n")

# 输出关键文件
key_files = set()
for item in frontend + backend:
    key_files.add(item['file'])

print(f"\n需要修改的文件 ({len(key_files)} 个):")
for f in sorted(key_files):
    print(f"  - {f}")
