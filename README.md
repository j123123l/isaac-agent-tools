# isaac-agent-tools

給 Claude 用的 NVIDIA 官方工具市集。skills 內容直接從官方 repo 下載，這裡只記錄要用哪個版本，每天自動換成最新版。

| 外掛 | 內容 | 上游 |
|---|---|---|
| `isaac-sim` | Isaac Sim skills | [isaac-sim/IsaacSim `develop`](https://github.com/isaac-sim/IsaacSim/tree/develop/skills) |
| `isaac-lab` | Isaac Lab skills | [isaac-sim/IsaacLab `main`](https://github.com/isaac-sim/IsaacLab/tree/main/skills) |
| `omniverse-mcp` | 4 個 MCP：Isaac Sim、USD Code、Kit、OmniUI | [NVIDIA-Omniverse/kit-usd-agents](https://github.com/NVIDIA-Omniverse/kit-usd-agents) |

## 安裝

把下面內容併入 `~/.claude/settings.json`（Windows 是 `%USERPROFILE%\.claude\settings.json`），再開新對話：

```json
{
  "extraKnownMarketplaces": {
    "isaac-agent-tools": {
      "source": { "source": "github", "repo": "j123123l/isaac-agent-tools" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "isaac-sim@isaac-agent-tools": true,
    "isaac-lab@isaac-agent-tools": true,
    "omniverse-mcp@isaac-agent-tools": true
  }
}
```

`autoUpdate` 一定要寫，第三方市集預設不會自動更新。不需要 MCP 的人拿掉 `omniverse-mcp` 那行即可。

雲端對話（Claude Code on the web）不讀上面這個檔案，要到 <https://claude.ai/customize/plugins> 加入。

## MCP server

`omniverse-mcp` 只是連線設定，server 要有人跑（NVIDIA 沒有提供公開網址）。只需要 Docker，不需要 API key：

```
docker compose -f mcp/compose.yaml up -d
```

同一個指令再跑一次就會換成最新映像。

- Isaac Sim 的資料版本預設 6.2，可用環境變數 `MCP_ISAACSIM_VERSION` 改成 `6.0` 或 `6.1`，請和你安裝的版本一致。
- 預設連 `http://localhost`。若由一台機器供大家共用：該機器設 `MCP_BIND` 為內網 IP 後啟動，其他人設環境變數 `OMNIVERSE_MCP_BASE=http://<該機器 IP>`。
- server 沒有登入機制，連得到的人都能用，不要直接放上公網。
- 目前只有關鍵字檢索。上游索引綁定的 NVIDIA 雲端向量模型已在 2026-11-23 停用，上游還沒修（[issue 10](https://github.com/NVIDIA-Omniverse/kit-usd-agents/issues/10)）。修好後拿掉 `mcp/compose.yaml` 的 `OVAI_FUSION: lexical_only`，並補上 `NVIDIA_API_KEY`。

## 自動更新怎麼運作

- `update-skills`：每天比對上游，skills 有變才更新版本。上游目錄結構改掉時會失敗並保留舊版。
- `build-mcp`：每天檢查上游，有新 commit 才重建映像，確認啟動正常才發布。
- 使用者端：Claude Code 開啟對話後會在背景更新外掛，下次開啟生效。

退回舊版：把 `.claude-plugin/marketplace.json` 的 `sha` 改回去，並停用 `update-skills`。

skills 跟的是上游最新分支，可能比你安裝的 Isaac Sim／Isaac Lab 新；API 以實際安裝的版本為準。
