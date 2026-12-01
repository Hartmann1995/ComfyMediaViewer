## 这个 PR 解决什么

<!-- 一句话说清用户能看到的现象。写「回传后 seed 没变」，不写「优化了解析逻辑」。 -->

## 改动

<!-- 按模块分组，能对上 commit 就写短 sha -->

-

## 怎么验证的

<!-- 跑了哪些门禁、用什么数据、关键数字。没有验证就写「未验证」，别留空 -->

| 项 | 结果 |
|---|---|
|  |  |

## 已知限制

<!-- 本 PR 明确不做的、故意保留的行为。让 reviewer 知道这不是漏的 -->

-

## 检查清单

- [ ] `python -m py_compile server.py nsfw.py lora_links.py ws_client.py build_manual.py make_icon.py` 通过
- [ ] `python -m unittest discover -s tests -p "test_cmv_*.py"` 通过
- [ ] 功能 PR **没有**动 `APP_VERSION` / `PARSER_VER`（版本号只在发版 PR 里改）
- [ ] 新增测试文件名以 `test_cmv_` 开头，否则 CI 不会跑
- [ ] 没有把本地调试脚本、真实图库路径、token / 密钥带进提交
