import os
from datetime import timedelta

class Config:
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'scamguard-pro-ai-2024-secure')
    SESSION_TIMEOUT = timedelta(minutes=30)
    MAX_CONVERSATION_TURNS = 50
    
    # MongoDB
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/scamguard_pro')
    
    # AI Models
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    SIMILARITY_THRESHOLD = 0.85
    
    # Detection Rules
    SCAM_KEYWORDS = {
        'financial': ['upi', 'bank', 'account', 'money', 'transfer', 'payment', 'refund'],
        'urgency': ['urgent', 'immediate', 'last chance', 'within hours', 'deadline'],
        'authority': ['reserve bank', 'income tax', 'govt', 'police', 'court'],
        'rewards': ['winner', 'prize', 'lottery', 'free', 'cashback', 'reward'],
        'threats': ['block', 'suspend', 'deactivate', 'legal action', 'arrest'],
        'credentials': ['otp', 'password', 'pin', 'cv', 'kyc', 'aadhaar', 'pan']
    }
    
    # Honeypot Personas
    PERSONAS = {
        'tech_noob': {
            'name': 'Ramesh Kumar',
            'age': 58,
            'occupation': 'Retired Bank Clerk',
            'tech_literacy': 'Low',
            'response_delay': (2, 8),  # seconds
            'typos_probability': 0.3,
            'trust_level': 'High'
        },
        'confused_parent': {
            'name': 'Sunita Sharma',
            'age': 45,
            'occupation': 'Housewife',
            'tech_literacy': 'Very Low',
            'response_delay': (3, 12),
            'typos_probability': 0.4,
            'trust_level': 'Very High'
        },
        'greedy_victim': {
            'name': 'Vijay Malhotra',
            'age': 35,
            'occupation': 'Small Business Owner',
            'tech_literacy': 'Medium',
            'response_delay': (1, 5),
            'typos_probability': 0.2,
            'greed_factor': 0.7
        }
    }
    
    # Intelligence Extraction
    UPI_REGEX = r'[\w.\-]+@(?:okaxis|okhdfcbank|okicici|oksbi|paytm|phonepe|gpay|ybl|axl)'
    BANK_ACCOUNT_REGEX = r'\b\d{9,18}\b'
    URL_REGEX = r'(?:https?://)?(?:www\.)?[\w.-]+\.(?:com|in|net|org|info)[/\w.-]*'
    PHONE_REGEX = r'(?:\+91[-\s]?)?[6-9]\d{9}'
    
    # Risk Scoring
    RISK_WEIGHTS = {
        'financial_mention': 0.3,
        'urgency_pressure': 0.25,
        'authority_pretense': 0.2,
        'link_sharing': 0.15,
        'credential_request': 0.1
    }