import MetaTrader5 as mt5

MAX_RISK_PERCENT = 2.0

def calculate_risk():
    account = mt5.account_info()

    if account is None:
        return {
            "allowed": False,
            "risk_percent": 0,
            "reason": "Account information unavailable"
        }

    balance = float(account.balance)
    equity = float(account.equity)
    free_margin = float(account.margin_free)

    if balance <= 0 or equity <= 0:
        return {
            "allowed": False,
            "risk_percent": 0,
            "reason": "Invalid account balance or equity"
        }

    if equity < balance * 0.95:
        return {
            "allowed": False,
            "risk_percent": 0,
            "reason": "Account drawdown is too high"
        }

    if free_margin < equity * 0.50:
        return {
            "allowed": False,
            "risk_percent": 0,
            "reason": "Insufficient free margin"
        }

    risk_percent = MAX_RISK_PERCENT

    if equity < balance:
        risk_percent = 1.0

    open_positions = mt5.positions_get()

    if open_positions is None:
        return {
            "allowed": False,
            "risk_percent": 0,
            "reason": "Could not check open positions"
        }

    if len(open_positions) >= 3:
        return {
            "allowed": False,
            "risk_percent": 0,
            "reason": "Maximum open trades reached"
        }

    if len(open_positions) >= 2:
        risk_percent = min(risk_percent, 0.5)

    risk_money = equity * (risk_percent / 100)

    return {
        "allowed": True,
        "balance": round(balance, 2),
        "equity": round(equity, 2),
        "free_margin": round(free_margin, 2),
        "open_trades": len(open_positions),
        "risk_percent": risk_percent,
        "risk_money": round(risk_money, 2),
        "reason": "Risk calculated successfully"
    }


if __name__ == "__main__":
    if mt5.initialize():
        print(calculate_risk())
        mt5.shutdown()
    else:
        print("MT5 connection failed:", mt5.last_error())