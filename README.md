# Claude 项目初始化工具 v2.0.0

一个增强版的Claude项目初始化工具，支持新项目创建和现有项目分析，并可以安装Claude扩展功能（Agents、Skills、Hooks）。

## 🚀 新功能亮点

### 1. 智能项目检测
- **自动识别**：区分新项目初始化和现有项目分析
- **项目分析**：自动检测现有项目的技术栈、框架和配置
- **智能推荐**：基于项目分析结果提供针对性建议

### 2. Claude 扩展功能集成
- **🤖 Agents**：专业化AI助手，来源于 [aitmpl.com](https://www.aitmpl.com/agents)
- **🔧 Skills**：专业技能扩展，参考 [anthropics/skills](https://github.com/anthropics/skills)
- **🪝 Hooks**：自动化脚本，包含清理回收功能

### 3. 增强的配置生成
- **完整的CLAUDE.md**：包含项目分析结果和扩展功能配置
- **结构化配置**：支持JSON格式的配置导出
- **路径管理**：支持指定项目目录进行初始化

## 📦 安装与使用

### 基本使用
```bash
# 在当前目录初始化
python3 claude_init.py

# 在指定目录初始化
python3 claude_init.py /path/to/your/project

# 查看版本信息
python3 claude_init.py --version

# 查看帮助
python3 claude_init.py --help
```

### 测试功能
```bash
# 运行功能测试
python3 test_enhanced_init.py

# 运行演示脚本
python3 demo_claude_init.py
```

## 🔍 项目分析功能

工具会自动检测并分析现有项目：

- **语言检测**：JavaScript、TypeScript、Python、Go、Rust、Java等
- **框架识别**：React、Vue、Angular、FastAPI、Django、Spring Boot等
- **构建工具**：Vite、Webpack、Turbopack等
- **包管理器**：npm、yarn、pnpm、pip、cargo等
- **测试框架**：Jest、Pytest、Go test等
- **CI/CD**：GitHub Actions、GitLab CI、Jenkins等

## 🤖 Claude Agents

从 [aitmpl.com](https://www.aitmpl.com/agents) 提供的专业化AI助手：

| Agent | 描述 | 适用场景 |
|-------|------|----------|
| `frontend-developer` | 前端开发专家 | React、Vue、Angular开发 |
| `backend-architect` | 后端架构师 | API设计、系统架构 |
| `code-reviewer` | 代码审查专家 | 代码质量、最佳实践 |
| `test-engineer` | 测试工程师 | 自动化测试、质量保证 |
| `security-auditor` | 安全审计专家 | 安全漏洞检查 |
| `ui-ux-designer` | UI/UX设计师 | 界面设计、用户体验 |
| `database-architect` | 数据库架构师 | 数据库设计、优化 |

**安装位置**：`~/.claude/agents/`

## 🔧 Claude Skills

基于 [anthropics/skills](https://github.com/anthropics/skills) 的专业技能：

| Skill | 描述 | 功能 |
|-------|------|------|
| `pdf` | PDF文档处理 | 生成、编辑PDF文档 |
| `xlsx` | Excel文件处理 | 处理Excel文件 |
| `web-artifacts-builder` | Web组件构建 | 创建Web组件和页面 |
| `frontend-design` | 前端设计工具 | UI/UX设计辅助 |
| `canvas-design` | 视觉设计工具 | 图形设计、视觉创作 |
| `algorithmic-art` | 算法艺术生成 | 生成式艺术创作 |

**安装位置**：`~/.claude/skills/`

## 🪝 Claude Hooks

自动化脚本，在特定事件时执行：

### 可用的Hook类型

1. **post-conversation** - 对话后清理
   - 清理临时测试文件（`*.test.tmp`，`test_*.md`）
   - 清理临时markdown文件（`temp_*.md`，`claude_temp_*.md`）
   - 清理构建临时文件和日志

2. **pre-commit** - 提交前检查
   - 运行Prettier格式化检查
   - 运行ESLint代码检查
   - 确保代码质量

3. **post-build** - 构建后处理
   - 清理构建缓存
   - 优化输出文件

4. **error-handler** - 错误处理
   - 记录错误日志
   - 发送错误通知

**安装位置**：`~/.claude/hooks/`

### Hook配置示例

```bash
# 手动运行清理hook
~/.claude/hooks/post-conversation.sh

# 配置git pre-commit hook
ln -s ~/.claude/hooks/pre-commit.sh .git/hooks/pre-commit
```

## 📋 初始化流程

### 新项目初始化
1. 检测到空目录或无项目文件
2. 显示"初始化新项目"
3. 通过问答收集项目需求
4. 选择Claude扩展功能
5. 生成CLAUDE.md和配置文件
6. 安装选中的扩展功能

### 现有项目分析
1. 检测到现有项目文件
2. 显示"检测到现有项目，正在分析..."
3. 自动分析项目结构和技术栈
4. 显示分析结果
5. 基于分析结果调整问答流程
6. 选择Claude扩展功能
7. 生成带有分析结果的CLAUDE.md
8. 安装选中的扩展功能

## 📁 生成的文件

- **CLAUDE.md** - 主要的项目配置文档
- **claude-config.json** - 结构化配置数据
- **~/.claude/agents/** - 安装的Agents
- **~/.claude/skills/** - 安装的Skills
- **~/.claude/hooks/** - 安装的Hooks

## 🔧 配置项说明

### 项目基础信息
- 项目名称、描述、类型、规模

### 技术栈配置
- 前端：框架、TypeScript、构建工具、样式方案、状态管理、路由、UI库
- 后端：语言、框架、API风格
- 数据库：主数据库、ORM、缓存策略

### 开发配置
- 包管理器、代码质量工具、Git策略
- 测试：策略、工具、覆盖率
- 安全：认证、授权、安全措施
- 性能：优化策略、Bundle分析

### Claude扩展配置
- Agents：启用状态、选中的agents
- Skills：启用状态、选中的skills
- Hooks：启用状态、选中的hook类型

## 🎯 使用场景

### 1. 新项目快速启动
```bash
# 创建新项目目录
mkdir my-new-project
cd my-new-project

# 运行初始化工具
python3 /path/to/claude_init.py

# 按照提示选择技术栈和扩展功能
# 自动生成CLAUDE.md和相关配置
```

### 2. 现有项目配置生成
```bash
# 进入现有项目目录
cd existing-project

# 运行分析和配置工具
python3 /path/to/claude_init.py

# 工具会自动分析项目并生成配置
# 可选择安装适合的扩展功能
```

### 3. 批量项目处理
```bash
# 对多个项目进行配置
for project in project1 project2 project3; do
    python3 claude_init.py "$project"
done
```

## 🔍 故障排除

### 常见问题

1. **权限错误**
   ```bash
   # 确保有写入权限
   chmod +w .
   ```

2. **路径不存在**
   ```bash
   # 检查项目路径是否正确
   ls -la /path/to/project
   ```

3. **扩展功能安装失败**
   ```bash
   # 检查~/.claude目录权限
   mkdir -p ~/.claude/{agents,skills,hooks}
   chmod -R 755 ~/.claude
   ```

## 📊 版本历史

### v2.0.0 (当前版本)
- ✨ 新增：智能项目检测和分析
- ✨ 新增：Claude扩展功能集成（Agents、Skills、Hooks）
- ✨ 新增：清理回收hooks功能
- 🔧 改进：支持指定项目目录
- 🔧 改进：增强的CLAUDE.md生成
- 📚 完善：详细的文档和示例

### v1.0.0
- 🎉 初始版本：基础项目配置生成

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个工具！

1. Fork此仓库
2. 创建功能分支：`git checkout -b feature/new-feature`
3. 提交更改：`git commit -am 'Add new feature'`
4. 推送分支：`git push origin feature/new-feature`
5. 创建Pull Request

## 📄 许可证

MIT License - 详见LICENSE文件

## 🙏 致谢

- [Anthropic Claude](https://claude.ai) - AI助手技术支持
- [aitmpl.com](https://www.aitmpl.com/agents) - Agents模板来源
- [anthropics/skills](https://github.com/anthropics/skills) - Skills参考实现