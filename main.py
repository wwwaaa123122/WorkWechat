import re
import os

def cn_time_to_cron(time_str):
    match = re.match(r"^(\d{1,2})(?::(\d{1,2}))?$", time_str)
    if not match:
        raise ValueError("时间格式错误，请输入类似 9:30 或 21:00")

    hour = int(match.group(1))
    minute = int(match.group(2) or 0)

    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("时间必须在 0:00 ~ 23:59")

    utc_hour = (hour - 8) % 24
    return f"{minute} {utc_hour} * * *"

def safe_filename(time_str):
    return time_str.replace(":", "-")

def main():
    print("请输入每天的提醒时间（中国时间），如：9:00")
    print("输入空行结束输入。\n")

    cn_times = []

    while True:
        t = input("请输入时间：").strip()
        if not t:
            break
        cn_times.append(t)

    if not cn_times:
        print("未输入任何时间，已退出。")
        return

    msg = input("\n请输入提醒内容：").strip()

    # 创建 workflows 目录（如果不存在）
    os.makedirs("workflows", exist_ok=True)

    for t in cn_times:
        cron = cn_time_to_cron(t)
        filename = f"workflows/wechat_{safe_filename(t)}.yml"

        yaml_content = f"""
name: WeChat Notify at {t}

on:
  schedule:
    - cron: "{cron}"
  workflow_dispatch:

jobs:
  notify:
    runs-on: ubuntu-latest
    steps:
      - name: Send WeChat Message
        run: |
          TIME=$(date +"%Y-%m-%d %H:%M:%S")
          curl -X POST \\
               -H "Content-Type: application/json" \\
               -d " {{
                 \\"msgtype\\": \\"markdown\\",
                 \\"markdown\\": {{
                   \\"content\\": \\"⏰ **定时提醒 {t}**\\\\n> 当前时间：$TIME\\\\n\\\\n{msg}\\"
                 }}
               }}" \\
               "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=${{ secrets.WECHAT_KEY }}"
"""

        with open(filename, "w", encoding="utf-8") as f:
            f.write(yaml_content.strip())

        print(f"生成：{filename}")

    print("\n全部 YAML 已生成！")

if __name__ == "__main__":
    main()