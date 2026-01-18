import os

def count_files(directory):
    total = 0
    by_type = {}
    
    for root, dirs, files in os.walk(directory):
        # 跳过node_modules和其他大型目录
        dirs[:] = [d for d in dirs if d not in [
            'node_modules', '__pycache__', '.git', 
            'dist', 'build', '.venv', 'venv'
        ]]
        
        for file in files:
            total += 1
            ext = os.path.splitext(file)[1] or 'no_ext'
            by_type[ext] = by_type.get(ext, 0) + 1
    
    return total, by_type

# 统计各目录
dirs = ['sports-api', 'sports-web/src', '.']
for d in dirs:
    if os.path.exists(d):
        total, by_type = count_files(d)
        print(f"\n{d}: {total} 个文件")
        if d == '.':
            # 只显示根目录的前10种文件类型
            sorted_types = sorted(by_type.items(), key=lambda x: x[1], reverse=True)[:10]
            for ext, count in sorted_types:
                print(f"  {ext}: {count}")
