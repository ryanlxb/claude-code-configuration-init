#!/usr/bin/env python3
"""
Claude初始化工具演示脚本
展示如何自动化使用初始化工具或批量处理
"""

import json
import sys
from claude_init import ClaudeProjectInitializer, ProjectConfig


def create_sample_config():
    """创建一个示例配置"""
    config = ProjectConfig()

    # 项目基础信息
    config.project = {
        'name': 'demo-web-app',
        'description': '一个演示用的现代化Web应用',
        'type': 'web-app',
        'scale': 'medium'
    }

    # 架构设计
    config.architecture = {
        'pattern': 'monolithic',
        'separation': 'separated',
        'communication': ['rest', 'websocket']
    }

    # 前端技术栈
    config.frontend = {
        'framework': 'react',
        'typescript': 'strict',
        'bundler': 'vite',
        'styling': ['tailwind', 'sass'],
        'state_management': 'zustand',
        'routing': 'react-router',
        'ui_library': 'shadcn-ui'
    }

    # 后端技术栈
    config.backend = {
        'language': 'node',
        'framework': 'express',
        'api_style': ['rest', 'websocket']
    }

    # 数据库配置
    config.database = {
        'primary': 'postgresql',
        'orm': 'prisma',
        'cache': ['redis', 'cdn']
    }

    # 部署运维
    config.deployment = {
        'hosting': 'vercel',
        'ci_cd': 'github-actions',
        'monitoring': ['sentry', 'analytics']
    }

    # 开发工具
    config.development = {
        'package_manager': 'pnpm',
        'code_quality': ['eslint', 'prettier', 'husky', 'lint-staged'],
        'git_strategy': 'github-flow'
    }

    # 测试策略
    config.testing = {
        'strategy': ['unit', 'integration', 'e2e'],
        'tools': ['jest', 'playwright', 'testing-library'],
        'coverage': 'high'
    }

    # 安全配置
    config.security = {
        'authentication': 'jwt',
        'authorization': 'rbac',
        'security_measures': ['https', 'cors', 'csp', 'rate-limiting']
    }

    # 性能优化
    config.performance = {
        'optimization': ['code-splitting', 'lazy-loading', 'caching', 'compression'],
        'bundle_analysis': 'yes'
    }

    return config


def demo_programmatic_usage():
    """演示编程方式使用初始化器"""
    print("🚀 Claude初始化工具 - 编程演示")
    print("=" * 50)

    # 创建初始化器实例
    initializer = ClaudeProjectInitializer()

    # 设置示例配置
    initializer.config = create_sample_config()

    print("✅ 已设置示例配置")
    print("\n📋 配置概览:")
    print(f"项目名称: {initializer.config.project['name']}")
    print(f"项目类型: {initializer.config.project['type']}")
    print(f"前端框架: {initializer.config.frontend['framework']}")
    print(f"后端语言: {initializer.config.backend['language']}")
    print(f"数据库: {initializer.config.database['primary']}")

    # 生成CLAUDE.md
    print("\n📝 生成CLAUDE.md...")
    claude_md = initializer.generate_claude_md()

    # 保存到文件
    with open('DEMO_CLAUDE.md', 'w', encoding='utf-8') as f:
        f.write(claude_md)

    # 保存JSON配置
    config_dict = {
        "project": initializer.config.project,
        "architecture": initializer.config.architecture,
        "frontend": initializer.config.frontend,
        "backend": initializer.config.backend,
        "database": initializer.config.database,
        "deployment": initializer.config.deployment,
        "development": initializer.config.development,
        "testing": initializer.config.testing,
        "security": initializer.config.security,
        "performance": initializer.config.performance
    }

    with open('demo-config.json', 'w', encoding='utf-8') as f:
        json.dump(config_dict, f, indent=2, ensure_ascii=False)

    print("✅ 已生成 DEMO_CLAUDE.md 和 demo-config.json")

    # 显示部分生成内容
    print("\n📖 生成的CLAUDE.md预览:")
    print("-" * 40)
    lines = claude_md.split('\n')[:20]  # 显示前20行
    for line in lines:
        print(line)
    print("...")
    print(f"(总共 {len(claude_md.split())} 个单词)")


def demo_config_template():
    """演示如何创建配置模板"""
    print("\n🎯 配置模板演示")
    print("=" * 50)

    templates = {
        "minimal_frontend": {
            "name": "minimal-frontend-template",
            "description": "最小化前端项目模板",
            "frontend": {
                'framework': 'react',
                'typescript': 'basic',
                'bundler': 'vite',
                'styling': ['css-modules'],
                'state_management': 'context',
                'routing': 'react-router',
                'ui_library': 'custom'
            },
            "backend": {"language": "none"},
            "database": {"primary": "none"},
            "testing": {
                'strategy': ['unit'],
                'tools': ['jest'],
                'coverage': 'basic'
            }
        },

        "full_stack_enterprise": {
            "name": "enterprise-full-stack",
            "description": "企业级全栈应用模板",
            "frontend": {
                'framework': 'react',
                'typescript': 'strict',
                'bundler': 'webpack',
                'styling': ['styled-components', 'sass'],
                'state_management': 'redux-toolkit',
                'routing': 'react-router',
                'ui_library': 'ant-design'
            },
            "backend": {
                'language': 'java',
                'framework': 'spring-boot',
                'api_style': ['rest', 'graphql']
            },
            "database": {
                'primary': 'postgresql',
                'orm': 'raw',
                'cache': ['redis', 'cdn']
            },
            "security": {
                'authentication': 'oauth2',
                'authorization': 'rbac',
                'security_measures': ['https', 'cors', 'csp', 'rate-limiting', 'input-validation']
            }
        }
    }

    for template_name, template_config in templates.items():
        print(f"\n📋 模板: {template_name}")
        print(f"描述: {template_config['description']}")
        print(f"前端: {template_config['frontend']['framework']} + {template_config['frontend']['typescript']}")
        if template_config['backend']['language'] != 'none':
            print(f"后端: {template_config['backend']['language']}")
        else:
            print("后端: 纯前端项目")


def demo_skip_options():
    """演示'暂不考虑'选项的使用"""
    print("\n⏭️  '暂不考虑'选项演示")
    print("=" * 50)

    initializer = ClaudeProjectInitializer()

    # 演示不同类型的跳过选项
    skip_examples = {
        "安全配置": initializer.SKIP_OPTION,
        "性能优化": [initializer.SKIP_OPTION],
        "部分选择": ['unit', 'integration', initializer.SKIP_OPTION],
        "正常配置": 'postgresql'
    }

    print("不同类型的'暂不考虑'选项处理:")
    for config_type, value in skip_examples.items():
        formatted = initializer._format_value(value)
        print(f"  {config_type}: {formatted}")

    print(f"\n💡 跳过标识符: '{initializer.SKIP_OPTION}'")
    print("   - 单选题: 直接设为跳过标识符")
    print("   - 多选题: 设为包含跳过标识符的列表")
    print("   - 在生成文档时显示为'暂不考虑'")


def demo_validation():
    """演示输入验证功能"""
    print("\n✅ 输入验证演示")
    print("=" * 50)

    initializer = ClaudeProjectInitializer()

    # 测试项目名称验证
    test_names = [
        "valid-project-name",      # 有效
        "invalid Project Name",    # 无效 - 包含空格和大写
        "123-project",            # 有效 - 数字开头
        "project_name_123",       # 有效 - 下划线
        "Project-Name",           # 无效 - 大写字母
        ""                        # 无效 - 空字符串
    ]

    print("项目名称验证测试:")
    for name in test_names:
        is_valid = initializer._validate_project_name(name)
        status = "✅ 有效" if is_valid else "❌ 无效"
        print(f"  '{name}' -> {status}")

    print("\n📝 验证规则:")
    print("  - 只能包含小写字母 (a-z)")
    print("  - 可以包含数字 (0-9)")
    print("  - 可以包含短横线 (-)")
    print("  - 可以包含下划线 (_)")
    print("  - 不能包含空格或其他特殊字符")


def main():
    """主演示函数"""
    print("Claude 项目初始化工具 - 完整演示")
    print("=" * 60)

    try:
        # 运行各个演示
        demo_programmatic_usage()
        demo_config_template()
        demo_skip_options()
        demo_validation()

        print("\n🎉 演示完成！")
        print("\n📁 生成的文件:")
        print("  - DEMO_CLAUDE.md: 演示生成的配置文档")
        print("  - demo-config.json: 演示配置的JSON格式")
        print("\n💡 要开始交互式配置，请运行:")
        print("  python3 claude_init.py")

    except Exception as e:
        print(f"\n❌ 演示过程中出错: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())