#!/usr/bin/env python3
"""
增强版Claude初始化工具测试脚本
演示新的项目分析和扩展功能安装能力
"""

import json
import os
import tempfile
from pathlib import Path
from claude_init import ClaudeProjectInitializer, ProjectConfig, InitializationType


def create_test_project(project_type: str) -> Path:
    """创建测试项目目录"""
    test_dir = Path(tempfile.mkdtemp(prefix=f"claude_test_{project_type}_"))

    if project_type == "react":
        # 创建React项目结构
        (test_dir / "src").mkdir()
        (test_dir / "src" / "components").mkdir()
        (test_dir / "src" / "pages").mkdir()
        (test_dir / "public").mkdir()

        # 创建package.json
        package_json = {
            "name": "test-react-app",
            "version": "1.0.0",
            "dependencies": {
                "react": "^18.0.0",
                "react-dom": "^18.0.0"
            },
            "devDependencies": {
                "typescript": "^4.9.0",
                "vite": "^4.0.0",
                "@types/react": "^18.0.0"
            },
            "scripts": {
                "dev": "vite",
                "build": "vite build",
                "test": "jest"
            }
        }

        with open(test_dir / "package.json", "w") as f:
            json.dump(package_json, f, indent=2)

        # 创建测试目录
        (test_dir / "__tests__").mkdir()

        # 创建GitHub Actions
        (test_dir / ".github").mkdir()
        (test_dir / ".github" / "workflows").mkdir()
        with open(test_dir / ".github" / "workflows" / "ci.yml", "w") as f:
            f.write("name: CI\non: [push, pull_request]\njobs:\n  test:\n    runs-on: ubuntu-latest")

    elif project_type == "python":
        # 创建Python项目结构
        (test_dir / "src").mkdir()
        (test_dir / "tests").mkdir()

        # 创建requirements.txt
        with open(test_dir / "requirements.txt", "w") as f:
            f.write("fastapi>=0.68.0\nuvicorn>=0.15.0\npydantic>=1.8.0\n")

        # 创建setup.py
        with open(test_dir / "setup.py", "w") as f:
            f.write("""
from setuptools import setup, find_packages

setup(
    name="test-python-app",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.68.0",
        "uvicorn>=0.15.0",
        "pydantic>=1.8.0",
    ],
)
""")

    return test_dir


def test_project_analysis():
    """测试项目分析功能"""
    print("🧪 测试项目分析功能")
    print("=" * 50)

    # 测试React项目分析
    react_dir = create_test_project("react")
    print(f"\n📂 创建React测试项目: {react_dir}")

    initializer = ClaudeProjectInitializer(str(react_dir))
    init_type = initializer._detect_initialization_type()
    print(f"检测到初始化类型: {init_type.value}")

    if init_type == InitializationType.EXISTING_PROJECT:
        analysis = initializer._analyze_existing_project()
        print(f"项目分析结果:")
        print(f"  项目类型: {analysis.project_type}")
        print(f"  检测到的语言: {analysis.detected_languages}")
        print(f"  检测到的框架: {analysis.detected_frameworks}")
        print(f"  包管理器: {analysis.package_managers}")
        print(f"  有测试: {analysis.has_tests}")
        print(f"  有CI/CD: {analysis.has_ci_cd}")

    # 测试Python项目分析
    python_dir = create_test_project("python")
    print(f"\n📂 创建Python测试项目: {python_dir}")

    initializer = ClaudeProjectInitializer(str(python_dir))
    init_type = initializer._detect_initialization_type()
    print(f"检测到初始化类型: {init_type.value}")

    if init_type == InitializationType.EXISTING_PROJECT:
        analysis = initializer._analyze_existing_project()
        print(f"项目分析结果:")
        print(f"  项目类型: {analysis.project_type}")
        print(f"  检测到的语言: {analysis.detected_languages}")
        print(f"  检测到的框架: {analysis.detected_frameworks}")
        print(f"  包管理器: {analysis.package_managers}")
        print(f"  有测试: {analysis.has_tests}")
        print(f"  有CI/CD: {analysis.has_ci_cd}")

    # 清理测试目录
    import shutil
    shutil.rmtree(react_dir)
    shutil.rmtree(python_dir)


def test_extensions_functionality():
    """测试扩展功能"""
    print("\n🔧 测试扩展功能")
    print("=" * 50)

    initializer = ClaudeProjectInitializer()

    # 测试获取agents列表
    agents = initializer._get_agents_from_aitmpl()
    print(f"📋 可用Agents数量: {len(agents)}")
    for agent in agents[:3]:  # 显示前3个
        print(f"  - {agent['name']}: {agent['description']}")

    # 测试获取skills列表
    skills = initializer._get_available_skills()
    print(f"\n📋 可用Skills数量: {len(skills)}")
    for skill in skills[:3]:  # 显示前3个
        print(f"  - {skill['name']}: {skill['description']}")

    # 测试hooks生成
    hooks = initializer._generate_cleanup_hooks()
    print(f"\n📋 可用Hooks数量: {len(hooks)}")
    for hook_name in hooks.keys():
        print(f"  - {hook_name}: {hooks[hook_name]['description']}")


def test_claude_md_generation():
    """测试CLAUDE.md生成功能"""
    print("\n📝 测试CLAUDE.md生成功能")
    print("=" * 50)

    initializer = ClaudeProjectInitializer()

    # 设置示例配置（包含扩展功能）
    initializer.config.project = {
        'name': 'test-enhanced-app',
        'description': '增强版测试应用',
        'type': 'web-app',
        'scale': 'medium'
    }

    initializer.config.frontend = {
        'framework': 'react',
        'typescript': 'strict',
        'bundler': 'vite',
        'styling': ['tailwind', 'sass'],
        'state_management': 'zustand'
    }

    initializer.config.claude_extensions = {
        'enable_agents': 'selective',
        'selected_agents': ['frontend-developer - 前端开发专家', 'code-reviewer - 代码审查专家'],
        'enable_skills': 'selective',
        'selected_skills': ['pdf - PDF文档处理', 'web-artifacts-builder - Web组件构建'],
        'enable_hooks': 'cleanup-only',
        'hook_types': ['post-conversation - 对话后清理', 'pre-commit - 提交前检查']
    }

    # 生成CLAUDE.md
    claude_md = initializer.generate_claude_md()

    # 保存到测试文件
    test_md_path = Path("TEST_CLAUDE.md")
    with open(test_md_path, "w", encoding="utf-8") as f:
        f.write(claude_md)

    print(f"✅ 已生成测试CLAUDE.md文件: {test_md_path}")
    print(f"📊 文件大小: {test_md_path.stat().st_size} 字节")

    # 显示部分内容
    lines = claude_md.split('\n')
    print(f"📖 内容预览 (前20行):")
    for i, line in enumerate(lines[:20], 1):
        print(f"{i:2d}: {line}")
    print("...")


def main():
    """主测试函数"""
    print("🚀 Claude 项目初始化工具 - 增强功能测试")
    print("=" * 60)

    try:
        # 运行各项测试
        test_project_analysis()
        test_extensions_functionality()
        test_claude_md_generation()

        print(f"\n🎉 所有测试完成！")
        print(f"\n📁 生成的文件:")
        if Path("TEST_CLAUDE.md").exists():
            print(f"  - TEST_CLAUDE.md: 测试生成的配置文档")

        print(f"\n💡 使用方法:")
        print(f"  python3 claude_init.py                    # 交互式初始化")
        print(f"  python3 claude_init.py /path/to/project   # 在指定目录初始化")
        print(f"  python3 claude_init.py --version          # 显示版本信息")

    except Exception as e:
        print(f"\n❌ 测试过程中出错: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())