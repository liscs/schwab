
import os
from schwab import auth
from dotenv import load_dotenv
from strategy_handlers.executioner import Executioner
from strategy_handlers.data_fetcher import DataFetcher
from strategy_handlers.funding_manager import FundingManager
from strategy_handlers.dac_day_checker import DacDayChecker
from strategy_context import StrategyContext
import json
import sys

# 获取当前 main.py 的绝对路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# 假设 main.py 在 /schwab/trade_executor/ 目录下
# token.json 在 /schwab/ 目录下
# 那么路径就是：当前目录的上一级 + token.json
token_path = os.path.join(BASE_DIR, "..", "token.json")

env_path = os.path.join(BASE_DIR, "..", ".env")

load_dotenv(dotenv_path=env_path)

# 读取具体的变量
api_key = os.getenv("API_KEY")
app_secret = os.getenv("API_SECRET")


def execute_dac_strategy(ctx, client, account_hash):
    # 1. 初始化上下文
    ctx.client = client
    ctx.account_hash = account_hash

    # 2. 组装责任链
    checker = DacDayChecker()
    fetcher = DataFetcher()
    funding = FundingManager()
    executor = Executioner()

    # 设定顺序
    checker.set_next(fetcher).set_next(funding).set_next(executor)

    # 3. 启动
    checker.handle(ctx)


if __name__ == '__main__':
    ctx = StrategyContext()
    
    # 1. 显式拦截：在调库前先检查文件是否存在且不为空，破除“懒加载”带来的隐蔽性
    try:
        with open(token_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:
                raise json.decoder.JSONDecodeError("File is empty", "", 0)
            json.loads(content) # 测试是否为合法 JSON
    except (FileNotFoundError, json.decoder.JSONDecodeError) as token_err:
        ctx.logger.error(f"❌ 认证失败: token.json 损坏或不存在！路径: {token_path} | 错误: {token_err}")
        sys.exit(1)

    # 2. 正常初始化客户端
    try: 
        c = auth.client_from_token_file(
            token_path,
            api_key,
            app_secret
        )
        
        accounts_response = c.get_account_numbers()
        accounts_response.raise_for_status()
        accounts_data = accounts_response.json()
        
        
        for acc in accounts_data:
            hash_id = acc['hashValue']
            execute_dac_strategy(ctx, c, hash_id)
            
    except Exception as e:
        # 此时这里的捕获就纯粹是针对网络请求或 Schwab API 内部的报错了
        ctx.logger.error(f"❌ 请求 Schwab API 或执行策略时发生未知错误: {e}")
        sys.exit(1)
        
        