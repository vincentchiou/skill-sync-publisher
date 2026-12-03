# 🛡️ skill-sync-publisher

> **Skill 三地同步發佈與資安掃描守門員（Antigravity / Claude Code Agent Skill）**

確保每次新增或升級 Agent Skill 後，自動執行**確定性資安掃描（Security Scan Gate）**，確認零金鑰洩漏、零 TLS 繞過與零危險指令後，再安全同步至：
1. **雲端硬碟技能庫** (`H:\我的雲端硬碟\Agent\skills\`) ＋ `LIST.md` ＋ `.docx` 說明書
2. **本機全域技能庫** (`C:\Users\user\.gemini\config\skills\`)
3. **GitHub Repository** (`https://github.com/vincentchiou/<skill>`)

---

## 🚀 快速執行資安掃描

```bash
python scripts/security_scan.py "H:\我的雲端硬碟\Agent\skills\tw-ai-video-editor"
```

---

## 📄 授權條款
採用 [MIT License](LICENSE) 開源釋出。
