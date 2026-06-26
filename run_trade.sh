#!/bin/bash
# 进入工作目录，这样脚本里的相对路径才不会出错
cd /home/admin/schwab

# 使用虚拟环境的 Python 执行主程序
# 加上 -u 确保日志实时写入，不会因为缓存导致你看不到 log
/home/admin/schwab/venv/bin/python3 -u /home/admin/schwab/trade_executor/main.py > /dev/null 2>&1
