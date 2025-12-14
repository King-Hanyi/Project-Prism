# 💎 Project Prism | 棱镜计划

> **Dark Mode Enterprise Edition · 全链路自适应教研引擎**
> *AI-Powered Adaptive Pedagogy Matrix /// V2.0*

## 🚀 核心功能 (Core Features)

* **⚡ 全链路生成**：输入知识点，一键生成教案、思维导图、随堂测验。
* **🧠 智能闭环 (Level 2 Agent)**：内置 **"Generator-Critic-Refiner"** 循环架构，AI 裁判自动打分，低分教案自动回炉重造。
* **🌌 赛博 UI**：沉浸式暗黑风格，包含量子光环加载动画。
* **📊 双重导图渲染**：
    * **交互版**：基于 JS 渲染，支持缩放拖拽。
    * **静态版**：基于 Mermaid.ink 云端渲染，**100% 可见**，彻底解决白屏问题。

## 🛠️ 技术栈 (Tech Stack)

* **Frontend**: Streamlit (Python) + Custom HTML Components
* **Backend**: Dify (LLM Workflow Orchestration)
* **Visual**: Mermaid.js / Mermaid.ink

## 💻 如何运行 (Quick Start)

1.  **克隆仓库**
    ```bash
    git clone [https://github.com/King-Hanyi/Project-Prism.git](https://github.com/King-Hanyi/Project-Prism.git)
    cd Project-Prism
    ```

2.  **安装依赖**
    ```bash
    pip install -r requirements.txt
    ```

3.  **配置密钥 (重要)**
    本项目出于安全考虑未上传 API Key。请在根目录新建 `.streamlit/secrets.toml` 文件，并填入：
    ```toml
    DIFY_API_KEY = "你的_Dify_App_Key"
    ```

4.  **启动引擎**
    ```bash
    streamlit run main.py
    ```

## 📂 Dify 工作流
核心逻辑位于 `dsl/` 文件夹中。请将 `.yml` 文件导入 Dify 即可复现完整后端逻辑。

---
*Created by King-Hanyi*