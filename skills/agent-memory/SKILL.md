---
name: agent-memory
description: Use whenever the user says 记住/存记忆/记一下/就这么定/拍板/以后都这样/聊完了, or when a decision, preference, lesson or project conclusion is settled in conversation, or at the start of a new session in a project that has handover.md / memory-ledger.md, or whenever producing a plan or document that another AI or the user must act on. Maintains the shared external memory (memory ledger + handover sheet + inbox) so every AI remembers the same conclusions across conversations. NOT for storing chat transcripts.
---

# Agent Memory （多 AI 共享外置记忆）

多个 AI 没有共享的跨对话记忆，靠项目文件夹里这三样记：
所有 AI 读同一本、写同一本，用户不用重讲、不用当传话筒。

## 三样分工（死规矩）

- **`handover.md` 顶部「当前进程」**：短期进度唯一真相——在干啥/已拍板/卡在哪/下一步/不要重做的事/最后更新。
- **`memory-ledger.md` 长期记忆账**：长期结论——规矩偏好/已拍板决定/项目状态/踩坑教训/重要人物。
  不抄进度细节；两边都提的事，记忆账只写结论并指回交接单。
- **`inbox/` 交接箱**：待用户拍板的方案投这里，格式和触发清单见 `inbox/README.md`。

## 开场怎么读

1. 新对话先读当前进程，只挑跟本次话题相关的记忆条目细读，不翻全仓。
2. 先复述当前进程和相关记忆，复述对了才干活；
   账里没写的说不知道，禁止编，没落盘的旧对话变不出来。

## 什么时候写、怎么写

- 时机：拍板、干完一段、聊完时。用户说「记住/存记忆/就这么定/同意/以后都这样」
  就是同意存，不用再问一遍确认。
- 没同意只出草稿不落盘；禁止偷偷记、禁止记聊天原话全文，只记浓缩结论。
- 条目格式：`- [YYYY-MM-DD] 结论一句话｜出处：哪次拍板/哪份文件｜状态：生效`，放进对应类别。
- 新结论推翻旧的：旧条目状态改 `已取代（取代者：新日期+新结论）`，不删；
  冲突以用户最新拍板为准。
- 进程变化同时写回交接单当前进程六栏并更新「最后更新」。
- 写完可跑 `scripts/memory_check.py` 和 `scripts/relay_check.py` 自查格式。

## 投递交接箱（不用用户传话）

- 待拍板方案才投箱；已拍板结论入账即可、不必双投；
  闲聊/小问题/翻译/查事实/没结论不许投。拿不准用自检三问（见 inbox/README.md）。
- 投完只回用户「已投递」，禁止把全文发给用户让他复制转发给别的 AI。
- 改方向、花钱、删东西等用户拍板，不先斩后奏。
