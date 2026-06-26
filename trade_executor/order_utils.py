from schwab.orders.common import Duration, EquityInstruction, OrderStrategyType, OrderType, Session
from schwab.orders.generic import OrderBuilder


def place_market_order(context, symbol, qty, instruction):
    """
    通用的市价单提交私有方法
    :param instruction: EquityInstruction.BUY 或 EquityInstruction.SELL
    """
    builder = (OrderBuilder()
               .set_order_type(OrderType.MARKET)
               .set_session(Session.NORMAL)
               .set_duration(Duration.DAY)
               .set_order_strategy_type(OrderStrategyType.SINGLE)
               .add_equity_leg(instruction, symbol, qty)
               .build())

    resp = context.client.place_order(context.account_hash, builder)

    # 定义动作名称用于日志输出
    action_name = "买入" if instruction == EquityInstruction.BUY else "卖出"

    if resp.status_code not in [200, 201]:
        raise Exception(f"{symbol} {action_name}失败: {resp.text}")

    return resp

# 整合后的快速调用入口


def place_buy_market_order(context, symbol, qty):
    return place_market_order(context, symbol, qty, EquityInstruction.BUY)


def place_sell_market_order(context, symbol, qty):
    return place_market_order(context, symbol, qty, EquityInstruction.SELL)
