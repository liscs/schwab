from graceful_exit import GracefulExit

import pandas_market_calendars as mcal

import datetime
import pytz

from strategy_handlers.strategy_handler import StrategyHandler


class DacDayChecker(StrategyHandler):
    def _execute(self, context):
        tz_us = pytz.timezone('US/Eastern')
        today_us = datetime.datetime.now(tz_us).date()

        # 建议：如果 target_date 以后会变，可以从 context 获取
        target_date = datetime.date(today_us.year, today_us.month, 15)
        
        execution_day = self.get_next_trading_day(target_date)

        if execution_day is None:
            raise GracefulExit("无法获取后续交易日信息")

        # 逻辑检查：如果当前美东日期还没到目标执行日，则退出
        # 如果今天还没到执行日，退出（等待执行日的到来）
        if today_us < execution_day:
            raise GracefulExit(f"当前美东 {today_us}，目标执行日为 {execution_day}，未到执行时间。")
        
        # 如果今天已经过了执行日，退出（说明本月已经执行过，或者错过了）
        if today_us > execution_day:
            raise GracefulExit(f"当前美东 {today_us}，本月目标执行日 {execution_day} 已过，任务结束。")

    def get_next_trading_day(self, date_obj):
        nyse = mcal.get_calendar('NYSE')
        schedule = nyse.schedule(
            start_date=date_obj, 
            end_date=date_obj + datetime.timedelta(days=10)
        )
        
        if schedule.empty:
            return None
            
        # 直接取索引的第一个，并转为 date 对象
        # 不要进行 tz_convert，否则 00:00 UTC 会变成前一天晚上
        return schedule.index[0].date()

    def handle(self, context):
        try:
            return super().handle(context)
        except StopIteration:
            return True  # 优雅退出