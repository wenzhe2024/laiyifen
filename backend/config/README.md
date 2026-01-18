# 配置说明

## API密钥配置

本项目使用 `config.yaml` 作为配置模板。为了安全起见，真实的API密钥不会提交到Git仓库。

### 配置步骤

1. 复制 `config.yaml` 创建本地配置文件（可选）：
   ```bash
   cp backend/config/config.yaml backend/config/config.local.yaml
   ```

2. 在 `config.yaml` 或 `config.local.yaml` 中填入你的真实API密钥：
   - OpenAI API Key
   - Tavily API Key
   - 其他需要的API密钥

3. `config.local.yaml` 已经在 `.gitignore` 中，不会被提交到仓库

### 注意事项

- **永远不要将真实的API密钥提交到Git仓库**
- 生产环境建议使用环境变量或密钥管理服务
- `config.yaml` 中应该只包含占位符，如 `"your-api-key-here"`
