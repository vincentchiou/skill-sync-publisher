---
name: skill-sync-publisher
version: 1.0.0
description: >-
  Skill 三地同步發佈與資安掃描守門員（Skill 3-Way Sync & Security Gate Publisher）。當使用者說「更新所有位置」、「同步本機/雲端/GitHub」、「發佈 Skill 到 GitHub」、「更新 LIST 與說明書」時自動啟用。強制於推送公開 GitHub 前執行確定性資安掃描（偵測 API Key、Token、密碼、TLS 繞過與危險指令），通過後方同步本機 ~/.gemini/config/skills、雲端硬碟 Agent/skills、LIST.md、.docx 說明書與 GitHub Repository。
---

# 🛡️ Skill-Sync-Publisher：三地同步發佈與資安掃描守門員

本技能遵循 **SpaceX `pstack` 確定性閘門原則（Security Gate > Prose）**，確保每次建立或升級 Skill 後，都能安全、完整、零遺漏地同步至**本機、雲端硬碟與 GitHub** 三處，並在公開推送前攔截任何機密洩漏或高風險程式碼。

---

## 1. 觸發條件 (Triggers)

- 「把這個 Skill 同步到本機、雲端硬碟和 GitHub」
- 「更新所有位置與文件、README、CHANGELOG、LIST」
- 「發佈 Skill 第一版到 GitHub」
- 「掃描 Skill 有沒有資安風險再推送」

---

## 2. 不可違背的安全與同步鐵律 (Iron Rules)

1. **資安掃描未過，禁止推送 GitHub（Security Gate First）**：
   - 推送任何公開 Repository 前，**必須**執行 `scripts/security_scan.py <skill_dir>`。
   - 若偵測到任何 API Key / Token / 私密憑證、硬編碼密碼、`sslVerify=false` 等 TLS 繞過寫法、或危險系統破壞指令，腳本直接回傳 `exit 1`，**強制阻擋 `git push`**。
2. **三處存檔同步位置**：
   - **雲端硬碟（Source of Truth）**：`H:\我的雲端硬碟\Agent\skills\<skill_name>\`
   - **本機全域技能庫**：`C:\Users\user\.gemini\config\skills\<skill_name>\`（同步時排除 `.git/`）
   - **GitHub Repository**：`https://github.com/vincentchiou/<skill_name>`
3. **文件與總表連動更新**：
   - 每次更新 Skill 必須同步更新該 Skill 的 `CHANGELOG.md`、`README.md`、對應 `.docx` 使用說明書，以及雲端總表 `H:\我的雲端硬碟\Agent\skills\LIST.md`。
4. **Windows Git TLS 正規解法**：
   - 若環境透過 `GIT_SSL_CAINFO` / `SSL_CERT_FILE` 提供代理層合法憑證，使用 `git -c http.sslBackend=openssl` 進行正常 TLS 驗證推送，**嚴禁使用 `http.sslVerify=false`**。

---

## 3. 四階段標準作業流程 (4-Stage Pipeline)

### Stage 1：確定性資安掃描（必跑閘門）
```bash
python "<skill_dir>/scripts/security_scan.py" "H:\我的雲端硬碟\Agent\skills\<target_skill>"
```
掃描項目涵蓋：
- **機密與金鑰洩漏**：`ghp_`、`gho_`、`sk-`、`AIza`、`AKIA`、`Bearer `、`BEGIN PRIVATE KEY`、高熵疑似密碼賦值。
- **TLS / 安全機制繞過**：`sslVerify=false`、`verify=False`、`NODE_TLS_REJECT_UNAUTHORIZED=0`、`--no-check-certificate`。
- **高危指令與資料外洩**：無防呆的 `rm -rf /`、`Format-Volume`、未經授權上傳本機敏感目錄。

### Stage 2：文件與總表更新
1. 確認目標 Skill 的 `SKILL.md`、`README.md`、`CHANGELOG.md` 版號與內容一致。
2. 若有對應的 `.docx` 使用說明書，透過 `python-docx` 追加最新異動摘要並同步至工作區與雲端 Skill 資料夾。
3. 確認 `H:\我的雲端硬碟\Agent\skills\LIST.md` 已登錄該 Skill 與最新總數。

### Stage 3：本機全域技能庫鏡像同步
將雲端 Skill 目錄（排除 `.git/`）完整鏡像複製至 `C:\Users\user\.gemini\config\skills\<target_skill>\`，確保本機 Antigravity 即時生效。

### Stage 4：Git 提交與安全推送 GitHub
- 若尚未初始化 Git：執行 `git init`、`git branch -M main`，並透過合法 `SSL_CERT_FILE` 呼叫 GitHub REST API 建立公開 Repo。
- 確認通過 Stage 1 資安掃描後，執行 `git add -A`、`git commit` 與 `git -c http.sslBackend=openssl push origin main`。
