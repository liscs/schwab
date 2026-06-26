import json
import logging
from logging.handlers import RotatingFileHandler
import os
import urllib.request


class TradeLogger:
    """交易日志管理器，集成 Bark 通知与自动回滚文件"""

    LOG_FILE = "trading_strategy.log"

    @classmethod
    def get_logger(cls, name=__name__):
        logger = logging.getLogger(name)
        # 防止重复添加 Handler
        if not logger.handlers:
            cls._setup_logger(logger)
        return logger

    @classmethod
    def _setup_logger(cls, logger):
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s')

        # 1. 自动回滚的文件处理器
        file_handler = RotatingFileHandler(
            cls.LOG_FILE,
            maxBytes=2 * 1024 * 1024,
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)

        # 2. 控制台处理器
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)

        # 3. 注入 Bark 拦截器 (Filter)
        logger.addFilter(cls._bark_filter)

        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)

    @staticmethod
    def _bark_filter(record):
        """内部静态方法：错误拦截并推送 (POST JSON 版本)"""
        if record.levelno >= logging.ERROR:
            try:
                # 准备 Bark 接口地址
                push_url = f"https://api.day.app/{os.getenv('BARK_KEY')}"

                # 构建 JSON Payload
                payload = {
                    "title": f"Schwab API 报警: {record.levelname}",
                    "body": record.getMessage(),
                }

                # 编码为 UTF-8 的字节流
                data = json.dumps(payload).encode('utf-8')

                # 发送 POST 请求
                req = urllib.request.Request(
                    push_url,
                    data=data,
                    headers={
                        'Content-Type': 'application/json; charset=utf-8',
                        'User-Agent': 'Mozilla/5.0'
                    },
                    method='POST'
                )

                with urllib.request.urlopen(req, timeout=5) as response:
                    # 可以在这里读取 response.read() 调试
                    pass

            except Exception:
                # 既然是日志处理器，本身报错时通常选择静默，避免无限递归
                pass

        return True
