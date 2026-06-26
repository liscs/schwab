import datetime

from trade_logger import TradeLogger





# 上下文对象，用于在节点间传递数据
class StrategyContext:
    def __init__(self):
        self.data = {}
        # 初始化并持有 logger 实例
        self.logger = TradeLogger.get_logger("StrategyChain")






