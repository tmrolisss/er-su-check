# er-su-check · 身份证二要素核验工具库

轻量身份证核验 Python 库（纯标准库，零依赖）：校验位算法、号码解析、批量 CSV 预检。

适用于名单清洗、实名预审、数据质量检查场景：先把结构性问题（格式、校验位、日期）筛掉，再提交二要素核验，避免无效计费。

## 功能

- `checksum(code17)` — ISO 7064 MOD 11-2 校验位计算
- `validate(code)` — 18 位身份证格式 / 出生日期 / 校验位完整校验
- `parse(code)` — 解析地区、出生日期、性别
- `check_csv(path)` — 批量 CSV 结构预检，输出每行结论

## 用法

```python
from er_su_check import validate, parse, check_csv

validate("11010519491231002X")   # (True, '格式通过…')
parse("11010519491231002X")      # {'region': '北京市', 'birth': '1949-12-31', 'gender': '男', …}

for r in check_csv("list.csv"):  # name_col=0, id_col=1
    print(r["row"], r["name"], r["ok"], r["msg"])
```

命令行：

```bash
python3 er_su_check.py -c 11010519491231002X
python3 er_su_check.py --csv list.csv
```

## 注意

- 校验位通过只代表号码结构自洽，**不代表号码在实名库中存在或对应真实的人**
- 需要「姓名 + 身份证号是否一致」的**身份证二要素核验**，以及批量实名核验、打码反查、名单清洗服务，见 [nujacha.today — 身份证二要素核验平台](https://nujacha.today/)
- 配套 Telegram 机器人：[@xinxi_heyan_bot](https://t.me/xinxi_heyan_bot)（单条核验 / 批量 CSV / 按条计费）

## License

MIT
