## 这次改了什么

（一句话：旧的是什么，新的是什么）

## 为什么

（旧的做法在哪个真实场景下失效了）

## 影响面

- [ ] 只改文档措辞（不改规则）
- [ ] 改了规则（`SKILL.md` R?）—— 同步更新了 `references/quality-gates.md`
- [ ] 改了检查器 —— 已加回归用例（`tests/fixtures/`）
- [ ] 新增学科适配 —— 附体检输出，得分 ≥ 90

## 自检

```text
python scripts/check_note.py --all .  的输出
```
