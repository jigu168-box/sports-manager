# -*- coding: utf-8 -*-
"""测试时间格式解析"""

def _parse_time_value(value):
    if value is None:
        return None
    
    value_str = str(value).strip()
    if not value_str:
        return None
    
    # 替换各种分钟符号为统一的 '
    for char in ['\u2032', '\u2019']:  # ′ 和 '
        value_str = value_str.replace(char, "'")
    
    # 替换各种秒符号为空
    for char in ['\u2033', '"', "''"]:  # ″ 和 "
        value_str = value_str.replace(char, '')
    
    # 检查是否包含分钟符号
    if "'" in value_str:
        parts = value_str.split("'")
        if len(parts) >= 2:
            try:
                minutes = int(parts[0])
                # 获取秒数部分，移除可能的额外字符
                seconds_str = ''.join(filter(lambda x: x.isdigit(), parts[1]))
                seconds = int(seconds_str) if seconds_str else 0
                # 返回分.秒格式
                return float(f"{minutes}.{seconds:02d}")
            except (ValueError, TypeError):
                pass
    
    # 尝试直接解析为浮点数
    try:
        return float(value_str)
    except (ValueError, TypeError):
        return None

# 测试各种格式
print("=== 时间格式解析测试 ===\n")

tests = [
    "1'36",      # 1分36秒
    '1\'36"',    # 1分36秒
    "1'36''",    # 1分36秒
    "1.36",      # 直接数字格式
    "2'13",      # 2分13秒
    "2",         # 2分钟整
    "96",        # 96秒（直接秒数）
]

for t in tests:
    result = _parse_time_value(t)
    print(f"  {repr(t):15} -> {result}")

print("\n所有格式都将转换为 分.秒 格式，如 1.36 = 1分36秒")
