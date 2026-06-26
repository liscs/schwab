from strategy_handlers.strategy_handler import StrategyHandler


class DataFetcher(StrategyHandler):
    """步骤 2: 获取行情和账户持仓"""

    def _execute(self, context):
        # 获取 QLD 和 BOXX 报价
        resp = context.client.get_quotes(['QLD', 'BOXX'])
        context.data['quotes'] = resp.json()

        # 获取持仓
        acc_resp = context.client.get_account(
            context.account_hash, fields=context.client.Account.Fields.POSITIONS)
        context.data['account'] = acc_resp.json()
        context.logger.info("成功获取市场数据与账户持仓")