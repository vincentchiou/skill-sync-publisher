# Changelog / 更新日誌

## [v1.0.0] - 2026-12-03

### Added
- 初版建立 `skill-sync-publisher`，標準化「雲端硬碟 ↔ 本機全域 ↔ GitHub」三地同步與文件／`LIST.md`／`.docx` 更新流程。
- 內建確定性資安掃描閘門 `scripts/security_scan.py`：推送前強制阻擋 API Key / Token 洩漏、TLS 憑證繞過與高危破壞指令。
