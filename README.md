# Qwen3 TTS 本地 API

一个无第三方依赖的本地 HTTP 服务，用来调用阿里云百炼 / DashScope 的 `qwen3-tts-instruct-flash` 非实时语音合成接口。

## 图形控制台

启动网页控制台：

```bash
python3 manager.py
```

然后打开：

```text
http://127.0.0.1:7860
```

控制台可以配置 API Key、地域、端口、模型、音色、语言、指令、额外 JSON 参数，并启动或关闭后台 TTS 服务。通过控制台启动的 TTS 服务是独立进程，关闭浏览器页面不会影响已经启动的服务。音色选择已内置 Qwen-TTS 文档中的 48 个角色，并支持搜索和自定义 voice id。每个音色都带有支持模型信息，选择音色时会自动切换到兼容模型，例如只支持 `qwen3-tts-flash` 的音色不会继续使用 `qwen3-tts-instruct-flash`。

页面会显示本次和累计的费用、用量信息。默认按阿里云百炼价格页中 `qwen3-tts-instruct-flash` 中国内地价格 `0.8 元/万字符` 估算；计费规则为按输入文本字符数计费，输出不计费。价格输入框可以手动修改，以便跟随官方价格变化或使用其他部署范围。

DashScope 单次文本长度上限为 600 个计费字符。服务会自动把长文本切成多段逐段合成，并在返回音频时合并为一个音频文件；页面会显示预估分段数。

阿里云余额需要登录费用与成本控制台查看。控制台页面提供了余额页入口，并支持手动填写可用额度，用于本地显示预估剩余额度。阿里云官方路径是：费用与成本控制台 > 账户 > 资金账户。

可选环境变量：

```bash
export MANAGER_HOST="127.0.0.1"
export MANAGER_PORT="7860"
```

## 命令行启动 TTS 服务

```bash
export DASHSCOPE_API_KEY="sk-你的百炼APIKey"
python3 server.py
```

默认地址：

```text
http://127.0.0.1:8000
```

可选环境变量：

```bash
export HOST="127.0.0.1"
export PORT="8000"
export DASHSCOPE_REGION="cn"      # cn 使用北京地域，intl/sg 使用新加坡地域
export DASHSCOPE_BASE_URL=""      # 自定义 DashScope base url 时使用
```

## 接口

### 健康检查

```bash
curl http://127.0.0.1:8000/health
```

### 查看内置示例音色

```bash
curl http://127.0.0.1:8000/v1/voices
```

### 生成音频 URL

```bash
curl -X POST http://127.0.0.1:8000/v1/tts \
  -H "Content-Type: application/json" \
  -d '{
    "text": "欢迎使用本地语音合成服务。",
    "voice": "Cherry",
    "language_type": "Chinese",
    "instructions": "语速自然，语气亲切。",
    "optimize_instructions": true
  }'
```

返回值会保留 DashScope 原始 JSON，其中 `output.audio.url` 是生成的音频地址，有效期通常为 24 小时。

### 直接返回音频文件

```bash
curl -X POST http://127.0.0.1:8000/v1/tts/audio \
  -H "Content-Type: application/json" \
  -o output.wav \
  -d '{
    "text": "这段话会直接保存成音频文件。",
    "voice": "Cherry",
    "language_type": "Chinese",
    "instructions": "清晰、自然、有一点温暖。",
    "optimize_instructions": true
  }'
```

### 返回 base64 音频

```bash
curl -X POST http://127.0.0.1:8000/v1/tts \
  -H "Content-Type: application/json" \
  -d '{
    "text": "返回结果里会包含 audio_base64。",
    "voice": "Cherry",
    "language_type": "Chinese",
    "download": true
  }'
```

## 请求参数

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `text` | string | 必填 | 要合成的文本 |
| `voice` | string | `Cherry` | 音色 |
| `model` | string | `qwen3-tts-instruct-flash` | 模型名 |
| `language_type` | string | `Auto` | 可选 `Chinese`、`English`、`Japanese` 等 |
| `instructions` | string | 无 | 指令控制，例如语速、情绪、风格 |
| `optimize_instructions` | boolean | `false` | 是否让模型优化指令 |
| `download` | boolean | `false` | 是否下载音频并以 base64 放入 JSON |
| `audio_format` | string | `url` | 设置为 `base64` 时等同于 `download=true` |
| `region` | string | `cn` | `cn` 走北京地域，`intl` / `sg` 走新加坡地域 |
| `base_url` | string | 无 | 覆盖 DashScope API 地址 |
| `extra_input` | object | 无 | 透传到 DashScope 的 `input` 中 |
| `extra_payload` | object | 无 | 透传到 DashScope 请求体顶层 |

API Key 可以通过环境变量 `DASHSCOPE_API_KEY` 提供，也可以在请求头里传：

```bash
Authorization: Bearer sk-xxx
```

或：

```bash
X-DashScope-API-Key: sk-xxx
```

## 文档依据

阿里云文档中的 Qwen-TTS API 使用：

```text
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

`qwen3-tts-instruct-flash` 支持 `instructions` 和 `optimize_instructions`，本服务按该接口格式封装。
