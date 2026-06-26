class GracefulExit(Exception):
    """用于正常退出责任链的信号，不触发报警"""
    pass