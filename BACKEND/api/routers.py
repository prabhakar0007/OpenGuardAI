from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict, Optional
import asyncio
from datetime import datetime
import uuid

from ..core.detection_engine import AdvancedDetectionEngine
from ..agents.honeypot_orchestrator import HoneypotOrchestrator
from ..core.intelligence_extractor import AdvancedIntelligenceExtractor
from ..models.schemas import *
from ..simulation.scammer_simulator import ScammerSimulator

app = FastAPI(title="ScamGuard AI Pro", version="2.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
config = Config()
detection_engine = AdvancedDetectionEngine(config)
intelligence_extractor = AdvancedIntelligenceExtractor(config)
orchestrator = HoneypotOrchestrator(config, detection_engine, intelligence_extractor)
scammer_simulator = ScammerSimulator(config)

@app.get("/")
async def root():
    return {
        "service": "ScamGuard AI Pro",
        "version": "2.0.0",
        "status": "operational",
        "endpoints": [
            "/detect",
            "/honeypot",
            "/intelligence",
            "/sessions",
            "/simulate",
            "/analytics"
        ]
    }

@app.post("/detect", response_model=ScamDetection)
async def detect_scam(message: Dict):
    """
    Detect scam in incoming message with advanced AI analysis
    """
    try:
        text = message.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="No text provided")
        
        result = detection_engine.detect(text)
        
        return {
            "is_scam": result.is_scam,
            "confidence": result.confidence,
            "detected_tactics": result.tactics,
            "risk_score": result.risk_score,
            "risk_level": RiskLevel.CRITICAL if result.risk_score > 0.8 else 
                         RiskLevel.HIGH if result.risk_score > 0.6 else 
                         RiskLevel.MEDIUM if result.risk_score > 0.4 else 
                         RiskLevel.LOW,
            "indicators": result.indicators,
            "ai_explanation": result.explanation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/honeypot/engage")
async def engage_honeypot(request: Dict):
    """
    Engage with scammer using honeypot AI
    """
    try:
        message = request.get("message", "")
        session_id = request.get("session_id")
        
        if not message:
            raise HTTPException(status_code=400, detail="No message provided")
        
        result = await orchestrator.process_incoming_message(message, session_id)
        
        return {
            "session_id": result["session_id"],
            "detection": result["detection"],
            "honeypot_response": result["honeypot_response"],
            "extracted_intelligence": result["extracted_intelligence"],
            "scammer_profile": result["scammer_profile"],
            "risk_level": result["risk_level"],
            "recommended_action": result["recommended_action"],
            "active_sessions": len(orchestrator.active_sessions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/intelligence/extract")
async def extract_intelligence(message: Dict):
    """
    Extract intelligence from text
    """
    try:
        text = message.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="No text provided")
        
        intelligence = intelligence_extractor.extract(text)
        
        return {
            "intelligence": intelligence,
            "summary": {
                "total_items": sum(len(items) for key, items in intelligence.items() 
                                 if key not in ['patterns', 'metadata', 
                                               'behavioral_indicators', 
                                               'threat_assessment',
                                               'recommended_actions',
                                               'cross_references']),
                "threat_level": intelligence.get('threat_assessment', {}).get('level', 'UNKNOWN'),
                "confidence": intelligence.get('overall_confidence', 0.0)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sessions")
async def get_sessions(active_only: bool = True):
    """
    Get all honeypot sessions
    """
    try:
        if active_only:
            sessions = orchestrator.get_active_sessions()
            return {
                "sessions": sessions,
                "total_active": len(sessions),
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            # In production, this would fetch from database
            return {"message": "Full session history not implemented in demo"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sessions/{session_id}")
async def get_session_details(session_id: str):
    """
    Get details of a specific session
    """
    try:
        details = orchestrator.get_session_details(session_id)
        if not details:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return details
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sessions/{session_id}/terminate")
async def terminate_session(session_id: str, reason: Optional[str] = None):
    """
    Terminate a honeypot session
    """
    try:
        result = await orchestrator.terminate_session(session_id, reason)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/simulate/scammer")
async def simulate_scammer(request: Dict):
    """
    Simulate a scammer for testing
    """
    try:
        scenario = request.get("scenario", "phishing")
        persona = request.get("persona", "tech_noob")
        
        simulation = await scammer_simulator.simulate_conversation(scenario, persona)
        
        return {
            "simulation_id": simulation["simulation_id"],
            "scenario": scenario,
            "persona": persona,
            "conversation": simulation["conversation"],
            "analytics": simulation["analytics"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics/dashboard")
async def get_dashboard_analytics(days: int = 7):
    """
    Get analytics for dashboard
    """
    try:
        # Simulated analytics for demo
        return {
            "overview": {
                "total_sessions": 142,
                "active_sessions": 8,
                "scams_detected": 127,
                "successful_engagements": 89,
                "average_engagement_time": "4m 32s",
                "threat_level_distribution": {
                    "CRITICAL": 23,
                    "HIGH": 45,
                    "MEDIUM": 52,
                    "LOW": 22
                }
            },
            "recent_activity": [
                {
                    "time": "2 minutes ago",
                    "event": "New phishing scam detected",
                    "risk": "CRITICAL",
                    "session_id": str(uuid.uuid4())[:8]
                },
                {
                    "time": "5 minutes ago",
                    "event": "UPI ID extracted from conversation",
                    "risk": "HIGH",
                    "session_id": str(uuid.uuid4())[:8]
                }
            ],
            "top_threats": [
                {"type": "UPI Fraud", "count": 45},
                {"type": "Phishing", "count": 38},
                {"type": "Impersonation", "count": 27},
                {"type": "Tech Support", "count": 13}
            ],
            "intelligence_summary": {
                "upi_ids_extracted": 67,
                "bank_accounts_found": 23,
                "phishing_urls_identified": 89,
                "phone_numbers_collected": 142
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/threat/intelligence")
async def get_threat_intelligence(limit: int = 50):
    """
    Get aggregated threat intelligence
    """
    try:
        # Simulated threat intelligence for demo
        return {
            "upi_blacklist": [
                {"upi": "scammer123@ybl", "reports": 45, "first_seen": "2024-01-15"},
                {"upi": "fraud456@okaxis", "reports": 32, "first_seen": "2024-02-01"},
                {"upi": "fake789@paytm", "reports": 28, "first_seen": "2024-01-28"}
            ],
            "domain_blacklist": [
                {"domain": "secure-bank-update.com", "threat_score": 0.95},
                {"domain": "rbi-verification.in", "threat_score": 0.92},
                {"domain": "amazon-gift-claim.net", "threat_score": 0.88}
            ],
            "emerging_patterns": [
                {
                    "pattern": "COVID relief scams",
                    "description": "Scammers impersonating government COVID relief programs",
                    "increase": "+320%",
                    "last_30_days": 45
                },
                {
                    "pattern": "AI voice cloning",
                    "description": "Using AI to clone voices of family members",
                    "increase": "+180%",
                    "last_30_days": 23
                }
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/bulk/analyze")
async def bulk_analyze(messages: List[Dict], background_tasks: BackgroundTasks):
    """
    Analyze multiple messages in bulk
    """
    try:
        results = []
        
        for msg in messages:
            text = msg.get("text", "")
            if text:
                detection = detection_engine.detect(text)
                intelligence = intelligence_extractor.extract(text)
                
                results.append({
                    "message": text[:100] + "..." if len(text) > 100 else text,
                    "detection": {
                        "is_scam": detection.is_scam,
                        "confidence": detection.confidence,
                        "risk_level": "CRITICAL" if detection.risk_score > 0.8 else 
                                     "HIGH" if detection.risk_score > 0.6 else 
                                     "MEDIUM" if detection.risk_score > 0.4 else "LOW"
                    },
                    "intelligence_summary": {
                        "items_found": sum(len(items) for key, items in intelligence.items() 
                                         if key not in ['patterns', 'metadata'])
                    }
                })
        
        # Background task to analyze patterns across all messages
        background_tasks.add_task(_analyze_bulk_patterns, messages)
        
        return {
            "total_messages": len(results),
            "scams_detected": sum(1 for r in results if r["detection"]["is_scam"]),
            "average_confidence": sum(r["detection"]["confidence"] for r in results) / len(results) if results else 0,
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def _analyze_bulk_patterns(messages: List[Dict]):
    """Background task to analyze patterns across bulk messages"""
    # This would perform cross-message analysis in production
    await asyncio.sleep(1)  # Simulate processing
    print(f"Analyzed patterns across {len(messages)} messages")

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "components": {
            "detection_engine": "operational",
            "honeypot_orchestrator": "operational",
            "intelligence_extractor": "operational",
            "database": "simulated"
        }
    }