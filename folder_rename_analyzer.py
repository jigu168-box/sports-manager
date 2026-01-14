#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件夹重命名分析器 - 扫描所有硬编码路径引用
"""

import os
import re
from pathlib import Path
import json
from datetime import datetime

class FolderRenameAnalyzer:
    def __init__(self):
        self.project_root = Path(".")
        self.backend_references = []
        self.frontend_references = []
        self.scan_patterns = {
            'sports-api': [
                r'sports-api/',
                r'sports-api\\',
                r'"sports-api"',
                r"'sports-api'",
                r'sports-api\.',
                r'from backend',
                r'import backend'
            ],
            'sports-web': [
                r'sports-web/',
                r'sports-web\\', 
                r'"sports-web"',
                r"'sports-web'",
                r'sports-web\.',
                r'from frontend',
                r'import frontend'
            ]
        }
        
    def scan_file(self, file_path):
        """扫描单个文件中的路径引用"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            references = []
            
            # 扫描backend引用
            for pattern in self.scan_patterns['sports-api']:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    line_num = content[:match.start()].count('\n') + 1
                    line_content = content.split('\n')[line_num - 1].strip()
                    references.append({
                        'type': 'sports-api',
                        'file': str(file_path),
                        'line': line_num,
                        'pattern': pattern,
                        'match': match.group(),
                        'context': line_content
                    })
            
            # 扫描frontend引用
            for pattern in self.scan_patterns['sports-web']:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    line_num = content[:match.start()].count('\n') + 1
                    line_content = content.split('\n')[line_num - 1].strip()
                    references.append({
                        'type': 'sports-web',
                        'file': str(file_path),
                        'line': line_num,
                        'pattern': pattern,
                        'match': match.group(),
                        'context': line_content
                    })
                    
            return references
            
        except Exception as e:
            print(f"⚠️  扫描文件失败: {file_path} - {str(e)}")
            return []
    
    def scan_project(self):
        """扫描整个项目"""
        print("🔍 扫描项目中的硬编码路径引用...")
        print("=" * 60)
        
        # 需要扫描的文件类型
        file_extensions = ['.py', '.js', '.jsx', '.json', '.md', '.bat', '.sh', '.yml', '.yaml', '.env']
        
        # 排除的目录
        exclude_dirs = {
            '__pycache__', 'node_modules', '.git', '.pytest_cache', 
            'logs', 'exports', 'uploads', 'static', '.vscode',
            'migration_backups', 'final_backup_20260113_134022'
        }
        
        all_references = []
        scanned_files = 0
        
        for root, dirs, files in os.walk(self.project_root):
            # 排除不需要的目录
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = Path(root) / file
                
                # 只扫描指定类型的文件
                if file_path.suffix.lower() in file_extensions:
                    references = self.scan_file(file_path)
                    all_references.extend(references)
                    scanned_files += 1
                    
                    if references:
                        print(f"📄 {file_path}: {len(references)} 个引用")
        
        print(f"\n📊 扫描完成: {scanned_files} 个文件")
        
        # 分类统计
        backend_refs = [r for r in all_references if r['type'] == 'sports-api']
        frontend_refs = [r for r in all_references if r['type'] == 'sports-web']
        
        print(f"🔧 Backend引用: {len(backend_refs)} 处")
        print(f"🎨 Frontend引用: {len(frontend_refs)} 处")
        print(f"📝 总计: {len(all_references)} 处")
        
        return {
            'backend_references': backend_refs,
            'frontend_references': frontend_refs,
            'total_references': len(all_references),
            'scanned_files': scanned_files,
            'scan_time': datetime.now().isoformat()
        }
    
    def generate_report(self, scan_results):
        """生成详细报告"""
        report_file = f"folder_rename_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(scan_results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📋 详细报告已保存: {report_file}")
        
        # 生成摘要报告
        self.generate_summary_report(scan_results)
    
    def generate_summary_report(self, scan_results):
        """生成摘要报告"""
        print("\n" + "=" * 60)
        print("📋 路径引用摘要报告")
        print("=" * 60)
        
        # Backend引用统计
        backend_files = {}
        for ref in scan_results['backend_references']:
            file_path = ref['file']
            if file_path not in backend_files:
                backend_files[file_path] = 0
            backend_files[file_path] += 1
        
        print(f"\n🔧 Backend路径引用 ({len(scan_results['backend_references'])} 处):")
        for file_path, count in sorted(backend_files.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"   📄 {file_path}: {count} 处")
        
        # Frontend引用统计
        frontend_files = {}
        for ref in scan_results['frontend_references']:
            file_path = ref['file']
            if file_path not in frontend_files:
                frontend_files[file_path] = 0
            frontend_files[file_path] += 1
        
        print(f"\n🎨 Frontend路径引用 ({len(scan_results['frontend_references'])} 处):")
        for file_path, count in sorted(frontend_files.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"   📄 {file_path}: {count} 处")
        
        # 关键文件识别
        critical_files = []
        for file_path, count in backend_files.items():
            if count >= 3 or 'server' in file_path or 'config' in file_path:
                critical_files.append((file_path, count, 'sports-api'))
        
        for file_path, count in frontend_files.items():
            if count >= 3 or 'config' in file_path or 'package' in file_path:
                critical_files.append((file_path, count, 'sports-web'))
        
        if critical_files:
            print(f"\n⚠️  关键文件 (需要特别注意):")
            for file_path, count, ref_type in sorted(critical_files, key=lambda x: x[1], reverse=True):
                print(f"   🔥 {file_path}: {count} 处 ({ref_type})")
        
        print(f"\n💡 建议:")
        print(f"   - 总共需要更新 {len(scan_results['backend_references']) + len(scan_results['frontend_references'])} 处引用")
        print(f"   - 涉及 {len(backend_files) + len(frontend_files)} 个文件")
        print(f"   - 建议使用自动化工具进行批量替换")
        print(f"   - 重命名前务必创建完整备份")

def main():
    """主函数"""
    analyzer = FolderRenameAnalyzer()
    
    print("🏗️ 项目文件夹重命名分析器")
    print("=" * 60)
    print("📋 分析硬编码路径引用，为安全重命名做准备")
    print()
    
    # 扫描项目
    scan_results = analyzer.scan_project()
    
    # 生成报告
    analyzer.generate_report(scan_results)
    
    print("\n🎯 下一步:")
    print("   1. 查看详细报告了解所有引用位置")
    print("   2. 选择新的文件夹名称")
    print("   3. 使用自动化重命名工具执行重命名")
    print("   4. 验证系统功能完整性")

if __name__ == "__main__":
    main()