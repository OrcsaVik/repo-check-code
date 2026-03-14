# 学习笔记 - TeX to PDF 服务

## 技术选型决策
- **后端框架**: Flask - 简洁成熟，生态系统丰富
- **前端**: 原生 HTML/CSS/JS - 轻量快速
- **LaTeX 引擎**: XeLaTeX - 支持 Unicode 和现代字体

## 架构设计原则
- 极简主义，避免过度工程
- 前后端分离但独立部署
- 安全性优先
- 单一职责原则

## 项目结构
```
tex2pdf-service/
├── app.py                    # Flask 应用入口
├── config.py                 # 配置文件
├── requirements.txt          # Python 依赖
├── services/
│   └── tex_converter.py      # XeLaTeX 转换服务
├── utils/
│   ├── file_handler.py       # 文件处理工具
│   └── logger.py             # 日志配置
├── routes/
│   ├── api.py                # API 路由
│   └── pages.py              # 页面路由
├── templates/
│   ├── index.html            # 首页模板
│   └── result.html           # 结果页模板
└── static/
    ├── css/style.css         # 样式文件
    └── js/main.js            # 前端脚本
```
