#!/usr/bin/env python3
"""
Claude 项目初始化工具 - Python版本
用于通过交互式问答收集项目需求并生成CLAUDE.md配置文件
支持新项目初始化和现有项目分析
"""

import json
import os
import sys
import subprocess
import requests
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field
from enum import Enum


class QuestionType(Enum):
    """问题类型枚举"""
    STRING = "string"
    CHOICE = "choice"
    MULTIPLE = "multiple"
    BOOLEAN = "boolean"


class InitializationType(Enum):
    """初始化类型枚举"""
    NEW_PROJECT = "new"
    EXISTING_PROJECT = "existing"


@dataclass
class Question:
    """问题配置类"""
    key: str
    question: str
    type: QuestionType
    choices: Optional[List[str]] = None
    required: bool = True
    validate: Optional[callable] = None
    condition: Optional[callable] = None
    help_text: Optional[str] = None
    allow_skip: bool = True  # 是否允许"暂不考虑"


@dataclass
class ClaudeExtension:
    """Claude扩展配置"""
    name: str
    description: str
    source: str
    install_path: str
    enabled: bool = True


@dataclass
class ProjectAnalysis:
    """项目分析结果"""
    project_type: str = ""
    detected_languages: List[str] = field(default_factory=list)
    detected_frameworks: List[str] = field(default_factory=list)
    package_managers: List[str] = field(default_factory=list)
    has_tests: bool = False
    has_ci_cd: bool = False
    project_structure: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProjectConfig:
    """项目配置类"""
    project: Dict[str, Any] = field(default_factory=dict)
    architecture: Dict[str, Any] = field(default_factory=dict)
    frontend: Dict[str, Any] = field(default_factory=dict)
    backend: Dict[str, Any] = field(default_factory=dict)
    database: Dict[str, Any] = field(default_factory=dict)
    deployment: Dict[str, Any] = field(default_factory=dict)
    development: Dict[str, Any] = field(default_factory=dict)
    testing: Dict[str, Any] = field(default_factory=dict)
    security: Dict[str, Any] = field(default_factory=dict)
    performance: Dict[str, Any] = field(default_factory=dict)
    # 新增扩展配置
    claude_extensions: Dict[str, Any] = field(default_factory=dict)
    hooks: Dict[str, Any] = field(default_factory=dict)
    analysis: Optional[ProjectAnalysis] = None


class Colors:
    """终端颜色常量"""
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    GRAY = '\033[90m'
    BOLD = '\033[1m'
    END = '\033[0m'

    @classmethod
    def blue(cls, text: str) -> str:
        return f"{cls.BLUE}{text}{cls.END}"

    @classmethod
    def green(cls, text: str) -> str:
        return f"{cls.GREEN}{text}{cls.END}"

    @classmethod
    def yellow(cls, text: str) -> str:
        return f"{cls.YELLOW}{text}{cls.END}"

    @classmethod
    def red(cls, text: str) -> str:
        return f"{cls.RED}{text}{cls.END}"

    @classmethod
    def cyan(cls, text: str) -> str:
        return f"{cls.CYAN}{text}{cls.END}"

    @classmethod
    def gray(cls, text: str) -> str:
        return f"{cls.GRAY}{text}{cls.END}"

    @classmethod
    def bold(cls, text: str) -> str:
        return f"{cls.BOLD}{text}{cls.END}"


class ClaudeProjectInitializer:
    """Claude 项目初始化器"""

    SKIP_OPTION = "暂不考虑"

    def __init__(self, project_path: str = "."):
        self.project_path = Path(project_path).resolve()
        self.config = ProjectConfig()
        self.questions = self._initialize_questions()
        self.init_type = None

        # Claude相关路径
        self.claude_dir = Path.home() / ".claude"
        self.skills_dir = self.claude_dir / "skills"
        self.agents_dir = self.claude_dir / "agents"
        self.hooks_dir = self.claude_dir / "hooks"

    def _validate_project_name(self, value: str) -> bool:
        """验证项目名称格式"""
        import re
        return bool(re.match(r'^[a-z0-9-_]+$', value))

    def _detect_initialization_type(self) -> InitializationType:
        """检测初始化类型（新项目 vs 现有项目）"""
        common_files = [
            'package.json', 'requirements.txt', 'Cargo.toml', 'go.mod',
            'pom.xml', 'build.gradle', 'composer.json', 'Gemfile'
        ]

        # 检查是否存在常见的项目文件
        for file in common_files:
            if (self.project_path / file).exists():
                return InitializationType.EXISTING_PROJECT

        # 检查是否有源代码目录
        src_dirs = ['src', 'lib', 'app', 'components', 'pages']
        for dir_name in src_dirs:
            src_path = self.project_path / dir_name
            if src_path.exists() and src_path.is_dir():
                return InitializationType.EXISTING_PROJECT

        return InitializationType.NEW_PROJECT

    def _analyze_existing_project(self) -> ProjectAnalysis:
        """分析现有项目结构和技术栈"""
        analysis = ProjectAnalysis()

        # 检测包管理器
        if (self.project_path / 'package.json').exists():
            analysis.package_managers.append('npm/yarn/pnpm')
            try:
                with open(self.project_path / 'package.json', 'r', encoding='utf-8') as f:
                    package_json = json.load(f)

                dependencies = {**package_json.get('dependencies', {}),
                              **package_json.get('devDependencies', {})}

                # 检测前端框架
                if 'react' in dependencies:
                    analysis.detected_frameworks.append('React')
                if 'vue' in dependencies:
                    analysis.detected_frameworks.append('Vue')
                if '@angular/core' in dependencies:
                    analysis.detected_frameworks.append('Angular')
                if 'svelte' in dependencies:
                    analysis.detected_frameworks.append('Svelte')

                # 检测构建工具
                if 'vite' in dependencies:
                    analysis.detected_frameworks.append('Vite')
                if 'webpack' in dependencies:
                    analysis.detected_frameworks.append('Webpack')

                # 检测TypeScript
                if 'typescript' in dependencies:
                    analysis.detected_languages.append('TypeScript')
                else:
                    analysis.detected_languages.append('JavaScript')

            except Exception as e:
                print(f"{Colors.yellow(f'解析package.json时出错: {e}')}")

        if (self.project_path / 'requirements.txt').exists() or (self.project_path / 'setup.py').exists():
            analysis.package_managers.append('pip')
            analysis.detected_languages.append('Python')

        if (self.project_path / 'Cargo.toml').exists():
            analysis.package_managers.append('cargo')
            analysis.detected_languages.append('Rust')

        if (self.project_path / 'go.mod').exists():
            analysis.package_managers.append('go mod')
            analysis.detected_languages.append('Go')

        if (self.project_path / 'pom.xml').exists():
            analysis.package_managers.append('maven')
            analysis.detected_languages.append('Java')

        # 检测测试框架
        test_dirs = ['test', 'tests', '__tests__', 'spec']
        for test_dir in test_dirs:
            if (self.project_path / test_dir).exists():
                analysis.has_tests = True
                break

        # 检测CI/CD
        ci_files = ['.github/workflows', '.gitlab-ci.yml', 'azure-pipelines.yml', '.travis.yml']
        for ci_file in ci_files:
            if (self.project_path / ci_file).exists():
                analysis.has_ci_cd = True
                break

        # 检测项目类型
        if any('React' in fw or 'Vue' in fw or 'Angular' in fw for fw in analysis.detected_frameworks):
            analysis.project_type = 'frontend'
        elif 'Python' in analysis.detected_languages:
            analysis.project_type = 'backend'
        elif len(analysis.detected_languages) > 1:
            analysis.project_type = 'full-stack'
        else:
            analysis.project_type = 'unknown'

        return analysis

    def _get_agents_from_aitmpl(self) -> List[Dict[str, Any]]:
        """从aitmpl.com获取agents模板列表"""
        try:
            # 这里是模拟的API调用，实际需要根据aitmpl.com的API进行调整
            agents = [
                {
                    "name": "frontend-developer",
                    "description": "前端开发专家，擅长React、Vue等现代前端框架",
                    "category": "development",
                    "source": "https://www.aitmpl.com/agents/frontend-developer",
                    "install_path": ".claude/agents/frontend-developer"
                },
                {
                    "name": "backend-architect",
                    "description": "后端架构师，专注于API设计和系统架构",
                    "category": "development",
                    "source": "https://www.aitmpl.com/agents/backend-architect",
                    "install_path": ".claude/agents/backend-architect"
                },
                {
                    "name": "code-reviewer",
                    "description": "代码审查专家，确保代码质量和最佳实践",
                    "category": "quality",
                    "source": "https://www.aitmpl.com/agents/code-reviewer",
                    "install_path": ".claude/agents/code-reviewer"
                },
                {
                    "name": "test-engineer",
                    "description": "测试工程师，专注于自动化测试和质量保证",
                    "category": "testing",
                    "source": "https://www.aitmpl.com/agents/test-engineer",
                    "install_path": ".claude/agents/test-engineer"
                },
                {
                    "name": "security-auditor",
                    "description": "安全审计专家，检查代码安全漏洞",
                    "category": "security",
                    "source": "https://www.aitmpl.com/agents/security-auditor",
                    "install_path": ".claude/agents/security-auditor"
                }
            ]
            return agents
        except Exception as e:
            print(f"{Colors.yellow(f'获取agents模板时出错: {e}')}")
            return []

    def _get_available_skills(self) -> List[Dict[str, Any]]:
        """获取可用的skills列表"""
        # 参考 https://github.com/anthropics/skills
        skills = [
            {
                "name": "pdf",
                "description": "PDF文档处理和生成",
                "source": "https://github.com/anthropics/skills/tree/main/pdf",
                "install_path": "~/.claude/skills/pdf"
            },
            {
                "name": "xlsx",
                "description": "Excel文件处理",
                "source": "https://github.com/anthropics/skills/tree/main/xlsx",
                "install_path": "~/.claude/skills/xlsx"
            },
            {
                "name": "web-artifacts-builder",
                "description": "Web组件和页面构建器",
                "source": "https://github.com/anthropics/skills/tree/main/web-artifacts-builder",
                "install_path": "~/.claude/skills/web-artifacts-builder"
            },
            {
                "name": "frontend-design",
                "description": "前端设计和UI/UX工具",
                "source": "https://github.com/anthropics/skills/tree/main/frontend-design",
                "install_path": "~/.claude/skills/frontend-design"
            }
        ]
        return skills

    def _generate_cleanup_hooks(self) -> Dict[str, str]:
        """生成清理回收hooks配置"""
        hooks = {
            "post-conversation": {
                "description": "对话结束后清理临时文件",
                "script": """#!/bin/bash
# Claude对话后清理脚本
echo "开始清理临时文件..."

# 清理测试文件
find . -name "*.test.tmp" -type f -delete 2>/dev/null || true
find . -name "test_*.md" -type f -delete 2>/dev/null || true

# 清理临时markdown文件
find . -name "temp_*.md" -type f -delete 2>/dev/null || true
find . -name "claude_temp_*.md" -type f -delete 2>/dev/null || true

# 清理构建临时文件
find . -name ".tmp" -type d -exec rm -rf {} + 2>/dev/null || true

# 清理日志文件
find . -name "*.log" -mtime +7 -delete 2>/dev/null || true

echo "清理完成"
""",
                "install_path": ".claude/hooks/post-conversation.sh"
            },
            "pre-commit": {
                "description": "提交前代码质量检查",
                "script": """#!/bin/bash
# Claude辅助的预提交检查
echo "运行Claude辅助的代码检查..."

# 运行代码格式化检查
if command -v prettier &> /dev/null; then
    prettier --check . 2>/dev/null || echo "Prettier检查完成"
fi

# 运行ESLint检查
if command -v eslint &> /dev/null; then
    eslint . --fix 2>/dev/null || echo "ESLint检查完成"
fi

echo "预提交检查完成"
""",
                "install_path": ".claude/hooks/pre-commit.sh"
            }
        }
        return hooks

    def _install_agents(self, selected_agents: List[str]) -> None:
        """安装选中的agents"""
        if not selected_agents:
            return

        print(f"\n{Colors.cyan('正在安装选中的 Agents...')}")
        agents_available = self._get_agents_from_aitmpl()

        # 确保agents目录存在
        self.agents_dir.mkdir(parents=True, exist_ok=True)

        for agent_name in selected_agents:
            agent_info = next((a for a in agents_available if a['name'] == agent_name), None)
            if agent_info:
                agent_path = self.agents_dir / agent_name
                try:
                    print(f"  正在安装 {agent_name}...")
                    # 这里可以实现真实的下载逻辑
                    # 目前创建一个示例配置文件
                    agent_path.mkdir(exist_ok=True)
                    config_file = agent_path / "config.json"
                    with open(config_file, 'w', encoding='utf-8') as f:
                        json.dump(agent_info, f, indent=2, ensure_ascii=False)
                    print(f"  {Colors.green('✓')} {agent_name} 安装成功")
                    print(f"    来源: {agent_info['source']}")
                    print(f"    路径: {agent_path}")
                except Exception as e:
                    print(f"  {Colors.red('✗')} {agent_name} 安装失败: {e}")

    def _install_skills(self, selected_skills: List[str]) -> None:
        """安装选中的skills"""
        if not selected_skills:
            return

        print(f"\n{Colors.cyan('正在安装选中的 Skills...')}")
        skills_available = self._get_available_skills()

        # 确保skills目录存在
        self.skills_dir.mkdir(parents=True, exist_ok=True)

        for skill_name in selected_skills:
            skill_info = next((s for s in skills_available if s['name'] == skill_name), None)
            if skill_info:
                # 检查是否已安装
                skill_path = self.skills_dir / skill_name
                if skill_path.exists():
                    print(f"  {Colors.yellow('⚠')} {skill_name} 已存在，跳过安装")
                    continue

                try:
                    print(f"  正在安装 {skill_name}...")
                    # 实现skills安装逻辑
                    skill_path.mkdir(exist_ok=True)
                    config_file = skill_path / "skill.json"
                    with open(config_file, 'w', encoding='utf-8') as f:
                        json.dump(skill_info, f, indent=2, ensure_ascii=False)
                    print(f"  {Colors.green('✓')} {skill_name} 安装成功")
                    print(f"    来源: {skill_info['source']}")
                    print(f"    路径: {skill_path}")
                except Exception as e:
                    print(f"  {Colors.red('✗')} {skill_name} 安装失败: {e}")

    def _install_hooks(self, selected_hooks: List[str]) -> None:
        """安装选中的hooks"""
        if not selected_hooks:
            return

        print(f"\n{Colors.cyan('正在安装选中的 Hooks...')}")
        hooks_available = self._generate_cleanup_hooks()

        # 确保hooks目录存在
        self.hooks_dir.mkdir(parents=True, exist_ok=True)

        for hook_name in selected_hooks:
            hook_info = hooks_available.get(hook_name.replace(' - ', '-').split(' - ')[0])
            if hook_info:
                try:
                    hook_file = self.hooks_dir / f"{hook_name.split(' - ')[0]}.sh"
                    print(f"  正在安装 {hook_name}...")
                    with open(hook_file, 'w', encoding='utf-8') as f:
                        f.write(hook_info['script'])
                    # 设置可执行权限
                    hook_file.chmod(0o755)
                    print(f"  {Colors.green('✓')} {hook_name} 安装成功")
                    print(f"    路径: {hook_file}")
                except Exception as e:
                    print(f"  {Colors.red('✗')} {hook_name} 安装失败: {e}")

    def _process_claude_extensions(self) -> None:
        """处理Claude扩展功能的安装"""
        extensions = self.config.claude_extensions

        # 处理agents
        if extensions.get('enable_agents') in ['yes', 'selective']:
            selected_agents = extensions.get('selected_agents', [])
            if isinstance(selected_agents, list):
                # 提取agent名称（去掉描述部分）
                agent_names = [agent.split(' - ')[0] for agent in selected_agents if agent != self.SKIP_OPTION]
                self._install_agents(agent_names)

        # 处理skills
        if extensions.get('enable_skills') in ['yes', 'selective']:
            selected_skills = extensions.get('selected_skills', [])
            if isinstance(selected_skills, list):
                skill_names = [skill.split(' - ')[0] for skill in selected_skills if skill != self.SKIP_OPTION]
                self._install_skills(skill_names)

        # 处理hooks
        if extensions.get('enable_hooks') in ['yes', 'cleanup-only']:
            selected_hooks = extensions.get('hook_types', [])
            if isinstance(selected_hooks, list):
                self._install_hooks([hook for hook in selected_hooks if hook != self.SKIP_OPTION])

    def _initialize_questions(self) -> Dict[str, List[Question]]:
        """初始化所有问题配置"""
        return {
            "project": [
                Question(
                    key="name",
                    question="项目名称是什么？",
                    type=QuestionType.STRING,
                    required=True,
                    validate=self._validate_project_name,
                    help_text="只能包含小写字母、数字、短横线和下划线"
                ),
                Question(
                    key="description",
                    question="项目的核心目标和功能是什么？",
                    type=QuestionType.STRING,
                    required=True
                ),
                Question(
                    key="type",
                    question="项目类型？",
                    type=QuestionType.CHOICE,
                    required=False,
                    choices=[
                        "web-app - 网页应用",
                        "mobile-app - 移动应用",
                        "desktop-app - 桌面应用",
                        "api-service - API服务",
                        "full-stack - 全栈应用",
                        "micro-frontend - 微前端",
                        "component-library - 组件库",
                        "cli-tool - 命令行工具"
                    ]
                ),
                Question(
                    key="scale",
                    question="项目规模？",
                    type=QuestionType.CHOICE,
                    required=False,
                    choices=[
                        "small - 小型项目（1-3人，<6个月）",
                        "medium - 中型项目（3-8人，6-18个月）",
                        "large - 大型项目（8+人，>18个月）",
                        "enterprise - 企业级项目"
                    ]
                )
            ],

            "architecture": [
                Question(
                    key="pattern",
                    question="首选架构模式？",
                    type=QuestionType.CHOICE,
                    required=False,
                    choices=[
                        "monolithic - 单体架构",
                        "microservices - 微服务架构",
                        "modular-monolith - 模块化单体",
                        "serverless - 无服务器架构",
                        "jamstack - JAMStack架构",
                        "micro-frontend - 微前端架构"
                    ]
                ),
                Question(
                    key="separation",
                    question="前后端分离？",
                    type=QuestionType.CHOICE,
                    required=False,
                    choices=[
                        "separated - 完全分离（独立部署）",
                        "bff - Backend For Frontend模式",
                        "ssr - 服务端渲染",
                        "ssg - 静态站点生成",
                        "monolithic - 前后端一体"
                    ]
                ),
                Question(
                    key="communication",
                    question="前后端通信方式？",
                    type=QuestionType.MULTIPLE,
                    required=False,
                    choices=[
                        "rest - RESTful API",
                        "graphql - GraphQL",
                        "websocket - WebSocket",
                        "grpc - gRPC",
                        "sse - Server-Sent Events"
                    ]
                )
            ],

            "frontend": [
                Question(
                    key="framework",
                    question="前端框架？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "react - React 18+",
                        "vue - Vue 3+",
                        "angular - Angular 17+",
                        "svelte - Svelte/SvelteKit",
                        "solid - SolidJS",
                        "vanilla - 原生JavaScript",
                        "multiple - 多框架共存"
                    ]
                ),
                Question(
                    key="typescript",
                    question="是否使用TypeScript？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "strict - 严格模式",
                        "basic - 基础模式",
                        "gradual - 渐进式迁移",
                        "no - 不使用"
                    ]
                ),
                Question(
                    key="bundler",
                    question="构建工具？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "vite - Vite（推荐）",
                        "webpack - Webpack",
                        "turbopack - Turbopack",
                        "rollup - Rollup",
                        "parcel - Parcel",
                        "rspack - Rspack"
                    ]
                ),
                Question(
                    key="styling",
                    question="样式方案？",
                    type=QuestionType.MULTIPLE,
                    choices=[
                        "tailwind - TailwindCSS",
                        "styled-components - Styled Components",
                        "emotion - Emotion",
                        "sass - SASS/SCSS",
                        "css-modules - CSS Modules",
                        "vanilla-extract - Vanilla Extract",
                        "unocss - UnoCSS"
                    ]
                ),
                Question(
                    key="state_management",
                    question="状态管理？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "context - React Context / Vue Provide",
                        "redux-toolkit - Redux Toolkit",
                        "zustand - Zustand",
                        "pinia - Pinia (Vue)",
                        "mobx - MobX",
                        "recoil - Recoil",
                        "jotai - Jotai",
                        "none - 不需要复杂状态管理"
                    ]
                ),
                Question(
                    key="routing",
                    question="路由方案？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "react-router - React Router v6",
                        "next-router - Next.js Router",
                        "vue-router - Vue Router 4",
                        "angular-router - Angular Router",
                        "reach-router - Reach Router",
                        "custom - 自定义路由"
                    ]
                ),
                Question(
                    key="ui_library",
                    question="UI组件库？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "custom - 自定义组件库",
                        "ant-design - Ant Design",
                        "material-ui - Material-UI",
                        "chakra-ui - Chakra UI",
                        "mantine - Mantine",
                        "element-plus - Element Plus (Vue)",
                        "vuetify - Vuetify (Vue)",
                        "headless-ui - Headless UI",
                        "shadcn-ui - shadcn/ui"
                    ]
                )
            ],

            "backend": [
                Question(
                    key="language",
                    question="后端编程语言？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "node - Node.js",
                        "python - Python",
                        "java - Java",
                        "go - Go",
                        "rust - Rust",
                        "php - PHP",
                        "csharp - C#",
                        "ruby - Ruby",
                        "none - 纯前端项目"
                    ]
                ),
                Question(
                    key="framework",
                    question="后端框架？",
                    type=QuestionType.CHOICE,
                    condition=lambda config: config.backend.get("language") != "none",
                    choices=[
                        "express - Express.js (Node.js)",
                        "fastify - Fastify (Node.js)",
                        "nest - NestJS (Node.js)",
                        "fastapi - FastAPI (Python)",
                        "django - Django (Python)",
                        "flask - Flask (Python)",
                        "spring-boot - Spring Boot (Java)",
                        "gin - Gin (Go)",
                        "echo - Echo (Go)"
                    ]
                ),
                Question(
                    key="api_style",
                    question="API设计风格？",
                    type=QuestionType.MULTIPLE,
                    condition=lambda config: config.backend.get("language") != "none",
                    choices=[
                        "rest - RESTful API",
                        "graphql - GraphQL",
                        "rpc - RPC (gRPC/tRPC)",
                        "websocket - WebSocket API",
                        "sse - Server-Sent Events"
                    ]
                )
            ],

            "database": [
                Question(
                    key="primary",
                    question="主数据库？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "postgresql - PostgreSQL",
                        "mysql - MySQL",
                        "mongodb - MongoDB",
                        "sqlite - SQLite",
                        "redis - Redis",
                        "none - 不需要数据库"
                    ]
                ),
                Question(
                    key="orm",
                    question="ORM/ODM工具？",
                    type=QuestionType.CHOICE,
                    condition=lambda config: config.database.get("primary") != "none",
                    choices=[
                        "prisma - Prisma",
                        "typeorm - TypeORM",
                        "sequelize - Sequelize",
                        "mongoose - Mongoose",
                        "drizzle - Drizzle ORM",
                        "knex - Knex.js",
                        "raw - 原生SQL"
                    ]
                ),
                Question(
                    key="cache",
                    question="缓存策略？",
                    type=QuestionType.MULTIPLE,
                    choices=[
                        "memory - 内存缓存",
                        "redis - Redis缓存",
                        "cdn - CDN缓存",
                        "browser - 浏览器缓存",
                        "none - 不使用缓存"
                    ]
                )
            ],

            "deployment": [
                Question(
                    key="hosting",
                    question="部署平台？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "vercel - Vercel",
                        "netlify - Netlify",
                        "aws - AWS",
                        "azure - Azure",
                        "gcp - Google Cloud",
                        "docker - Docker容器",
                        "kubernetes - Kubernetes",
                        "traditional - 传统服务器"
                    ]
                ),
                Question(
                    key="ci_cd",
                    question="CI/CD工具？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "github-actions - GitHub Actions",
                        "gitlab-ci - GitLab CI",
                        "jenkins - Jenkins",
                        "azure-devops - Azure DevOps",
                        "circleci - CircleCI",
                        "none - 手动部署"
                    ]
                ),
                Question(
                    key="monitoring",
                    question="监控方案？",
                    type=QuestionType.MULTIPLE,
                    choices=[
                        "sentry - Sentry (错误监控)",
                        "datadog - Datadog",
                        "new-relic - New Relic",
                        "prometheus - Prometheus + Grafana",
                        "analytics - 用户行为分析",
                        "none - 不需要监控"
                    ]
                )
            ],

            "development": [
                Question(
                    key="package_manager",
                    question="包管理工具？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "pnpm - pnpm（推荐）",
                        "npm - npm",
                        "yarn - Yarn",
                        "bun - Bun"
                    ]
                ),
                Question(
                    key="code_quality",
                    question="代码质量工具？",
                    type=QuestionType.MULTIPLE,
                    choices=[
                        "eslint - ESLint",
                        "prettier - Prettier",
                        "husky - Husky (Git hooks)",
                        "lint-staged - lint-staged",
                        "commitizen - Commitizen",
                        "conventional-commits - Conventional Commits"
                    ]
                ),
                Question(
                    key="git_strategy",
                    question="Git分支策略？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "git-flow - Git Flow",
                        "github-flow - GitHub Flow",
                        "gitlab-flow - GitLab Flow",
                        "trunk-based - Trunk-based Development"
                    ]
                )
            ],

            "testing": [
                Question(
                    key="strategy",
                    question="测试策略？",
                    type=QuestionType.MULTIPLE,
                    choices=[
                        "unit - 单元测试",
                        "integration - 集成测试",
                        "e2e - 端到端测试",
                        "visual - 视觉回归测试",
                        "performance - 性能测试",
                        "accessibility - 可访问性测试"
                    ]
                ),
                Question(
                    key="tools",
                    question="测试工具？",
                    type=QuestionType.MULTIPLE,
                    choices=[
                        "jest - Jest",
                        "vitest - Vitest",
                        "playwright - Playwright",
                        "cypress - Cypress",
                        "testing-library - Testing Library",
                        "storybook - Storybook"
                    ]
                ),
                Question(
                    key="coverage",
                    question="测试覆盖率要求？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "high - 高覆盖率 (>90%)",
                        "medium - 中等覆盖率 (70-90%)",
                        "basic - 基础覆盖率 (50-70%)",
                        "minimal - 最小覆盖率 (<50%)"
                    ]
                )
            ],

            "security": [
                Question(
                    key="authentication",
                    question="认证方案？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "jwt - JWT Token",
                        "oauth2 - OAuth 2.0",
                        "auth0 - Auth0",
                        "firebase-auth - Firebase Auth",
                        "supabase-auth - Supabase Auth",
                        "session - Session Based",
                        "none - 不需要认证"
                    ]
                ),
                Question(
                    key="authorization",
                    question="授权模式？",
                    type=QuestionType.CHOICE,
                    condition=lambda config: config.security.get("authentication") != "none",
                    choices=[
                        "rbac - 基于角色 (RBAC)",
                        "abac - 基于属性 (ABAC)",
                        "simple - 简单权限控制",
                        "none - 不需要细粒度授权"
                    ]
                ),
                Question(
                    key="security_measures",
                    question="安全措施？",
                    type=QuestionType.MULTIPLE,
                    choices=[
                        "https - HTTPS强制",
                        "cors - CORS配置",
                        "csp - Content Security Policy",
                        "rate-limiting - 请求限流",
                        "input-validation - 输入验证",
                        "sql-injection - SQL注入防护",
                        "xss-protection - XSS防护"
                    ]
                )
            ],

            "performance": [
                Question(
                    key="optimization",
                    question="性能优化策略？",
                    type=QuestionType.MULTIPLE,
                    choices=[
                        "code-splitting - 代码分割",
                        "lazy-loading - 懒加载",
                        "caching - 缓存策略",
                        "compression - 资源压缩",
                        "cdn - CDN加速",
                        "service-worker - Service Worker",
                        "preloading - 资源预加载"
                    ]
                ),
                Question(
                    key="bundle_analysis",
                    question="是否需要bundle分析？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "yes - 是，需要定期分析",
                        "development - 只在开发时分析",
                        "no - 不需要"
                    ]
                )
            ],

            "claude_extensions": [
                Question(
                    key="enable_agents",
                    question="是否启用Claude Agents？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "yes - 启用，提供专业化AI助手",
                        "selective - 选择性启用部分agents",
                        "no - 不启用"
                    ],
                    help_text="Agents提供专业化的AI助手功能"
                ),
                Question(
                    key="selected_agents",
                    question="选择需要安装的Agents？",
                    type=QuestionType.MULTIPLE,
                    condition=lambda config: config.claude_extensions.get("enable_agents") in ["yes", "selective"],
                    choices=[
                        "frontend-developer - 前端开发专家",
                        "backend-architect - 后端架构师",
                        "code-reviewer - 代码审查专家",
                        "test-engineer - 测试工程师",
                        "security-auditor - 安全审计专家",
                        "ui-ux-designer - UI/UX设计师",
                        "database-architect - 数据库架构师"
                    ]
                ),
                Question(
                    key="enable_skills",
                    question="是否启用Claude Skills？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "yes - 启用，扩展Claude功能",
                        "selective - 选择性启用部分skills",
                        "no - 不启用"
                    ],
                    help_text="Skills为Claude提供特定领域的专业能力"
                ),
                Question(
                    key="selected_skills",
                    question="选择需要安装的Skills？",
                    type=QuestionType.MULTIPLE,
                    condition=lambda config: config.claude_extensions.get("enable_skills") in ["yes", "selective"],
                    choices=[
                        "pdf - PDF文档处理",
                        "xlsx - Excel文件处理",
                        "web-artifacts-builder - Web组件构建",
                        "frontend-design - 前端设计工具",
                        "canvas-design - 视觉设计工具",
                        "algorithmic-art - 算法艺术生成"
                    ]
                ),
                Question(
                    key="enable_hooks",
                    question="是否启用Claude Hooks？",
                    type=QuestionType.CHOICE,
                    choices=[
                        "yes - 启用自动化hooks",
                        "cleanup-only - 只启用清理hooks",
                        "no - 不启用"
                    ],
                    help_text="Hooks在特定事件时自动执行脚本"
                ),
                Question(
                    key="hook_types",
                    question="选择需要的Hook类型？",
                    type=QuestionType.MULTIPLE,
                    condition=lambda config: config.claude_extensions.get("enable_hooks") in ["yes", "cleanup-only"],
                    choices=[
                        "post-conversation - 对话后清理",
                        "pre-commit - 提交前检查",
                        "post-build - 构建后处理",
                        "error-handler - 错误处理"
                    ]
                )
            ]
        }

    def _get_user_input(self, prompt: str) -> str:
        """获取用户输入"""
        try:
            return input(f"{prompt} ").strip()
        except KeyboardInterrupt:
            print(f"\n{Colors.yellow('已取消初始化')}")
            sys.exit(0)

    def _display_choices(self, choices: List[str], allow_skip: bool = True) -> None:
        """显示选择项"""
        for i, choice in enumerate(choices, 1):
            print(f"  {Colors.gray(f'{i}. {choice}')}")

        if allow_skip:
            print(f"  {Colors.gray(f'{len(choices) + 1}. {self.SKIP_OPTION}')}")

    def _ask_choice_question(self, question: Question, section: str) -> None:
        """处理单选题"""
        choices = question.choices or []

        # 添加问题标记
        if question.required and not question.condition:
            mark = f"{Colors.red('*')}"
            mark_desc = f"{Colors.red('[必填]')}"
        elif question.condition:
            mark = f"{Colors.yellow('?')}"
            mark_desc = f"{Colors.yellow('[条件]')}"
        else:
            mark = f"{Colors.gray('○')}"
            mark_desc = f"{Colors.gray('[可选]')}"

        print(f"\n{mark} {Colors.cyan(question.question)} {mark_desc}")

        if question.help_text:
            print(f"{Colors.gray(f'💡 提示: {question.help_text}')}")

        self._display_choices(choices, question.allow_skip)

        while True:
            answer = self._get_user_input("请选择 (输入数字)")

            if not answer:
                if not question.required:
                    return
                print(f"{Colors.red('此项为必填，请选择一个选项')}")
                continue

            try:
                index = int(answer) - 1
                if 0 <= index < len(choices):
                    # 提取选项的key（去掉描述部分）
                    value = choices[index].split(' - ')[0]
                    getattr(self.config, section)[question.key] = value
                    return
                elif question.allow_skip and index == len(choices):
                    # 选择"暂不考虑"
                    getattr(self.config, section)[question.key] = self.SKIP_OPTION
                    return
                else:
                    print(f"{Colors.red('无效选择，请重新输入')}")
            except ValueError:
                print(f"{Colors.red('请输入数字')}")

    def _ask_multiple_question(self, question: Question, section: str) -> None:
        """处理多选题"""
        choices = question.choices or []

        # 添加问题标记
        if question.required and not question.condition:
            mark = f"{Colors.red('*')}"
            mark_desc = f"{Colors.red('[必填]')}"
        elif question.condition:
            mark = f"{Colors.yellow('?')}"
            mark_desc = f"{Colors.yellow('[条件]')}"
        else:
            mark = f"{Colors.gray('○')}"
            mark_desc = f"{Colors.gray('[可选]')}"

        print(f"\n{mark} {Colors.cyan(question.question)} {mark_desc}")

        if question.help_text:
            print(f"{Colors.gray(f'💡 提示: {question.help_text}')}")

        self._display_choices(choices, question.allow_skip)

        while True:
            answer = self._get_user_input("请选择多个选项 (用逗号分隔数字)")

            if not answer:
                if not question.required:
                    return
                print(f"{Colors.red('此项为必填，请至少选择一个选项')}")
                continue

            # 检查是否选择"暂不考虑"
            try:
                indices = [int(x.strip()) - 1 for x in answer.split(',')]
                if question.allow_skip and (len(choices)) in indices:
                    getattr(self.config, section)[question.key] = [self.SKIP_OPTION]
                    return

                # 验证所有索引都有效
                if all(0 <= i < len(choices) for i in indices):
                    selected = [choices[i].split(' - ')[0] for i in indices]
                    getattr(self.config, section)[question.key] = selected
                    return
                else:
                    print(f"{Colors.red('包含无效选择，请重新输入')}")
            except ValueError:
                print(f"{Colors.red('请输入有效的数字格式（如：1,3,5）')}")

    def _ask_string_question(self, question: Question, section: str) -> None:
        """处理字符串输入题"""

        # 添加问题标记
        if question.required and not question.condition:
            mark = f"{Colors.red('*')}"
            mark_desc = f"{Colors.red('[必填]')}"
        elif question.condition:
            mark = f"{Colors.yellow('?')}"
            mark_desc = f"{Colors.yellow('[条件]')}"
        else:
            mark = f"{Colors.gray('○')}"
            mark_desc = f"{Colors.gray('[可选]')}"

        print(f"\n{mark} {Colors.cyan(question.question)} {mark_desc}")

        if question.help_text:
            print(f"{Colors.gray(f'💡 提示: {question.help_text}')}")

        if question.allow_skip and not question.required:
            skip_msg = '(直接按回车跳过或选择"暂不考虑")'
            print(f"{Colors.gray(skip_msg)}")

        while True:
            answer = self._get_user_input("请输入")

            if not answer:
                if not question.required:
                    return
                if question.allow_skip:
                    getattr(self.config, section)[question.key] = self.SKIP_OPTION
                    return
                print(f"{Colors.red('此项为必填')}")
                continue

            # 验证输入
            if question.validate and not question.validate(answer):
                print(f"{Colors.red(question.help_text or '输入格式不正确')}")
                continue

            getattr(self.config, section)[question.key] = answer
            return

    def _ask_question(self, question: Question, section: str) -> None:
        """根据问题类型分发处理"""
        # 检查条件
        if question.condition and not question.condition(self.config):
            return

        if question.type == QuestionType.CHOICE:
            self._ask_choice_question(question, section)
        elif question.type == QuestionType.MULTIPLE:
            self._ask_multiple_question(question, section)
        elif question.type == QuestionType.STRING:
            self._ask_string_question(question, section)

    def _display_initialization_framework(self) -> None:
        """显示初始化流程框架图"""
        print(f"\n{Colors.bold(Colors.blue('📋 初始化流程概览'))}")
        print(f"{Colors.gray('='*60)}")

        framework_diagram = """
┌─────────────────────────────────────────────────────────┐
│                   Claude 项目初始化流程                    │
├─────────────────────────────────────────────────────────┤
│  1. 📁 项目基础信息 (4个问题)                              │
│     • 项目名称 [必填] • 项目描述 [必填]                     │
│     • 项目类型 [可选] • 项目规模 [可选]                     │
│                                                         │
│  2. 🏗️  架构设计 (3个问题)                                │
│     • 架构模式 [可选] • 前后端分离 [可选]                   │
│     • 通信方式 [可选]                                      │
│                                                         │
│  3. 🎨 前端技术栈 (7个问题)                                │
│     • 前端框架 [可选] • TypeScript [可选]                  │
│     • 构建工具 [可选] • 样式方案 [可选]                     │
│     • 状态管理 [可选] • 路由方案 [可选]                     │
│     • UI组件库 [可选]                                      │
│                                                         │
│  4. ⚙️  后端技术栈 (3个问题)                               │
│     • 后端语言 [可选] • 后端框架 [条件] • API风格 [条件]     │
│                                                         │
│  5. 🗄️  数据库配置 (3个问题)                              │
│     • 主数据库 [可选] • ORM工具 [条件] • 缓存策略 [可选]     │
│                                                         │
│  6. 🚀 部署运维 (3个问题)                                 │
│     • 部署平台 [可选] • CI/CD工具 [可选]                   │
│     • 监控方案 [可选]                                      │
│                                                         │
│  7. 🛠️  开发工具 (3个问题)                                │
│     • 包管理器 [可选] • 代码质量工具 [可选]                 │
│     • Git策略 [可选]                                       │
│                                                         │
│  8. 🧪 测试策略 (3个问题)                                 │
│     • 测试策略 [可选] • 测试工具 [可选]                     │
│     • 覆盖率要求 [可选]                                    │
│                                                         │
│  9. 🔒 安全配置 (3个问题)                                 │
│     • 认证方案 [可选] • 授权模式 [条件]                     │
│     • 安全措施 [可选]                                      │
│                                                         │
│ 10. ⚡ 性能优化 (2个问题)                                 │
│     • 优化策略 [可选] • Bundle分析 [可选]                  │
│                                                         │
│ 11. 🤖 Claude扩展功能 (6个问题)                           │
│     • 启用Agents [可选] • 选择Agents [条件]               │
│     • 启用Skills [可选] • 选择Skills [条件]               │
│     • 启用Hooks [可选] • 选择Hooks [条件]                │
└─────────────────────────────────────────────────────────┘
        """

        print(f"{Colors.cyan(framework_diagram)}")

        print(f"\n{Colors.bold('📊 问题统计：')}")
        total_questions = self._count_questions()
        required_questions = self._count_required_questions()
        conditional_questions = self._count_conditional_questions()
        optional_questions = total_questions - required_questions - conditional_questions

        print(f"  {Colors.green('✓')} 必填问题: {required_questions} 个")
        print(f"  {Colors.yellow('?')} 条件问题: {conditional_questions} 个 (根据前面选择显示)")
        print(f"  {Colors.gray('○')} 可选问题: {optional_questions} 个")
        print(f"  {Colors.bold('Σ')} 问题总数: {total_questions} 个")

        print(f"\n{Colors.bold('🎯 问题标记说明：')}")
        print(f"  {Colors.red('*')} 必填 - 必须回答的问题")
        print(f"  {Colors.yellow('?')} 条件 - 根据前面回答显示的问题")
        print(f"  {Colors.gray('○')} 可选 - 可选择\"暂不考虑\"跳过的问题")

        print(f"\n{Colors.gray('='*60)}")

    def _count_questions(self) -> int:
        """统计问题总数"""
        count = 0
        for questions in self.questions.values():
            count += len(questions)
        return count

    def _count_required_questions(self) -> int:
        """统计必填问题数量"""
        count = 0
        for questions in self.questions.values():
            for question in questions:
                if question.required and not question.condition:
                    count += 1
        return count

    def _count_conditional_questions(self) -> int:
        """统计条件问题数量"""
        count = 0
        for questions in self.questions.values():
            for question in questions:
                if question.condition:
                    count += 1
        return count

    def _ask_continue_or_preview(self) -> str:
        """询问用户是否继续或查看问题预览"""
        print(f"\n{Colors.bold('请选择操作：')}")
        print(f"  {Colors.cyan('1.')} 开始问答配置")
        print(f"  {Colors.cyan('2.')} 查看详细问题预览")
        print(f"  {Colors.cyan('3.')} 退出程序")

        while True:
            choice = self._get_user_input("请选择 (1-3)")
            if choice in ['1', '2', '3']:
                return choice
            print(f"{Colors.red('请输入有效选择 (1-3)')}")

    def _display_questions_preview(self) -> None:
        """显示详细问题预览"""
        print(f"\n{Colors.bold(Colors.blue('📝 详细问题预览'))}")
        print(f"{Colors.gray('='*60)}")

        section_titles = {
            "project": "📁 项目基础信息",
            "architecture": "🏗️ 架构设计",
            "frontend": "🎨 前端技术栈",
            "backend": "⚙️ 后端技术栈",
            "database": "🗄️ 数据库配置",
            "deployment": "🚀 部署运维",
            "development": "🛠️ 开发工具",
            "testing": "🧪 测试策略",
            "security": "🔒 安全配置",
            "performance": "⚡ 性能优化",
            "claude_extensions": "🤖 Claude扩展功能"
        }

        for section, questions in self.questions.items():
            print(f"\n{Colors.bold(Colors.yellow(section_titles.get(section, section)))}")
            print(f"{Colors.gray('-'*40)}")

            for i, question in enumerate(questions, 1):
                # 问题标记
                if question.required and not question.condition:
                    mark = f"{Colors.red('*')}"
                    mark_desc = "必填"
                elif question.condition:
                    mark = f"{Colors.yellow('?')}"
                    mark_desc = "条件"
                else:
                    mark = f"{Colors.gray('○')}"
                    mark_desc = "可选"

                print(f"  {mark} {i}. {question.question} {Colors.gray(f'[{mark_desc}]')}")

                if question.help_text:
                    print(f"     {Colors.gray(f'💡 {question.help_text}')}")

                if question.condition:
                    print(f"     {Colors.gray('🔗 条件：根据前面选择显示')}")

        print(f"\n{Colors.gray('='*60)}")

        # 询问是否开始配置
        print(f"\n{Colors.bold('查看完毕，请选择：')}")
        print(f"  {Colors.cyan('1.')} 开始问答配置")
        print(f"  {Colors.cyan('2.')} 退出程序")

        while True:
            choice = self._get_user_input("请选择 (1-2)")
            if choice == '1':
                return
            elif choice == '2':
                print(f"{Colors.yellow('已退出程序')}")
                sys.exit(0)
            print(f"{Colors.red('请输入有效选择 (1-2)')}")

    def collect_requirements(self) -> None:
        """收集项目需求"""
        print(f"\n{Colors.bold(Colors.blue('🚀 欢迎使用 Claude 项目初始化工具 v2.0.0'))}")

        # 检测初始化类型
        self.init_type = self._detect_initialization_type()

        if self.init_type == InitializationType.EXISTING_PROJECT:
            print(f"{Colors.cyan('检测到现有项目，正在分析项目结构...')}")
            self.config.analysis = self._analyze_existing_project()
            print(f"\n{Colors.green('项目分析完成：')}")
            print(f"  项目类型: {self.config.analysis.project_type}")
            print(f"  检测到的语言: {', '.join(self.config.analysis.detected_languages)}")
            print(f"  检测到的框架: {', '.join(self.config.analysis.detected_frameworks)}")
            print(f"  包管理器: {', '.join(self.config.analysis.package_managers)}")
            if self.config.analysis.has_tests:
                print(f"  {Colors.green('✓')} 已有测试框架")
            if self.config.analysis.has_ci_cd:
                print(f"  {Colors.green('✓')} 已有CI/CD配置")
        else:
            print(f"{Colors.cyan('初始化新项目')}")

        # 显示初始化流程框架图
        self._display_initialization_framework()

        # 询问用户操作选择
        while True:
            choice = self._ask_continue_or_preview()

            if choice == '1':
                # 开始问答配置
                break
            elif choice == '2':
                # 显示详细问题预览
                self._display_questions_preview()
                break
            elif choice == '3':
                # 退出程序
                print(f"{Colors.yellow('已退出程序')}")
                sys.exit(0)

        print(f"\n{Colors.gray('='*60)}")
        print(f"{Colors.bold(Colors.green('🎯 开始问答配置'))}")
        skip_msg = '每个问题都可以选择"暂不考虑"来跳过不需要的配置'
        print(f"{Colors.gray(skip_msg)}\n")

        section_titles = {
            "project": "📁 项目基础信息",
            "architecture": "🏗️ 架构设计",
            "frontend": "🎨 前端技术栈",
            "backend": "⚙️ 后端技术栈",
            "database": "🗄️ 数据库配置",
            "deployment": "🚀 部署运维",
            "development": "🛠️ 开发工具",
            "testing": "🧪 测试策略",
            "security": "🔒 安全配置",
            "performance": "⚡ 性能优化",
            "claude_extensions": "🤖 Claude 扩展功能"
        }

        total_sections = len(self.questions)
        current_section = 0

        for section, questions in self.questions.items():
            current_section += 1
            progress = f"({current_section}/{total_sections})"

            print(f"\n{Colors.gray('='*60)}")
            print(f"{Colors.bold(Colors.yellow(f'{section_titles.get(section, section)} {Colors.gray(progress)}'))}")

            # 显示该章节的问题概览
            section_question_count = len(questions)
            required_in_section = sum(1 for q in questions if q.required and not q.condition)
            optional_in_section = section_question_count - required_in_section

            if required_in_section > 0:
                print(f"{Colors.gray(f'本节共 {section_question_count} 个问题，其中 {required_in_section} 个必填，{optional_in_section} 个可选')}")
            else:
                print(f"{Colors.gray(f'本节共 {section_question_count} 个问题，均为可选')}")

            print(f"{Colors.gray('-'*60)}")

            # 逐个处理问题
            question_count = 0
            for question in questions:
                question_count += 1

                # 显示问题进度
                question_progress = f"[{question_count}/{section_question_count}]"
                print(f"\n{Colors.gray(f'问题进度: {question_progress}')}")

                self._ask_question(question, section)

            # 章节完成提示
            print(f"\n{Colors.green('✅')} {Colors.bold(Colors.green('章节完成！'))}")

            if current_section < total_sections:
                input(f"{Colors.gray('按回车键继续下一章节...')}")

        print(f"\n{Colors.gray('='*60)}")
        print(f"{Colors.bold(Colors.green('🎉 所有问题回答完成！'))}")

    def _format_value(self, value: Any) -> str:
        """格式化配置值用于显示"""
        if value == self.SKIP_OPTION:
            return "暂不考虑"
        elif isinstance(value, list):
            if len(value) == 1 and value[0] == self.SKIP_OPTION:
                return "暂不考虑"
            return ", ".join(str(v) for v in value if v != self.SKIP_OPTION)
        else:
            return str(value)

    def generate_claude_md(self) -> str:
        """生成CLAUDE.md内容"""
        config_dict = {
            "project": self.config.project,
            "architecture": self.config.architecture,
            "frontend": self.config.frontend,
            "backend": self.config.backend,
            "database": self.config.database,
            "deployment": self.config.deployment,
            "development": self.config.development,
            "testing": self.config.testing,
            "security": self.config.security,
            "performance": self.config.performance
        }

        # 生成基础信息部分
        md_content = f"""# CLAUDE.md

## 项目概述
**问**：项目名称是什么？
**答**：{self._format_value(config_dict['project'].get('name', '待定'))}

**问**：项目的核心目标和功能是什么？
**答**：{self._format_value(config_dict['project'].get('description', '待定'))}

**问**：项目类型和规模？
**答**：{self._format_value(config_dict['project'].get('type', '待定'))}，{self._format_value(config_dict['project'].get('scale', '待定'))}

---

## 架构设计
**问**：采用什么架构模式？
**答**：{self._format_value(config_dict['architecture'].get('pattern', '待定'))}

**问**：前后端架构？
**答**：{self._format_value(config_dict['architecture'].get('separation', '待定'))}

**问**：前后端通信方式？
**答**：{self._format_value(config_dict['architecture'].get('communication', '待定'))}

---

## 前端技术栈
**问**：前端框架使用哪些？
**答**：{self._format_value(config_dict['frontend'].get('framework', '待定'))}

**问**：是否使用TypeScript？
**答**：{self._format_value(config_dict['frontend'].get('typescript', '待定'))}

**问**：构建工具是什么？
**答**：{self._format_value(config_dict['frontend'].get('bundler', '待定'))}

**问**：样式方案？
**答**：{self._format_value(config_dict['frontend'].get('styling', '待定'))}

**问**：状态管理方案？
**答**：{self._format_value(config_dict['frontend'].get('state_management', '待定'))}

**问**：路由方案？
**答**：{self._format_value(config_dict['frontend'].get('routing', '待定'))}

**问**：UI组件库？
**答**：{self._format_value(config_dict['frontend'].get('ui_library', '待定'))}

---

## 后端技术栈
**问**：后端编程语言？
**答**：{self._format_value(config_dict['backend'].get('language', '待定'))}
"""

        # 如果有后端语言且不是none，添加后端相关配置
        if config_dict['backend'].get('language') not in ['none', self.SKIP_OPTION, None]:
            md_content += f"""
**问**：后端框架？
**答**：{self._format_value(config_dict['backend'].get('framework', '待定'))}

**问**：API设计风格？
**答**：{self._format_value(config_dict['backend'].get('api_style', '待定'))}"""

        md_content += f"""

---

## 数据库配置
**问**：主数据库？
**答**：{self._format_value(config_dict['database'].get('primary', '待定'))}
"""

        # 如果有数据库且不是none，添加ORM配置
        if config_dict['database'].get('primary') not in ['none', self.SKIP_OPTION, None]:
            md_content += f"""
**问**：ORM/ODM工具？
**答**：{self._format_value(config_dict['database'].get('orm', '待定'))}"""

        md_content += f"""
**问**：缓存策略？
**答**：{self._format_value(config_dict['database'].get('cache', '待定'))}

---

## 部署运维
**问**：部署平台？
**答**：{self._format_value(config_dict['deployment'].get('hosting', '待定'))}

**问**：CI/CD工具？
**答**：{self._format_value(config_dict['deployment'].get('ci_cd', '待定'))}

**问**：监控方案？
**答**：{self._format_value(config_dict['deployment'].get('monitoring', '待定'))}

---

## 开发工具和流程
**问**：包管理工具？
**答**：{self._format_value(config_dict['development'].get('package_manager', '待定'))}

**问**：代码质量工具？
**答**：{self._format_value(config_dict['development'].get('code_quality', '待定'))}

**问**：Git分支策略？
**答**：{self._format_value(config_dict['development'].get('git_strategy', '待定'))}

---

## 测试策略
**问**：测试策略？
**答**：{self._format_value(config_dict['testing'].get('strategy', '待定'))}

**问**：测试工具？
**答**：{self._format_value(config_dict['testing'].get('tools', '待定'))}

**问**：测试覆盖率要求？
**答**：{self._format_value(config_dict['testing'].get('coverage', '待定'))}

---

## 安全配置
**问**：认证方案？
**答**：{self._format_value(config_dict['security'].get('authentication', '待定'))}
"""

        # 如果有认证且不是none，添加授权配置
        if config_dict['security'].get('authentication') not in ['none', self.SKIP_OPTION, None]:
            md_content += f"""
**问**：授权模式？
**答**：{self._format_value(config_dict['security'].get('authorization', '待定'))}"""

        md_content += f"""
**问**：安全措施？
**答**：{self._format_value(config_dict['security'].get('security_measures', '待定'))}

---

## 性能优化
**问**：性能优化策略？
**答**：{self._format_value(config_dict['performance'].get('optimization', '待定'))}

**问**：Bundle分析？
**答**：{self._format_value(config_dict['performance'].get('bundle_analysis', '待定'))}

---

## 项目结构
**问**：推荐的项目目录结构？
**答**：
```plaintext
/{config_dict['project'].get('name', 'project-name')}/
├── src/
{self._generate_project_structure()}
├── public/
├── tests/
├── docs/
├── .github/
│   └── workflows/
├── package.json
├── README.md
└── CLAUDE.md
```

---

## 架构图（Mermaid）
**问**：系统架构图？
**答**：
```mermaid
{self._generate_architecture_diagram()}
```

---

## Claude 指令
**问**：Claude 在开发时需要遵循哪些规则？
**答**：
{self._generate_claude_instructions()}

---

## 开发规范
**问**：代码规范要求？
**答**：
{self._generate_coding_standards()}

---

## Claude 扩展功能
**问**：启用了哪些 Claude 扩展功能？
**答**：
{self._generate_claude_extensions_summary()}

---

## 扩展配置
**问**：需要哪些额外配置文件？
**答**：
{self._generate_additional_configs()}
"""

        return md_content

    def _generate_project_structure(self) -> str:
        """生成项目结构"""
        structure = ""
        frontend = self.config.frontend
        backend = self.config.backend

        if frontend.get('framework') == 'react':
            structure += """│   ├── components/
│   ├── pages/
│   ├── hooks/
│   ├── contexts/
│   ├── utils/
│   └── types/"""
        elif frontend.get('framework') == 'vue':
            structure += """│   ├── components/
│   ├── views/
│   ├── composables/
│   ├── stores/
│   ├── utils/
│   └── types/"""
        else:
            structure += """│   ├── components/
│   ├── pages/
│   ├── utils/
│   └── types/"""

        if backend.get('language') not in ['none', self.SKIP_OPTION, None]:
            structure += """
│   ├── api/
│   ├── models/
│   ├── services/
│   ├── middleware/
│   └── config/"""

        return structure

    def _generate_architecture_diagram(self) -> str:
        """生成架构图"""
        arch = self.config.architecture
        frontend = self.config.frontend
        backend = self.config.backend

        if arch.get('separation') == 'separated':
            return f"""graph TB
    A[客户端] --> B[前端应用 - {frontend.get('framework', 'TBD')}]
    B --> C[API网关]
    C --> D[后端服务 - {backend.get('language', 'TBD')}]
    D --> E[数据库 - {self.config.database.get('primary', 'TBD')}]
    D --> F[缓存层]"""

        return """graph TD
    A[入口] --> B[应用程序]
    B --> C[路由层]
    B --> D[状态管理]
    B --> E[API层]
    E --> F[数据存储]"""

    def _generate_claude_instructions(self) -> str:
        """生成Claude指令"""
        instructions = []
        frontend = self.config.frontend
        testing = self.config.testing

        if frontend.get('typescript') not in ['no', self.SKIP_OPTION, None]:
            instructions.append("- 始终使用TypeScript进行类型定义")
            instructions.append("- 避免使用any类型，优先使用具体类型")

        instructions.append("- 遵循项目的代码规范和架构设计")
        instructions.append("- 优先考虑性能和可维护性")

        if testing.get('strategy') and 'unit' in testing.get('strategy', []):
            instructions.append("- 为新功能编写单元测试")

        instructions.append("- 在实现功能时参考此CLAUDE.md文档")

        return "\n".join(instructions)

    def _generate_coding_standards(self) -> str:
        """生成编码规范"""
        standards = []
        development = self.config.development
        frontend = self.config.frontend

        standards.append("- 使用2空格缩进")
        standards.append("- 变量使用camelCase，组件使用PascalCase")

        code_quality = development.get('code_quality', [])
        if isinstance(code_quality, list):
            if 'prettier' in code_quality:
                standards.append("- 使用Prettier格式化代码")
            if 'eslint' in code_quality:
                standards.append("- 遵循ESLint规则")

        if frontend.get('typescript') not in ['no', self.SKIP_OPTION, None]:
            standards.append("- 严格的TypeScript类型检查")

        return "\n".join(standards)

    def _generate_claude_extensions_summary(self) -> str:
        """生成Claude扩展功能总结"""
        extensions = self.config.claude_extensions
        if not extensions:
            return "未配置 Claude 扩展功能"

        summary = []

        # Agents
        if extensions.get('enable_agents') == 'yes':
            summary.append("- **Agents**: 已启用所有推荐的专业化AI助手")
        elif extensions.get('enable_agents') == 'selective':
            selected_agents = extensions.get('selected_agents', [])
            if selected_agents and selected_agents != [self.SKIP_OPTION]:
                agent_list = [agent.split(' - ')[0] for agent in selected_agents if agent != self.SKIP_OPTION]
                summary.append(f"- **Agents**: 已选择 {', '.join(agent_list)}")
        else:
            summary.append("- **Agents**: 未启用")

        # Skills
        if extensions.get('enable_skills') == 'yes':
            summary.append("- **Skills**: 已启用所有推荐的专业技能")
        elif extensions.get('enable_skills') == 'selective':
            selected_skills = extensions.get('selected_skills', [])
            if selected_skills and selected_skills != [self.SKIP_OPTION]:
                skill_list = [skill.split(' - ')[0] for skill in selected_skills if skill != self.SKIP_OPTION]
                summary.append(f"- **Skills**: 已选择 {', '.join(skill_list)}")
        else:
            summary.append("- **Skills**: 未启用")

        # Hooks
        if extensions.get('enable_hooks') == 'yes':
            summary.append("- **Hooks**: 已启用所有自动化钩子")
        elif extensions.get('enable_hooks') == 'cleanup-only':
            summary.append("- **Hooks**: 仅启用清理相关钩子")
            selected_hooks = extensions.get('hook_types', [])
            if selected_hooks and selected_hooks != [self.SKIP_OPTION]:
                hook_list = [hook.split(' - ')[0] for hook in selected_hooks if hook != self.SKIP_OPTION]
                summary.append(f"  已选择: {', '.join(hook_list)}")
        else:
            summary.append("- **Hooks**: 未启用")

        # 安装路径信息
        if any(extensions.get(key) not in ['no', None] for key in ['enable_agents', 'enable_skills', 'enable_hooks']):
            summary.append("")
            summary.append("**安装位置:**")
            summary.append("- Agents: ~/.claude/agents/")
            summary.append("- Skills: ~/.claude/skills/")
            summary.append("- Hooks: ~/.claude/hooks/")

        return "\n".join(summary) if summary else "未配置扩展功能"

    def _generate_additional_configs(self) -> str:
        """生成额外配置文件列表"""
        configs = [
            "- package.json - 项目依赖和脚本",
            "- tsconfig.json - TypeScript配置",
            "- .eslintrc.js - ESLint配置",
            "- .prettierrc - Prettier配置",
            "- .gitignore - Git忽略文件"
        ]

        deployment = self.config.deployment
        if deployment.get('ci_cd') not in ['none', self.SKIP_OPTION, None]:
            configs.append("- .github/workflows/ - GitHub Actions配置")

        configs.extend([
            "- README.md - 项目说明文档",
            "- CONTRIBUTING.md - 贡献指南"
        ])

        return "\n".join(configs)

    def save_config(self) -> None:
        """保存配置文件"""
        # 处理Claude扩展功能安装
        self._process_claude_extensions()

        # 生成CLAUDE.md
        claude_md = self.generate_claude_md()

        try:
            # 决定保存位置
            claude_md_path = self.project_path / 'CLAUDE.md'
            config_json_path = self.project_path / 'claude-config.json'

            with open(claude_md_path, 'w', encoding='utf-8') as f:
                f.write(claude_md)

            # 保存JSON配置（包含新的扩展配置）
            config_dict = {
                "project": self.config.project,
                "architecture": self.config.architecture,
                "frontend": self.config.frontend,
                "backend": self.config.backend,
                "database": self.config.database,
                "deployment": self.config.deployment,
                "development": self.config.development,
                "testing": self.config.testing,
                "security": self.config.security,
                "performance": self.config.performance,
                "claude_extensions": self.config.claude_extensions,
                "hooks": self.config.hooks
            }

            # 如果有项目分析结果，也保存进去
            if self.config.analysis:
                config_dict["analysis"] = {
                    "project_type": self.config.analysis.project_type,
                    "detected_languages": self.config.analysis.detected_languages,
                    "detected_frameworks": self.config.analysis.detected_frameworks,
                    "package_managers": self.config.analysis.package_managers,
                    "has_tests": self.config.analysis.has_tests,
                    "has_ci_cd": self.config.analysis.has_ci_cd
                }

            with open(config_json_path, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)

            print(f"\n{Colors.green('✅ 配置已保存')}")
            print(f"  CLAUDE.md: {claude_md_path}")
            print(f"  配置文件: {config_json_path}")

            # 显示安装的扩展功能总结
            extensions = self.config.claude_extensions
            if extensions:
                print(f"\n{Colors.cyan('Claude 扩展功能总结：')}")
                if extensions.get('enable_agents') != 'no':
                    agents_count = len(extensions.get('selected_agents', []))
                    print(f"  Agents: {agents_count} 个已安装")
                if extensions.get('enable_skills') != 'no':
                    skills_count = len(extensions.get('selected_skills', []))
                    print(f"  Skills: {skills_count} 个已安装")
                if extensions.get('enable_hooks') != 'no':
                    hooks_count = len(extensions.get('hook_types', []))
                    print(f"  Hooks: {hooks_count} 个已安装")

            print(f"\n{Colors.yellow('下一步：')}")
            if self.init_type == InitializationType.NEW_PROJECT:
                print("1. 检查生成的 CLAUDE.md 文件")
                print("2. 根据需要调整配置")
                print("3. 使用 Claude Code 根据 CLAUDE.md 初始化项目")
            else:
                print("1. 检查生成的 CLAUDE.md 文件")
                print("2. 根据分析结果调整现有项目配置")
                print("3. 使用 Claude Code 继续开发项目")
                print("4. 如果安装了 hooks，可能需要配置 git hooks")

        except Exception as e:
            print(f"{Colors.red(f'保存配置时出错: {e}')}")

    def run(self) -> None:
        """运行初始化器"""
        try:
            self.collect_requirements()
            self.save_config()
        except KeyboardInterrupt:
            print(f"\n{Colors.yellow('已取消初始化')}")
        except Exception as e:
            print(f"{Colors.red(f'错误: {e}')}")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Claude 项目初始化工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 claude_init.py                    # 在当前目录初始化
  python3 claude_init.py /path/to/project   # 在指定目录初始化
  python3 claude_init.py --version          # 显示版本信息
        """
    )

    parser.add_argument(
        'project_path',
        nargs='?',
        default='.',
        help='项目路径（默认为当前目录）'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Claude 项目初始化工具 v2.0.0'
    )

    args = parser.parse_args()

    try:
        initializer = ClaudeProjectInitializer(args.project_path)
        initializer.run()
    except FileNotFoundError:
        print(f"{Colors.red(f'错误: 路径 {args.project_path} 不存在')}")
        sys.exit(1)
    except PermissionError:
        print(f"{Colors.red(f'错误: 没有权限访问路径 {args.project_path}')}")
        sys.exit(1)


if __name__ == "__main__":
    main()