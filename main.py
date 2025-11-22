from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI()

users: Dict[str, Dict] = {
    "nabila": {"pin":1234, "balance":5000},
    "sara": {"pin":1111, "balance":3000},
    "hira": {"pin":3333, "balance":20000}
}

class AuthRequest(BaseModel):
    name: str
    pin: int

class DepositRequest(BaseModel):
    name: str
    amount: float

class BankTransferRequest(BaseModel):
    sender_name: str
    sender_pin: int
    receiver_name: str
    amount: float

@app.get("/")
async def read_root():
    return {"message": "Bank API running"}

@app.post("/authenticate")
async def authenticate_user(request: AuthRequest):
    user = users.get(request.name)
    if not user or user["pin"] != request.pin:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"name": request.name, "bank_balance": user["balance"]}

@app.post("/deposit")
async def deposit_funds(request: DepositRequest):
    user = users.get(request.name)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Deposit amount must be positive")
    
    user["balance"] += request.amount
    return {"updated_balance": user["balance"]}

@app.post("/bank-transfer")
async def bank_transfer_funds(request: BankTransferRequest):
    sender = users.get(request.sender_name)
    receiver = users.get(request.receiver_name)

    if not sender or sender["pin"] != request.sender_pin:
        raise HTTPException(status_code=401, detail="Invalid sender credentials")
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver not found")
    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be positive")
    if sender["balance"] < request.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")
    
    sender["balance"] -= request.amount
    receiver["balance"] += request.amount
    
    return {
        "message": "Transfer successful",
        "sender_new_balance": sender["balance"],
        "receiver_new_balance": receiver["balance"],
    }