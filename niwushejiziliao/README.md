# AI 模拟面试系统 Mock‑Mate

> 
> 基于大模型的 AI 模拟面试 + 职业岗位匹配测评工具，支持全真模拟面试、专项薄弱点训练、简历导入职业测评，自动生成可视化 HTML 面试报告与错题本。

## ✨ 功能特性

1. **全真模拟面试模式**
   - 8 大面试环节完整流程：自我介绍、自我认知、STAR 经历深挖、岗位行业认知、专业实操、职业规划、压力思辨、候选人反问。
   - 自动抽题、AI 面试官实时追问，支持最多 5 轮单题追问。
2. **专项训练模式**
   - 选择指定面试环节，自定义训练题量，单点突破薄弱面试题型。
3. **职业探索测评模式**
   - 两种使用方式：对话交互采集个人信息 / 上传 docx 简历直接解析。
   - LLM 输出能力标签、个人画像分析、TOP‑3 岗位匹配结果，附带匹配分析、差距、落地提升建议。
4. **自动评估打分**
   - 本地语义模型做相似度辅助打分，大模型综合主观评判，输出每题得分、点评、缺陷、改进建议。
5. **错题本**
   - 可自定义分数阈值，低于阈值自动录入错题集，HTML 报告中可查看历史错题。
6. **可视化 HTML 报告**
   - 内置 Jinja2 模板，自动生成带 ECharts 图表的网页报告：单题得分、雷达五维能力、得分环形图、答题趋势曲线；综合点评、逐题复盘、错题集。
7. **GUI 图形界面**
   - 使用 Flet 实现桌面 GUI，无需命令行操作，可视化完成全部流程，支持简历上传。

## 📁 项目目录结构

```
project_root
├─ src
│  ├─ interview
│  │  ├─ career_controller.py      # 职业测评控制器
│  │  ├─ controller.py             # 模拟面试控制器
│  │  ├─ evaluator.py              # 面试打分评估模块
│  │  ├─ question.py               # 题库读取、抽题、面试官问答逻辑
│  │  ├─ report.py                 # HTML报告生成
│  │  ├─ selection.py               # 岗位三级选择（方向‑赛道‑岗位）
│  │  ├─ session.py                # 控制台版本面试会话管理
│  │  └─ docx_reader.py            # docx简历文本读取
│  ├─ utils
│  │  ├─ api_request.py            # LLM接口底层请求封装，自定义异常
│  │  └─ file_io.py                # json读写工具函数
│  ├─ llm.py                       # 大模型调用，文本生成 + JSON结构化输出
│  └─ base.py                      # yaml配置单例加载
├─ files
│  ├─ categories.json               # 岗位三级分类配置
│  ├─ questions/questions.json     # 面试题库
│  ├─ templates/report.html         # HTML报告jinja2模板
│  ├─ reports/                      # 输出HTML报告存放目录
│  └─ sessions.json                 # 面试会话记录
├─ model                            # sentence‑transformers本地语义模型（可选）
├─ assets                           # flet界面静态资源图片
├─ app.py                           # Flet GUI主程序入口
├─ pipe.py                          # 控制台交互入口脚本
├─ config.yaml                      # LLM模型API配置文件
└─ requirements.txt                 # 依赖清单
```

## ⚙️ 环境配置

### 1. 安装依赖

创建虚拟环境后执行

```
pip install -r requirements.txt
```

requirements.txt 参考内容：

```
flet
pyyaml
requests
docx2txt
jinja2
sentence-transformers
```

### 2. 修改 config.yaml 大模型配置

> 
> 当前默认使用火山方舟 responses 接口，也支持 OpenAI 兼容接口。

```
#LLM大语言模型配置
llm:
  api_key: "你的api‑key"
  api_url: "https://ark.cn-beijing.volces.com/api/v3/responses"
  model_name: "doubao-seed-2-0-lite-260428"
  temperature: 0.0
  max_tokens: 1024
#文件保存路径
path:
 files_path: "./files"
```

### 3. 准备数据文件

1. files/categories.json：岗位三级分类数据；
2. files/questions/questions.json：面试题库，格式：{大方向:{赛道:{岗位:[题目文本]}}}，题目支持 \n 答案：xxx 格式分割题目与参考答案；
3. 【可选】model 文件夹放入 sentence‑transformers 本地语义模型；缺失则自动回退简单文本字面相似度算法。

## 🚀 运行方式

### 方式一：GUI 图形界面（推荐）

```
python app.py
```

> 
> 弹出桌面窗口，支持：全真模拟 / 专项训练 / 职业探索（支持上传 docx 简历），全部可视化操作。

### 方式二：控制台命令行模式

```
python pipe.py
```

> 
> 控制台交互式选岗，执行模拟面试，评估完成后打印文本报告。

## 📝 使用流程

### 模式 1：全真模拟面试

1. 启动程序 → 选择【全真模拟】
2. 三级选岗：大方向 → 二级赛道 → 具体岗位
3. 开始面试，AI 自动按 8 大环节抽取题目
4. 输入回答，AI 可以进行多轮追问；达到最大追问轮数自动跳转下一题
5. 面试结束自动执行评估，生成 HTML 报告，自动打开网页。

### 模式 2：专项训练

1. 启动程序 → 选择【专项训练】
2. 三级选岗，选择要训练的面试环节、设置题目数量
3. 仅针对该环节抽取题目训练，结束生成报告。

### 模式 3：职业探索测评

> 
> 两种输入途径

- A：对话模式：不上传简历，AI 通过多轮对话收集你的专业背景、项目经历、职业偏好，信息收集完成输出测评报告。
- B：简历导入：上传.docx 简历，系统直接解析简历，跳过对话，直接生成岗位匹配报告。

## 📊 输出产物说明

1. files/sessions.json：面试会话原始对话记录；
2. files/evaluation_report.json：结构化评估原始数据；
3. files/reports/report_xxxxxx.html：可视化网页报告，包含：
   - 数据看板：单题得分条形图、雷达五维能力、得分率环形图、答题趋势折线图
   - 综合点评：HR 总体评价、主要缺陷、提升建议
   - 逐题复盘：每道题的点评、不足、改进建议
   - 错题本：低于阈值的历史错题集合。

## 🧩 核心模块说明

1. llm.py：封装两种能力：普通文本生成；强约束 JSON 结构化输出，自动清洗 markdown 代码块、截取 {}，处理 json 解析异常。兼容火山 Ark responses 接口与 OpenAI messages 接口。
2. controller.py：模拟面试会话控制器，管理题目索引、对话历史、记录每轮交互 action（clarify/follow_up/next_question/forced_next）。
3. career_controller.py：职业测评控制器，支持对话采集信息 /load_resume 加载简历文本，调用 LLM 生成岗位匹配 JSON 报告。
4. evaluator.py：评估模块，读取会话历史；本地语义模型计算参考答案相似度作为客观参考，交由 LLM 综合打分；错题本入库；生成总体评估 JSON。
5. report.py：jinja2 渲染 html 模板，输出网页报告，自动调用浏览器打开。
6. app.py：Flet GUI，封装全部业务逻辑界面，聊天 UI、简历 FilePicker 上传、职业报告渲染页面。