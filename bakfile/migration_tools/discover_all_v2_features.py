#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全面发现V2功能工具
搜索系统中所有已开发的V2页面、组件、服务和功能
"""

import os
import re
import json
from pathlib import Path
import requests

class V2FeatureDiscovery:
    """V2功能发现器"""
    
    def __init__(self):
        self.frontend_src = Path("sports-web/src")
        self.backend_src = Path("sports-api")
        self.v2_features = {
            "pages": [],
            "components": [],
            "services": [],
            "routes": [],
            "redux_slices": [],
            "api_endpoints": [],
            "test_files": [],
            "config_files": []
        }
    
    def find_v2_pages(self):
        """查找V2页面"""
        print("🔍 搜索V2页面...")
        
        if not self.frontend_src.exists():
            print("  ❌ 前端源码目录不存在")
            return
        
        # 搜索模式
        patterns = [
            "**/pages/*V2*",
            "**/pages/*v2*", 
            "**/pages/**/*V2*",
            "**/pages/**/*v2*"
        ]
        
        for pattern in patterns:
            for file_path in self.frontend_src.rglob(pattern):
                if file_path.is_file() and file_path.suffix in ['.jsx', '.js', '.tsx', '.ts']:
                    relative_path = file_path.relative_to(self.frontend_src)
                    
                    # 分析文件内容
                    try:
                        content = file_path.read_text(encoding='utf-8')
                        
                        # 提取页面信息
                        page_info = {
                            "file": str(relative_path),
                            "full_path": str(file_path),
                            "size": len(content),
                            "lines": len(content.splitlines()),
                            "has_v2_api": 'V2Service' in content or 'apiV2' in content,
                            "has_redux_v2": 'dataSliceV2' in content or 'authSliceV2' in content,
                            "imports": self.extract_imports(content),
                            "components": self.extract_components(content),
                            "api_calls": self.extract_api_calls(content)
                        }
                        
                        self.v2_features["pages"].append(page_info)
                        print(f"  ✅ 发现V2页面: {relative_path} ({page_info['lines']}行)")
                        
                    except Exception as e:
                        print(f"  ⚠️ 分析失败: {relative_path} - {e}")
    
    def find_v2_components(self):
        """查找V2组件"""
        print("🔍 搜索V2组件...")
        
        if not self.frontend_src.exists():
            return
        
        patterns = [
            "**/components/*V2*",
            "**/components/*v2*",
            "**/components/**/*V2*",
            "**/components/**/*v2*"
        ]
        
        for pattern in patterns:
            for file_path in self.frontend_src.rglob(pattern):
                if file_path.is_file() and file_path.suffix in ['.jsx', '.js', '.tsx', '.ts']:
                    relative_path = file_path.relative_to(self.frontend_src)
                    
                    try:
                        content = file_path.read_text(encoding='utf-8')
                        
                        component_info = {
                            "file": str(relative_path),
                            "full_path": str(file_path),
                            "size": len(content),
                            "lines": len(content.splitlines()),
                            "has_v2_api": 'V2Service' in content or 'apiV2' in content,
                            "exports": self.extract_exports(content),
                            "imports": self.extract_imports(content)
                        }
                        
                        self.v2_features["components"].append(component_info)
                        print(f"  ✅ 发现V2组件: {relative_path} ({component_info['lines']}行)")
                        
                    except Exception as e:
                        print(f"  ⚠️ 分析失败: {relative_path} - {e}")
    
    def find_v2_services(self):
        """查找V2服务"""
        print("🔍 搜索V2服务...")
        
        if not self.frontend_src.exists():
            return
        
        patterns = [
            "**/services/*V2*",
            "**/services/*v2*",
            "**/services/api*",
            "**/services/**/*V2*"
        ]
        
        for pattern in patterns:
            for file_path in self.frontend_src.rglob(pattern):
                if file_path.is_file() and file_path.suffix in ['.js', '.ts']:
                    relative_path = file_path.relative_to(self.frontend_src)
                    
                    try:
                        content = file_path.read_text(encoding='utf-8')
                        
                        service_info = {
                            "file": str(relative_path),
                            "full_path": str(file_path),
                            "size": len(content),
                            "lines": len(content.splitlines()),
                            "base_url": self.extract_base_url(content),
                            "endpoints": self.extract_endpoints(content),
                            "exports": self.extract_exports(content)
                        }
                        
                        self.v2_features["services"].append(service_info)
                        print(f"  ✅ 发现V2服务: {relative_path} ({service_info['lines']}行)")
                        
                    except Exception as e:
                        print(f"  ⚠️ 分析失败: {relative_path} - {e}")
    
    def find_v2_redux_slices(self):
        """查找V2 Redux状态管理"""
        print("🔍 搜索V2 Redux状态管理...")
        
        if not self.frontend_src.exists():
            return
        
        patterns = [
            "**/store/*V2*",
            "**/store/*v2*",
            "**/store/**/*V2*",
            "**/redux/*V2*"
        ]
        
        for pattern in patterns:
            for file_path in self.frontend_src.rglob(pattern):
                if file_path.is_file() and file_path.suffix in ['.js', '.ts']:
                    relative_path = file_path.relative_to(self.frontend_src)
                    
                    try:
                        content = file_path.read_text(encoding='utf-8')
                        
                        slice_info = {
                            "file": str(relative_path),
                            "full_path": str(file_path),
                            "size": len(content),
                            "lines": len(content.splitlines()),
                            "actions": self.extract_redux_actions(content),
                            "reducers": self.extract_redux_reducers(content),
                            "async_thunks": self.extract_async_thunks(content)
                        }
                        
                        self.v2_features["redux_slices"].append(slice_info)
                        print(f"  ✅ 发现V2 Redux: {relative_path} ({slice_info['lines']}行)")
                        
                    except Exception as e:
                        print(f"  ⚠️ 分析失败: {relative_path} - {e}")
    
    def find_v2_routes(self):
        """查找V2路由配置"""
        print("🔍 搜索V2路由配置...")
        
        if not self.frontend_src.exists():
            return
        
        route_files = [
            "App.jsx", "App.js", "App.tsx", "App.ts",
            "router.js", "routes.js", "index.js"
        ]
        
        for route_file in route_files:
            for file_path in self.frontend_src.rglob(route_file):
                if file_path.is_file():
                    try:
                        content = file_path.read_text(encoding='utf-8')
                        
                        # 查找V2路由
                        v2_routes = []
                        
                        # 搜索路由模式
                        route_patterns = [
                            r'path:\s*[\'"]([^\'\"]*v2[^\'\"]*)[\'"]',
                            r'<Route[^>]*path=[\'"]([^\'\"]*v2[^\'\"]*)[\'"]',
                            r'to=[\'"]([^\'\"]*v2[^\'\"]*)[\'"]'
                        ]
                        
                        for pattern in route_patterns:
                            matches = re.findall(pattern, content, re.IGNORECASE)
                            v2_routes.extend(matches)
                        
                        if v2_routes:
                            relative_path = file_path.relative_to(self.frontend_src)
                            route_info = {
                                "file": str(relative_path),
                                "full_path": str(file_path),
                                "v2_routes": list(set(v2_routes)),
                                "lines": len(content.splitlines())
                            }
                            
                            self.v2_features["routes"].append(route_info)
                            print(f"  ✅ 发现V2路由配置: {relative_path}")
                            for route in v2_routes:
                                print(f"    - {route}")
                        
                    except Exception as e:
                        print(f"  ⚠️ 分析失败: {file_path} - {e}")
    
    def find_backend_v2_routes(self):
        """查找后端V2路由"""
        print("🔍 搜索后端V2路由...")
        
        if not self.backend_src.exists():
            return
        
        patterns = [
            "**/routes/v2/**/*.py",
            "**/v2/**/*.py",
            "**/*v2*.py"
        ]
        
        for pattern in patterns:
            for file_path in self.backend_src.rglob(pattern):
                if file_path.is_file() and file_path.suffix == '.py':
                    relative_path = file_path.relative_to(self.backend_src)
                    
                    try:
                        content = file_path.read_text(encoding='utf-8')
                        
                        # 提取API端点
                        endpoints = []
                        endpoint_patterns = [
                            r'@router\.(get|post|put|delete|patch)\([\'"]([^\'"]*)[\'"]',
                            r'@app\.(get|post|put|delete|patch)\([\'"]([^\'"]*)[\'"]'
                        ]
                        
                        for pattern in endpoint_patterns:
                            matches = re.findall(pattern, content)
                            for method, path in matches:
                                endpoints.append(f"{method.upper()} {path}")
                        
                        if endpoints or 'v2' in str(file_path).lower():
                            api_info = {
                                "file": str(relative_path),
                                "full_path": str(file_path),
                                "lines": len(content.splitlines()),
                                "endpoints": endpoints,
                                "has_fastapi": '@router.' in content or '@app.' in content
                            }
                            
                            self.v2_features["api_endpoints"].append(api_info)
                            print(f"  ✅ 发现后端V2路由: {relative_path} ({len(endpoints)}个端点)")
                        
                    except Exception as e:
                        print(f"  ⚠️ 分析失败: {relative_path} - {e}")
    
    def find_v2_test_files(self):
        """查找V2测试文件"""
        print("🔍 搜索V2测试文件...")
        
        patterns = [
            "**/*v2*.py",
            "**/*V2*.py", 
            "**/test*v2*.py",
            "**/test*V2*.py"
        ]
        
        for pattern in patterns:
            for file_path in Path(".").rglob(pattern):
                if file_path.is_file() and 'test' in file_path.name.lower():
                    try:
                        content = file_path.read_text(encoding='utf-8')
                        
                        test_info = {
                            "file": str(file_path),
                            "lines": len(content.splitlines()),
                            "has_v2_api": '/api/v2/' in content,
                            "test_functions": len(re.findall(r'def test_', content))
                        }
                        
                        self.v2_features["test_files"].append(test_info)
                        print(f"  ✅ 发现V2测试: {file_path.name} ({test_info['lines']}行)")
                        
                    except Exception as e:
                        print(f"  ⚠️ 分析失败: {file_path} - {e}")
    
    def test_v2_pages_accessibility(self):
        """测试V2页面可访问性"""
        print("🔍 测试V2页面可访问性...")
        
        frontend_url = "http://localhost:5173"
        
        # 从路由配置中提取的V2路由
        v2_routes = []
        for route_info in self.v2_features["routes"]:
            v2_routes.extend(route_info["v2_routes"])
        
        # 常见的V2页面路径
        common_v2_paths = [
            "/students-v2", "/classes-v2", "/dashboard-v2",
            "/login-v2", "/admin-v2", "/sports-v2",
            "/users-v2", "/settings-v2", "/reports-v2"
        ]
        
        all_paths = list(set(v2_routes + common_v2_paths))
        
        accessible_pages = []
        
        for path in all_paths:
            try:
                url = f"{frontend_url}{path}"
                response = requests.get(url, timeout=5)
                
                if response.status_code == 200:
                    accessible_pages.append({
                        "path": path,
                        "url": url,
                        "status": "accessible",
                        "content_length": len(response.text)
                    })
                    print(f"  ✅ 可访问: {path}")
                else:
                    print(f"  ❌ 不可访问: {path} ({response.status_code})")
                    
            except Exception as e:
                print(f"  ❌ 访问异常: {path} - {e}")
        
        return accessible_pages
    
    # 辅助方法
    def extract_imports(self, content):
        """提取导入语句"""
        imports = []
        import_patterns = [
            r'import\s+.*?\s+from\s+[\'"]([^\'"]+)[\'"]',
            r'import\s+[\'"]([^\'"]+)[\'"]'
        ]
        
        for pattern in import_patterns:
            matches = re.findall(pattern, content)
            imports.extend(matches)
        
        return list(set(imports))
    
    def extract_exports(self, content):
        """提取导出语句"""
        exports = []
        export_patterns = [
            r'export\s+(?:const|function|class)\s+(\w+)',
            r'export\s+default\s+(\w+)',
            r'export\s+{\s*([^}]+)\s*}'
        ]
        
        for pattern in export_patterns:
            matches = re.findall(pattern, content)
            exports.extend(matches)
        
        return list(set(exports))
    
    def extract_components(self, content):
        """提取React组件"""
        components = []
        component_patterns = [
            r'const\s+(\w+)\s*=\s*\(\s*\)\s*=>\s*{',
            r'function\s+(\w+)\s*\([^)]*\)\s*{',
            r'class\s+(\w+)\s+extends\s+(?:React\.)?Component'
        ]
        
        for pattern in component_patterns:
            matches = re.findall(pattern, content)
            components.extend(matches)
        
        return list(set(components))
    
    def extract_api_calls(self, content):
        """提取API调用"""
        api_calls = []
        api_patterns = [
            r'(\w+V2Service\.\w+\.\w+)',
            r'apiV2\.(get|post|put|delete)\([\'"]([^\'"]+)[\'"]',
            r'/api/v2/([^\'"]+)'
        ]
        
        for pattern in api_patterns:
            matches = re.findall(pattern, content)
            api_calls.extend([str(match) for match in matches])
        
        return list(set(api_calls))
    
    def extract_base_url(self, content):
        """提取基础URL"""
        base_url_patterns = [
            r'baseURL:\s*[\'"]([^\'"]+)[\'"]',
            r'API_BASE_URL\s*=\s*[\'"]([^\'"]+)[\'"]'
        ]
        
        for pattern in base_url_patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        
        return None
    
    def extract_endpoints(self, content):
        """提取API端点"""
        endpoints = []
        endpoint_patterns = [
            r'[\'"](/[^\'"]*)[\'"]',
            r'`(/[^`]*)`'
        ]
        
        for pattern in endpoint_patterns:
            matches = re.findall(pattern, content)
            endpoints.extend([match for match in matches if '/api' in match or match.startswith('/')])
        
        return list(set(endpoints))
    
    def extract_redux_actions(self, content):
        """提取Redux actions"""
        actions = []
        action_patterns = [
            r'export\s+const\s+(\w+)\s*=\s*createAction',
            r'(\w+):\s*\(state[^}]*\)\s*=>\s*{'
        ]
        
        for pattern in action_patterns:
            matches = re.findall(pattern, content)
            actions.extend(matches)
        
        return list(set(actions))
    
    def extract_redux_reducers(self, content):
        """提取Redux reducers"""
        reducers = []
        if 'createSlice' in content:
            reducer_pattern = r'reducers:\s*{([^}]+)}'
            match = re.search(reducer_pattern, content, re.DOTALL)
            if match:
                reducer_content = match.group(1)
                reducer_names = re.findall(r'(\w+):\s*\(', reducer_content)
                reducers.extend(reducer_names)
        
        return list(set(reducers))
    
    def extract_async_thunks(self, content):
        """提取异步thunks"""
        thunks = []
        thunk_pattern = r'export\s+const\s+(\w+)\s*=\s*createAsyncThunk'
        matches = re.findall(thunk_pattern, content)
        thunks.extend(matches)
        
        return list(set(thunks))
    
    def run_complete_discovery(self):
        """运行完整发现"""
        print("🧪 V2功能全面发现")
        print("=" * 60)
        
        # 前端发现
        self.find_v2_pages()
        self.find_v2_components()
        self.find_v2_services()
        self.find_v2_redux_slices()
        self.find_v2_routes()
        
        # 后端发现
        self.find_backend_v2_routes()
        
        # 测试文件发现
        self.find_v2_test_files()
        
        # 页面可访问性测试
        accessible_pages = self.test_v2_pages_accessibility()
        
        # 生成报告
        report = {
            "timestamp": "2026-01-12T11:00:00",
            "discovery_summary": {
                "pages_found": len(self.v2_features["pages"]),
                "components_found": len(self.v2_features["components"]),
                "services_found": len(self.v2_features["services"]),
                "redux_slices_found": len(self.v2_features["redux_slices"]),
                "route_configs_found": len(self.v2_features["routes"]),
                "backend_routes_found": len(self.v2_features["api_endpoints"]),
                "test_files_found": len(self.v2_features["test_files"]),
                "accessible_pages": len(accessible_pages)
            },
            "v2_features": self.v2_features,
            "accessible_pages": accessible_pages
        }
        
        return report
    
    def display_summary(self, report):
        """显示发现摘要"""
        print("\n" + "=" * 60)
        print("📊 V2功能发现摘要")
        print("=" * 60)
        
        summary = report["discovery_summary"]
        
        print(f"📄 V2页面: {summary['pages_found']} 个")
        for page in self.v2_features["pages"]:
            print(f"  - {page['file']} ({page['lines']}行)")
        
        print(f"\n🧩 V2组件: {summary['components_found']} 个")
        for component in self.v2_features["components"]:
            print(f"  - {component['file']} ({component['lines']}行)")
        
        print(f"\n🔌 V2服务: {summary['services_found']} 个")
        for service in self.v2_features["services"]:
            print(f"  - {service['file']} ({service['lines']}行)")
        
        print(f"\n🏪 Redux V2: {summary['redux_slices_found']} 个")
        for slice_info in self.v2_features["redux_slices"]:
            print(f"  - {slice_info['file']} ({slice_info['lines']}行)")
        
        print(f"\n🛣️ 路由配置: {summary['route_configs_found']} 个")
        for route in self.v2_features["routes"]:
            print(f"  - {route['file']}")
            for v2_route in route["v2_routes"]:
                print(f"    → {v2_route}")
        
        print(f"\n🔗 后端V2路由: {summary['backend_routes_found']} 个")
        for api in self.v2_features["api_endpoints"]:
            print(f"  - {api['file']} ({len(api['endpoints'])}个端点)")
        
        print(f"\n🧪 V2测试文件: {summary['test_files_found']} 个")
        
        print(f"\n🌐 可访问页面: {summary['accessible_pages']} 个")
        for page in report["accessible_pages"]:
            print(f"  ✅ {page['path']} - {page['url']}")
        
        print(f"\n📄 详细报告已保存到: v2_features_discovery_report.json")

def main():
    """主函数"""
    discovery = V2FeatureDiscovery()
    
    # 运行完整发现
    report = discovery.run_complete_discovery()
    
    # 显示摘要
    discovery.display_summary(report)
    
    # 保存详细报告
    with open("v2_features_discovery_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return 0

if __name__ == "__main__":
    exit(main())