# 劳动合同审查后端服务

一个基于 Flask 的后端服务，用于审查 PDF 格式的劳动合同，识别缺失的关键条款并提供修改建议。

## 功能特性

- 📄 **PDF 文本提取**: 使用 pdfplumber 从 PDF 文件中提取文本内容
- 🔍 **关键词匹配**: 基于预设关键词快速识别缺失条款
- 🤖 **LLM 增强审查**: 调用本地大语言模型（如 Llama-3-8B）进行智能审查
- 📋 **关键条款检查**: 覆盖 10 类劳动合同必备条款
- ⚡ **快速响应**: 支持纯关键词模式，无需 LLM 也能工作

## 关键条款清单

| 条款名称 | 说明 |
|---------|------|
| 竞业限制 | 限制员工离职后从事竞争业务 |
| 薪酬结构 | 工资构成、发放标准和时间 |
| 工作时间与休息休假 | 工时制度、休假、加班待遇 |
| 社会保险 | 五险一金等社保缴纳 |
| 劳动保护与工作条件 | 劳动安全卫生条件 |
| 合同期限 | 合同期限和试用期约定 |
| 工作内容与工作地点 | 岗位、职责、工作地点 |
| 劳动合同解除与终止 | 解除和终止的条件程序 |
| 保密条款 | 商业秘密保密义务 |
| 违约责任 | 违约应承担的责任 |

## 环境要求

- Python 3.8+
- 本地 LLM 服务（如 Ollama 运行 Llama-3-8B）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

主要配置项：
- `LLM_API_BASE_URL`: LLM API 地址（默认 Ollama 地址）
- `LLM_MODEL`: 模型名称（默认 `llama3:8b`）
- `MAX_FILE_SIZE`: 最大文件大小（默认 10MB）

### 3. 启动服务

Windows:
```bash
run.bat
```

Linux/Mac:
```bash
chmod +x run.sh
./run.sh
```

或直接运行：
```bash
python app.py
```

服务将在 `http://localhost:5000` 启动。

## API 接口

### 1. 健康检查

```http
GET /api/health
```

响应示例：
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00",
  "service": "contract-review-service"
}
```

### 2. 获取关键条款列表

```http
GET /api/clauses
```

### 3. 审查劳动合同

```http
POST /api/review
Content-Type: multipart/form-data
```

请求参数：
- `file`: PDF 格式的劳动合同文件（必需）
- `use_llm`: 是否使用 LLM 增强审查（可选，默认 `true`）

响应示例：
```json
{
  "success": true,
  "filename": "contract.pdf",
  "text_length": 2500,
  "review_result": {
    "total_clauses_checked": 10,
    "missing_clauses_count": 3,
    "missing_clauses": [
      {
        "clause_name": "竞业限制",
        "description": "限制员工在离职后一定期限内不得从事与原单位竞争的业务",
        "suggestion": "建议添加竞业限制条款，明确限制范围、期限和经济补偿...",
        "importance": "high",
        "detection_method": "keyword"
      }
    ],
    "review_method": "llm_enhanced"
  },
  "timestamp": "2024-01-01T12:00:00"
}
```

## 使用 Ollama 部署本地 LLM

1. 安装 Ollama: https://ollama.ai/

2. 下载 Llama 3 模型：
```bash
ollama pull llama3:8b
```

3. 启动 Ollama 服务（默认端口 11434）：
```bash
ollama serve
```

## 测试

运行测试脚本：
```bash
python test_api.py
```

使用 curl 测试：
```bash
# 健康检查
curl http://localhost:5000/api/health

# 审查合同（纯关键词模式）
curl -X POST -F "file=@contract.pdf" -F "use_llm=false" http://localhost:5000/api/review

# 审查合同（LLM 增强模式）
curl -X POST -F "file=@contract.pdf" http://localhost:5000/api/review
```

## 项目结构

```
W28/
├── app.py                 # Flask 主应用
├── config.py              # 配置管理
├── requirements.txt       # Python 依赖
├── .env.example          # 环境变量示例
├── run.bat               # Windows 启动脚本
├── run.sh                # Linux/Mac 启动脚本
├── test_api.py           # API 测试脚本
├── README.md             # 项目文档
└── src/
    ├── __init__.py       # 模块初始化
    ├── pdf_extractor.py  # PDF 文本提取
    ├── llm_client.py     # LLM API 客户端
    └── contract_reviewer.py  # 合同审查逻辑
```

## 注意事项

1. **LLM 服务**: 确保本地 LLM 服务正常运行，否则请设置 `use_llm=false` 使用纯关键词模式
2. **PDF 格式**: 仅支持包含可提取文本的 PDF，扫描件需要先进行 OCR
3. **文件大小**: 默认最大支持 10MB，可通过配置修改
4. **审查结果**: LLM 审查结果仅供参考，重要合同建议咨询专业律师

## 错误码

| 错误码 | 说明 |
|-------|------|
| NO_FILE | 未上传文件 |
| EMPTY_FILENAME | 文件名为空 |
| UNSUPPORTED_FORMAT | 不支持的文件格式 |
| TEXT_EXTRACTION_FAILED | 无法从 PDF 提取文本 |
| FILE_TOO_LARGE | 文件过大 |
| INTERNAL_ERROR | 服务器内部错误 |
| MISSING_FULL_TEXT | 缺少完整文档文本 |
| MISSING_HIGHLIGHT | 缺少高亮文本 |
| MISSING_QUESTION | 缺少问题 |
| HIGHLIGHT_NOT_FOUND | 无法定位高亮文本 |
| NO_ANSWER | 模型未能生成回答 |
