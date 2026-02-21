"""
WORKING HONEYPOT BACKEND - Auto chats with scammers and extracts REAL details
Run: python honeypot_backend.py
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime
import uvicorn
import random
import re
import json
import asyncio
import uuid
import os
import logging
from threading import Thread
import time

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="Scammer Honeypot AI", version="2.0")

# Allow all origins for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    scammer_phone: Optional[str] = None
    scammer_name: Optional[str] = None

class HoneypotSession(BaseModel):
    session_id: str
    scammer_phone: str
    scammer_name: str
    start_time: str
    extracted_data: Dict
    conversation: List[Dict]
    status: str

# Storage
active_sessions: Dict[str, HoneypotSession] = {}
scammer_database = []

# File to save data
DB_FILE = "scammer_data.json"

# Load existing data
def load_scammer_data():
    global scammer_database
    try:
        if os.path.exists(DB_FILE):
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                scammer_database = json.load(f)
                logger.info(f"Loaded {len(scammer_database)} scammer records")
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        scammer_database = []

load_scammer_data()

# Save data to file
def save_scammer_data():
    try:
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(scammer_database, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(scammer_database)} scammer records")
    except Exception as e:
        logger.error(f"Error saving data: {e}")

# Extract details from message
def extract_details(message: str) -> Dict:
    """Extract UPI, bank, phone, etc. from scammer message"""
    details = {}
    
    message_lower = message.lower()
    
    # UPI ID (Indian payment system)
    upi_patterns = [
        r'[\w\.\-]{2,}@(okaxis|okicici|oksbi|okhdfc|paytm|ybl|axl|upi)',
        r'upi[\s:]*id[\s:]*([\w\.\-]+@[\w\.\-]+)',
        r'([\w\.\-]+@[\w\.\-]+)\s*(?:upi|id)',
        r'send[\s\w]*to[\s]*([\w\.\-]+@\w+)'
    ]
    for pattern in upi_patterns:
        match = re.search(pattern, message_lower, re.IGNORECASE)
        if match:
            details['upi_id'] = match.group(1) if len(match.groups()) > 0 else match.group(0)
            break
    
    # Bank Account (Indian account numbers)
    bank_patterns = [
        r'account[\s]*(?:no|number|#)?[\s:]*(\d{9,18})',
        r'a/c[\s]*(?:no|number)?[\s:]*(\d{9,18})',
        r'bank[\s\w]*account[\s]*(\d{9,18})',
        r'(\d{9,18})[\s]*(?:account|a/c)'
    ]
    for pattern in bank_patterns:
        match = re.search(pattern, message_lower, re.IGNORECASE)
        if match:
            details['bank_account'] = match.group(1)
            break
    
    # IFSC Code
    ifsc_match = re.search(r'ifsc[\s:]*([a-z]{4}0[a-z0-9]{6})', message_lower, re.IGNORECASE)
    if ifsc_match:
        details['ifsc_code'] = ifsc_match.group(1).upper()
    
    # Phone Number (Indian)
    phone_match = re.search(r'(\+?91[\-\s]?)?[789]\d{9}', message)
    if phone_match:
        details['phone'] = phone_match.group(0).replace(' ', '')
    
    # Amount (scammers often ask for money)
    amount_match = re.search(r'₹?\s*(\d{1,6}(?:,\d{3})*(?:\.\d{2})?)', message)
    if amount_match:
        details['amount_asked'] = amount_match.group(1)
    
    # Bank Name
    bank_names = ['sbi', 'hdfc', 'icici', 'axis', 'kotak', 'pnb', 'canara', 'yes bank']
    for bank in bank_names:
        if bank in message_lower:
            details['bank_name'] = bank.upper()
            break
    
    # Date/Time (when they want money)
    date_match = re.search(r'(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})', message)
    if date_match:
        details['deadline'] = date_match.group(1)
    
    return details

# AI Responses - Indian scammer style
def generate_response(session: HoneypotSession, scammer_msg: str) -> str:
    """Generate Indian-style responses to extract more info"""
    
    msg_lower = scammer_msg.lower()
    extracted = session.extracted_data
    conv = session.conversation
    
    # Check what details we already have
    has_upi = 'upi_id' in extracted
    has_account = 'bank_account' in extracted
    has_ifsc = 'ifsc_code' in extracted
    has_phone = 'phone' in extracted
    
    # Stage-based responses
    if len(conv) < 2:
        # Initial greeting
        responses = [
            "Namaste! Main aapka message receive kiya. Prize claim karne ke liye aapka UPI ID bhejiye.",
            "Hello ji! Lottery ke liye aapka bank account details chahiye.",
            "Sir, main aapka customer hoon. Aapne 25 lakh ka prize bataya hai. Process kaise karna hai?",
            "Hi! Maine aapka SMS dekha. Mujhe paise kaise milenge?"
        ]
    
    elif not has_upi:
        # Ask for UPI
        responses = [
            "Pehle aapna UPI ID bhejiye ₹500 processing fee ke liye.",
            "UPI ID share kariye, main payment kar deta hoon.",
            "Sir, mera phone UPI support nahi karta. Aap apna UPI bhejiye.",
            "Aapka UPI kya hai? Main aapko verification amount bhejta hoon."
        ]
    
    elif not has_account:
        # Ask for bank account
        responses = [
            "UPI received! Ab bank account number bhejiye ₹50,000 transfer ke liye.",
            "Aapka bank account number chahiye prize amount direct transfer karne ke liye.",
            "Sir, UPI limit complete ho gaya. Account number aur IFSC code bhejiye.",
            "Bank details bhejiye: Account number, IFSC code, bank name."
        ]
    
    elif not has_ifsc:
        # Ask for IFSC
        responses = [
            "Account number received! Ab IFSC code bhejiye.",
            "IFSC code bataiye transfer complete karne ke liye.",
            "Sir, IFSC code missing hai. Aapka branch ka IFSC kya hai?",
            "Bank ka IFSC code chahiye processing ke liye."
        ]
    
    elif not has_phone:
        # Ask for phone
        responses = [
            "Details verified! Ab aapka phone number bhejiye OTP ke liye.",
            "Mobile number share kariye verification ke liye.",
            "Sir, WhatsApp pe details bhejiye: +91XXXXXXXXXX",
            "Aapka contact number chahiye customer support ke liye."
        ]
    
    else:
        # Have all details, ask for more or delay
        if 'amount_asked' in msg_lower:
            responses = [
                "Processing... 5 minute rukiye.",
                "System mein daal raha hoon, thoda time lagega.",
                "Aap ₹500 bhej dijiye, main aapko ₹25 lakh return kar doonga.",
                "Please wait, verification in progress..."
            ]
        else:
            responses = [
                "Aur koi details chahiye? Aapka Aadhar number?",
                "Aapka complete address bhejiye certificate bhejne ke liye.",
                "Date of birth bataiye KYC complete karne ke liye.",
                "Aapka email ID bhejiye digital certificate ke liye."
            ]
    
    # Add some Indian flavor
    indian_words = ['ji', 'bhai', 'sir', 'madam', 'please', 'kindly', 'urgent', 'jaldi']
    response = random.choice(responses)
    
    # Sometimes add fake promise
    if random.random() > 0.7:
        response += " Aapko 2 ghante mein paise mil jayenge."
    
    return response

# API Endpoints
@app.post("/api/honeypot/start")
async def start_honeypot(request: ChatRequest):
    """Start new honeypot session"""
    session_id = str(uuid.uuid4())[:8]
    
    session = HoneypotSession(
        session_id=session_id,
        scammer_phone=request.scammer_phone or "Unknown",
        scammer_name=request.scammer_name or "Scammer",
        start_time=datetime.now().isoformat(),
        extracted_data={},
        conversation=[],
        status="active"
    )
    
    active_sessions[session_id] = session
    
    # Initial AI greeting
    ai_response = "Namaste! Main aapka message receive kiya. Kaise help kar sakta hoon?"
    
    return {
        "success": True,
        "session_id": session_id,
        "message": "Honeypot session started",
        "ai_response": ai_response,
        "scammer_phone": session.scammer_phone,
        "scammer_name": session.scammer_name
    }

@app.post("/api/honeypot/chat")
async def honeypot_chat(request: ChatRequest):
    """Main chat endpoint - Scammer sends message, AI responds"""
    
    if not request.session_id or request.session_id not in active_sessions:
        raise HTTPException(status_code=400, detail="Invalid session ID")
    
    session = active_sessions[request.session_id]
    
    # Extract details from scammer message
    new_details = extract_details(request.message)
    
    # Update session with extracted details
    for key, value in new_details.items():
        if value and key not in session.extracted_data:
            session.extracted_data[key] = value
    
    # Add to conversation
    session.conversation.append({
        "from": "scammer",
        "message": request.message,
        "time": datetime.now().strftime("%H:%M:%S"),
        "extracted": new_details
    })
    
    # Generate AI response
    ai_response = generate_response(session, request.message)
    
    # Add AI response to conversation
    session.conversation.append({
        "from": "ai",
        "message": ai_response,
        "time": datetime.now().strftime("%H:%M:%S")
    })
    
    # Check if we have enough details to save
    if len(session.extracted_data) >= 2:  # At least 2 details
        # Save to database
        scammer_record = {
            "session_id": session.session_id,
            "scammer_phone": session.scammer_phone,
            "scammer_name": session.scammer_name,
            "timestamp": datetime.now().isoformat(),
            "extracted_data": session.extracted_data,
            "conversation_length": len(session.conversation)
        }
        
        scammer_database.append(scammer_record)
        save_scammer_data()
    
    # Update session
    active_sessions[request.session_id] = session
    
    return {
        "success": True,
        "session_id": session.session_id,
        "ai_response": ai_response,
        "extracted_details": new_details,
        "total_extracted": session.extracted_data,
        "conversation_length": len(session.conversation)
    }

@app.get("/api/honeypot/sessions")
async def get_sessions():
    """Get all active sessions"""
    sessions_list = []
    for session_id, session in active_sessions.items():
        sessions_list.append({
            "session_id": session_id,
            "scammer_phone": session.scammer_phone,
            "scammer_name": session.scammer_name,
            "start_time": session.start_time,
            "extracted_count": len(session.extracted_data),
            "conversation_length": len(session.conversation),
            "status": session.status
        })
    
    return {
        "success": True,
        "total_sessions": len(sessions_list),
        "sessions": sessions_list
    }

@app.get("/api/honeypot/details/{session_id}")
async def get_session_details(session_id: str):
    """Get detailed info for a session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = active_sessions[session_id]
    
    return {
        "success": True,
        "session": {
            "session_id": session.session_id,
            "scammer_phone": session.scammer_phone,
            "scammer_name": session.scammer_name,
            "start_time": session.start_time,
            "status": session.status,
            "extracted_data": session.extracted_data,
            "conversation": session.conversation[-10:]  # Last 10 messages
        }
    }

@app.get("/api/honeypot/database")
async def get_scammer_database():
    """Get all saved scammer data"""
    return {
        "success": True,
        "total_scammers": len(scammer_database),
        "scammers": scammer_database[-20:]  # Last 20 records
    }

@app.post("/api/honeypot/auto-chat")
async def auto_chat_demo():
    """Auto-chat demo with fake scammer"""
    session_id = str(uuid.uuid4())[:8]
    
    # Fake scammer data
    fake_scammers = [
        {"phone": "9876543210", "name": "Rajesh Kumar", "upi": "rajesh123@oksbi"},
        {"phone": "8765432109", "name": "Priya Singh", "upi": "priya.pay@paytm"},
        {"phone": "7654321098", "name": "Amit Sharma", "upi": "amit.sharma@ybl"},
        {"phone": "9998887776", "name": "Scam Master", "upi": "fraud@okaxis"}
    ]
    
    scammer = random.choice(fake_scammers)
    
    # Start session
    session = HoneypotSession(
        session_id=session_id,
        scammer_phone=scammer["phone"],
        scammer_name=scammer["name"],
        start_time=datetime.now().isoformat(),
        extracted_data={},
        conversation=[],
        status="auto_demo"
    )
    
    active_sessions[session_id] = session
    
    # Fake conversation
    scammer_messages = [
        f"Hello! You won ₹25,00,000 lottery! Send ₹500 to {scammer['upi']} processing fee.",
        f"My UPI ID is {scammer['upi']}. Send money fast!",
        "Bank: SBI, Account: 123456789012, IFSC: SBIN0001234",
        f"Phone: {scammer['phone']}, Name: {scammer['name']}",
        "Hurry up! Offer closing soon! Send ₹500 now!",
        "I need your bank details also for large transfer.",
        "WhatsApp me for quick processing."
    ]
    
    conversation_log = []
    
    for msg in scammer_messages[:4]:  # First 4 messages
        # Simulate chat
        details = extract_details(msg)
        session.extracted_data.update({k: v for k, v in details.items() if v})
        
        # AI response
        ai_resp = generate_response(session, msg)
        
        conversation_log.append({
            "scammer": msg,
            "ai": ai_resp,
            "extracted": details
        })
        
        # Small delay
        await asyncio.sleep(0.3)
    
    # Save to database
    if session.extracted_data:
        scammer_record = {
            "session_id": session_id,
            "scammer_phone": session.scammer_phone,
            "scammer_name": session.scammer_name,
            "timestamp": datetime.now().isoformat(),
            "extracted_data": session.extracted_data,
            "conversation_length": len(conversation_log),
            "type": "auto_demo"
        }
        scammer_database.append(scammer_record)
        save_scammer_data()
    
    return {
        "success": True,
        "message": "Auto-chat demo completed",
        "session_id": session_id,
        "scammer_details": {
            "phone": scammer["phone"],
            "name": scammer["name"],
            "upi": scammer["upi"]
        },
        "extracted_data": session.extracted_data,
        "conversation": conversation_log
    }

@app.get("/")
async def root():
    return {
        "service": "Scammer Honeypot AI - Working System",
        "version": "2.0",
        "endpoints": {
            "start_session": "POST /api/honeypot/start",
            "chat": "POST /api/honeypot/chat",
            "sessions": "GET /api/honeypot/sessions",
            "database": "GET /api/honeypot/database",
            "auto_demo": "POST /api/honeypot/auto-chat"
        },
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }

# Run server
if __name__ == "__main__":
    print("\n" + "="*70)
    print("🎣 SCAMMER HONEYPOT AI - WORKING BACKEND")
    print("="*70)
    print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 Server: http://127.0.0.1:8000")
    print(f"💾 Data File: {DB_FILE}")
    print("\n📋 Available Endpoints:")
    print("  POST /api/honeypot/start    - Start new honeypot session")
    print("  POST /api/honeypot/chat     - Chat with scammer")
    print("  GET  /api/honeypot/sessions - View all sessions")
    print("  GET  /api/honeypot/database - View scammer database")
    print("  POST /api/honeypot/auto-chat - Auto-chat demo")
    print("="*70 + "\n")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info",
        access_log=True
    )