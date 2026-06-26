from schwab.orders.common import Duration, EquityInstruction, OrderStrategyType, OrderType, Session
from schwab.orders.generic import OrderBuilder

from strategy_handlers.strategy_handler import StrategyHandler
from order_utils import place_buy_market_order


class Executioner(StrategyHandler):
    """步骤 4: 执行最终买入 QLD，并将剩余资金全买 BOXX"""

    def _execute(self, context):
        # 1. 获取基础数据
        quotes = context.data['quotes']
        qld_ask = quotes['QLD']['quote']['askPrice']
        boxx_ask = quotes['BOXX']['quote']['askPrice']
        
        # 重新获取最新的账户资金（确保卖出 BOXX 的资金已到账）
        acc_resp = context.client.get_account(
            context.account_hash, fields=context.client.Account.Fields.POSITIONS)
        cash_available = acc_resp.json()['securitiesAccount']['currentBalances']['cashAvailableForTrading']

        # 2. 执行 QLD 买入 (市价单)
        qld_qty = context.data['qld_qty']
        qld_limit = round(qld_ask + 0.05, 2)
        qld_total_cost = qld_qty * qld_limit
        
        place_buy_market_order(context, 'QLD', qld_qty)
        context.logger.info(f"✅ QLD 买入订单已提交: {qld_qty} 股 @ MARKET(${qld_ask})")

        # 3. 计算并购买 BOXX (用剩下的钱)
        # 预留一点点碎银子（例如 $5）防止因价格微动导致下单失败
        remaining_cash = round(cash_available - qld_total_cost - 1.0, 2)
        
        if remaining_cash > 0:
            boxx_qty = round(remaining_cash / boxx_ask, 4)
            
            place_buy_market_order(context, 'BOXX', boxx_qty)
            context.logger.info(f"✅ BOXX 剩余资金买入订单已提交: {boxx_qty} 股 @ MARKET(${boxx_ask})")
        else:
            context.logger.info(f"剩余资金 {remaining_cash} 过低，已跳过买入 BOXX")
