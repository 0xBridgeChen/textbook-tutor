# 回归用例

`scripts/check_note.py` 的**误报**修复，都在这里留一个最小反例文件。

命名：`g<门号>_<一句话>.md`，例：`g2_page_ref_in_task_table.md`。

每个用例文件头部写三行注释：

```markdown
<!-- expect: PASS G2 -->
<!-- reason: 表格里出现"图 P2.5"是图号不是页码，不应判为页码回退 -->
```

修复检查器后，把相关用例加进来，并在 `CHANGELOG.md` 记一行 `fix:`。
