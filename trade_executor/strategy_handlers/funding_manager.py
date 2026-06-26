from strategy_handlers.strategy_handler import StrategyHandler


from schwab.orders.common import Duration, EquityInstruction, OrderStrategyType, OrderType, Session
from schwab.orders.generic import OrderBuilder


import math
import time

from order_utils import place_sell_market_order


class FundingManager(StrategyHandler):
    """步骤 3: 检查资金并补足 (卖出 BOXX)"""

    def _execute(self, context):
        quotes = context.data['quotes']
        acc_data = context.data['account']

        qld_ask = quotes['QLD']['quote']['askPrice']
        cash_available = acc_data['securitiesAccount']['currentBalances']['cashAvailableForTrading']
        total_cost = 850  # API 支持碎股，直接按 $500 计算
        qld_qty = round(total_cost / qld_ask, 4)
        context.data['qld_qty'] = qld_qty
        context.data['total_cost'] = total_cost

        if cash_available < total_cost:
            shortfall = total_cost - cash_available
            positions = acc_data['securitiesAccount'].get('positions', [])
            boxx_pos = next(
                (p for p in positions if p['instrument']['symbol'] == 'BOXX'), None)

            if not boxx_pos or boxx_pos['longQuantity'] <= 0:
                raise ValueError("现金不足且无 BOXX 持仓可供变现")

            boxx_bid = quotes['BOXX']['quote']['bidPrice']
            boxx_to_sell = min(math.ceil(shortfall / boxx_bid),
                               int(boxx_pos['longQuantity']))

            resp = place_sell_market_order(context, 'BOXX', boxx_to_sell)
            context.logger.info(
                f"✅ BOXX 卖出订单已提交: {boxx_to_sell} 股 @ MARKET(${boxx_bid})")
            time.sleep(5)  # 等待
