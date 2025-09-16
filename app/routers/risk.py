from fastapi import APIRouter

router = APIRouter(prefix="/risk", tags=["risk"])

RISK_CFG = {"capital": 100000.0, "risk_pct_per_trade": 0.02, "daily_loss_limit": 3000.0}
TODAY_LOSS = 0.0  # demo only (resets on restart)

@router.post("/config")
def set_risk(cfg: dict):
    global RISK_CFG
    for k in ["capital", "risk_pct_per_trade", "daily_loss_limit"]:
        if k in cfg: RISK_CFG[k] = float(cfg[k])
    return {"msg": "ok", "config": RISK_CFG}

@router.post("/size")
def position_size(entry: float, stop: float):
    risk_amt = RISK_CFG["capital"] * RISK_CFG["risk_pct_per_trade"]
    per_unit_risk = abs(entry - stop)
    qty = int(risk_amt // per_unit_risk) if per_unit_risk > 0 else 0
    return {"entry": entry, "stop": stop, "risk_amount": risk_amt, "qty": qty}

@router.get("/status")
def risk_status():
    return {"config": RISK_CFG, "today_loss_used": TODAY_LOSS}
