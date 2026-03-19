# AI 测试用例生成平台 (AI TestHub)

这是一个基于 FastAPI 和 OpenAI 的自动化测试用例生成平台。用户上传需求文档，AI 自动提取需求并生成结构化的测试用例。

## 核心功能
- **项目管理**：支持多项目并行管理。
- **文档解析**：支持 PDF 和 Word (.docx) 格式文档上传与解析。
- **AI 异步生成**：基于 OpenAI 生成测试用例，支持功能、边界、异常、混合等多种测试类型。
- **用例管理**：支持在线编辑、删除和分页展示。
- **数据导出**：支持一键导出所有用例到 Excel。

## 技术栈
- **后端**: FastAPI (Python 3.10)
- **数据库**: MySQL 5.7+
- **ORM**: SQLAlchemy
- **AI**: OpenAI API
- **文档处理**: pdfplumber, python-docx
- **前端**: 原生 HTML/JS + Remix Icon

## 快速开始

### 1. 环境配置
复制 `.env.example` 为 `.env` 并配置你的环境变量：
```bash
cp .env.example .env
```
主要配置项：
- `OPENAI_API_KEY`: 你的 OpenAI API 密钥（如果不配置，系统将使用 Mock 数据）。
- `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`: 数据库连接配置。

### 2. 使用 Docker 启动 (推荐)
```bash
docker compose up -d
```
系统将自动启动 MySQL 5.7 和后端服务。

### 3. 本地手动启动
1. **创建并激活虚拟环境 (推荐使用 Python 3.14)**：
   ```powershell
   # 创建虚拟环境
   py -3.14 -m venv venv
   
   # 激活虚拟环境 (Windows)
   .\venv\Scripts\activate
   ```
2. **安装依赖**：
   ```powershell
   pip install -r requirements.txt
   ```
3. **初始化数据库**：
   ```powershell
   python init_db.py
   ```
4. **启动应用**：
   ```powershell
   uvicorn app.main:app --reload
   ```

访问地址：[http://localhost:8000](http://localhost:8000)

## 项目结构
- `app/api`: API 路由处理
- `app/core`: 核心配置与数据库连接
- `app/models`: 数据库模型
- `app/services`: 业务逻辑（解析、AI、导出）
- `app/static`: 前端静态文件
- `uploads`: 文档上传目录
- `exports`: Excel 导出目录
