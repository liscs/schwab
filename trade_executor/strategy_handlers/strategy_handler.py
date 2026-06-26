from graceful_exit import GracefulExit
from strategy_context import StrategyContext


from abc import ABC, abstractmethod


class StrategyHandler(ABC):
    def __init__(self):
        self.next_handler = None

    def set_next(self, handler):
        self.next_handler = handler
        return handler

    def handle(self, context: StrategyContext):
        try:
            self._execute(context)
            if self.next_handler:
                return self.next_handler.handle(context)
        except GracefulExit as e:
            # 捕获到正常退出信号，记录一条 INFO 日志即可
            context.logger.info(f"流程正常结束: {e}")
            return True
        except Exception as e:
            # 真正的错误（API挂了、资金不足等）才会进这里触发报警
            context.logger.error(f"【策略中断】步骤 {self.__class__.__name__} 出错: {e}")
            return False
        return True

    @abstractmethod
    def _execute(self, context: StrategyContext):
        pass
