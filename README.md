# 决策记录追踪系统

系统性地记录、追踪和复盘重要决策过程，提升决策质量和组织智慧。

## 项目简介

每个重要决策都值得被记录和复盘。本系统提供了一个结构化的决策记录框架，帮助团队或个人追踪决策的全过程——从问题识别、选项分析到最终决策和结果复盘。通过积累决策历史数据，建立组织级的决策知识库。

## 核心功能

- **决策录入**：结构化录入决策信息（背景、选项、决策者）
- **决策追踪**：跟踪决策执行进度和结果
- **决策复盘**：回顾决策过程，评估决策质量
- **统计分析**：分析决策模式、成功率、决策周期
- **Web界面**：提供友好的操作界面

## 技术架构

```
决策记录追踪系统/
├── src/
│   ├── app.py           # Flask Web应用
│   └── models/
│       └── db.py        # 数据库架构（SQLite）
├── templates/
│   ├── create.html      # 决策录入页面
│   ├── list.html        # 决策列表页面
│   ├── detail.html      # 决策详情页面
│   └── review.html      # 决策复盘页面
├── requirements.txt
└── README.md
```

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 初始化数据库

```bash
python src/models/db.py
```

### 启动服务

```bash
python src/app.py
```

访问 `http://localhost:5000`

## 数据模型

```
Decision
├── id: 主键
├── title: 决策标题
├── context: 决策背景
├── options: 选项列表(JSON)
├── chosen_option: 选择方案
├── decision_maker: 决策者
├── expected_outcome: 预期结果
├── status: 状态(pending/in_progress/completed/abandoned)
├── actual_outcome: 实际结果
├── review_notes: 复盘笔记
├── quality_score: 决策质量评分
├── created_at: 创建时间
├── decided_at: 决策时间
└── reviewed_at: 复盘时间
```

## 应用场景

- **项目管理**：记录关键决策及其影响
- **团队协作**：确保决策过程透明可追溯
- **个人复盘**：分析自身决策模式
- **组织学习**：建立决策知识库，减少重复错误

## 许可证

MIT License