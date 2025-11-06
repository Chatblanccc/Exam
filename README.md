# 小学考试数据分析系统

## 项目概览

该系统用于管理与分析小学语文、数学、英语三科的考试数据，支持Excel导入、自动计算年级平均分（去除第一名和最后两名）与班级一分四率，并提供前端可视化界面以及模板下载能力。

## 技术栈

- 后端：FastAPI、SQLAlchemy、PostgreSQL、openpyxl
- 前端：React、Vite、TypeScript、TailwindCSS、shadcn/ui、Ant Design 5
- 容器化：Docker、docker-compose

## 快速开始

### 1. 准备环境

1. 安装 Python 3.11、Node.js 20、Docker。
2. 复制 `config/env.example` 为 `.env`（可根据需要放置在根目录或容器环境变量中）。如未设置，后端默认使用本地 SQLite 数据库 `sqlite:///./exam_analytics.db`。

### 2. 本地运行（不使用Docker）

#### 后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

默认会连接 `sqlite:///./exam_analytics.db`，若需使用 PostgreSQL，请通过环境变量 `APP_DATABASE_URL` 指定连接串，例如 `postgresql+psycopg://user:password@localhost:5432/exam_analytics`。

#### 前端

```powershell
cd frontend
npm install
npm run dev
```

前端默认通过 `/api` 代理访问后端。

### 3. Docker 一键启动

```powershell
docker compose --env-file config/env.example up --build
```

- 后端服务：`http://localhost:8000`
- 前端应用：`http://localhost:5173`
- 健康检查：`http://localhost:8000/health`

## 主要功能

- Excel导入：上传符合模板的 `.xlsx` 文件（列顺序：年级、班级、姓名、语文、数学、英语、总分），系统自动解析年级、班级、学生单科成绩。
- 年级分析：
  - 去极平均：剔除每个科目最高1名与最低2名后的平均分。
  - 原始平均：全量数据的平均分。
- 班级一分四率：高分率(≥95)、优秀率(≥86)、及格率(≥60)、低分率(≤40)，并按年级+科目进行排名。
- 模板下载：后端提供 `backend/app/templates/exam_template.xlsx`，前端一键下载。

## 目录结构

```
backend/         FastAPI 服务代码
  app/
    routers/     API 路由
    services/    业务逻辑（分析、导入）
    templates/   Excel模板
frontend/        React 前端
config/env.example 示例环境变量文件
docker-compose.yml  开发环境容器编排
```

## 测试

后端分析逻辑包含 Pytest 单元测试：

```powershell
$env:PYTHONPATH="D:\chengjifenxi"
python -m pytest backend/tests
```

## 后续计划

- 集成 PaddleOCR，实现扫描试卷自动识别。
- 增加权限与用户管理。
- 丰富统计图表（趋势、对比分析）。

