import random
import asyncio
from typing import Dict, List
from datetime import datetime
import uuid

class ScammerSimulator:
    """Simulates various types of scammers for testing"""
    
    def __init__(self, config):
        self.config = config
        self.scam_scenarios = self._load_scam_scenarios()
        self.response_patterns = self._load_response_patterns()
    
    def _load_scam_scenarios(self) -> Dict:
        """Load different scam scenarios"""
        return {
            'phishing': {
                'name': 'Bank Phishing',
                'opening_lines': [
                    "Your bank account has been compromised. Click link to secure: http://secure-bank-update.com",
                    "URGENT: Your debit card will be blocked. Verify here: https://card-verification.in",
                    "Bank security alert: Unusual login detected. Secure account now: bank-secure-login.net"
                ],
                'goals': ['get_click', 'get_credentials', 'get_otp'],
                'pressure_level': 'high'
            },
            'upi_fraud': {
                'name': 'UPI Money Request',
                'opening_lines': [
                    "You have received Rs. 25,000 from Govt scheme. Pay Rs. 99 to claim: sendto@scammer.upi",
                    "Congratulations! You won iPhone 15. Pay shipping fee Rs. 499 to: winnerprize@okaxis",
                    "Tax refund of Rs. 12,500 approved. Pay processing fee Rs. 199: refund@ybl"
                ],
                'goals': ['get_money', 'get_upi_pin'],
                'pressure_level': 'medium'
            },
            'impersonation': {
                'name': 'Authority Impersonation',
                'opening_lines': [
                    "This is Income Tax Dept. You have tax dues of Rs. 85,000. Pay immediately or face arrest.",
                    "Police Cyber Crime cell here. Your Aadhaar linked to fraud case. Call immediately: 9876543210",
                    "RBI notification: Your PAN needs KYC update or account will be frozen. Update now."
                ],
                'goals': ['create_fear', 'get_money', 'get_personal_info'],
                'pressure_level': 'very_high'
            },
            'tech_support': {
                'name': 'Tech Support Scam',
                'opening_lines': [
                    "Microsoft Windows Alert: Virus detected in your PC. Call support: 1800-123-4567",
                    "Your WiFi has been hacked. All data is at risk. Install security now: secure-wifi-app.com",
                    "Amazon Prime account hacked. Multiple orders placed. Call to cancel: 0124-678900"
                ],
                'goals': ['remote_access', 'subscription_fee', 'gift_cards'],
                'pressure_level': 'medium'
            }
        }
    
    def _load_response_patterns(self) -> Dict:
        """Load scammer response patterns based on victim reactions"""
        return {
            'initial_resistance': [
                "This is 100% genuine. Many people have already claimed.",
                "Don't worry sir/madam. This is official process only.",
                "I am government officer. You can trust me."
            ],
            'delay_tactics': [
                "Please do it now. Offer closing in 30 minutes.",
                "Why wasting time? Your account is at risk.",
                "Last chance only. After this, we cannot help."
            ],
            'increased_pressure': [
                "If you don't act now, your account will be permanently blocked.",
                "Police case will be filed in your name.",
                "Your family will face problems because of your negligence."
            ],
            'fake_reassurance': [
                "Many senior citizens have successfully completed this.",
                "Your money is 100% safe with government guarantee.",
                "This is standard procedure for all bank customers."
            ],
            'information_request': [
                "What is your date of birth for verification?",
                "Share last 4 digits of your Aadhaar card.",
                "Which bank account do you use most?"
            ]
        }
    
    async def simulate_conversation(self, scenario_type: str, persona_type: str, 
                                  max_turns: int = 10) -> Dict:
        """Simulate a conversation between scammer and honeypot"""
        scenario = self.scam_scenarios[scenario_type]
        conversation = []
        
        # Opening message
        opening = random.choice(scenario['opening_lines'])
        conversation.append({
            'sender': 'scammer',
            'message': opening,
            'turn': 1,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Simulate conversation
        for turn in range(2, max_turns + 1):
            await asyncio.sleep(random.uniform(1, 3))  # Simulate response time
            
            # Get victim's last message
            last_victim_msg = None
            for msg in reversed(conversation):
                if msg['sender'] == 'honeypot':
                    last_victim_msg = msg['message']
                    break
            
            # Generate scammer response
            scammer_response = self._generate_scammer_response(
                last_victim_msg, scenario, turn
            )
            
            conversation.append({
                'sender': 'scammer',
                'message': scammer_response,
                'turn': turn,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            # Generate honeypot response (simulated)
            honeypot_response = self._simulate_honeypot_response(
                scammer_response, persona_type, turn
            )
            
            conversation.append({
                'sender': 'honeypot',
                'message': honeypot_response,
                'turn': turn + 0.5,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            # Randomly end conversation
            if turn > 5 and random.random() < 0.3:
                break
        
        # Analyze conversation
        analytics = self._analyze_conversation(conversation, scenario)
        
        return {
            'simulation_id': str(uuid.uuid4()),
            'scenario': scenario['name'],
            'persona': persona_type,
            'conversation': conversation,
            'analytics': analytics,
            'total_turns': len([m for m in conversation if m['sender'] == 'scammer'])
        }
    
    def _generate_scammer_response(self, victim_message: str, scenario: Dict, turn: int) -> str:
        """Generate scammer response based on victim's message"""
        if turn == 1:
            return random.choice(scenario['opening_lines'])
        
        if victim_message is None:
            return random.choice(self.response_patterns['initial_resistance'])
        
        # Analyze victim's message
        victim_lower = victim_message.lower()
        
        if any(word in victim_lower for word in ['doubt', 'suspect', 'fake', 'scam']):
            # Victim is suspicious
            return random.choice(self.response_patterns['fake_reassurance'])
        
        elif any(word in victim_lower for word in ['wait', 'later', 'tomorrow', 'busy']):
            # Victim is delaying
            if turn > 3:
                return random.choice(self.response_patterns['increased_pressure'])
            else:
                return random.choice(self.response_patterns['delay_tactics'])
        
        elif any(word in victim_lower for word in ['how', 'what', 'where', 'why']):
            # Victim is asking questions
            return random.choice(self.response_patterns['information_request'])
        
        elif any(word in victim_lower for word in ['ok', 'yes', 'ready', 'do']):
            # Victim is compliant
            if 'upi' in victim_lower:
                return "Great! Send payment to scammer123@ybl and share screenshot."
            elif 'link' in victim_lower:
                return "Click here: http://fake-bank-verify.com and login with your credentials."
            else:
                return "Please share your mobile number for OTP verification."
        
        else:
            # Default response
            responses = []
            for pattern in self.response_patterns.values():
                responses.extend(pattern)
            return random.choice(responses)
    
    def _simulate_honeypot_response(self, scammer_message: str, persona_type: str, turn: int) -> str:
        """Simulate honeypot response based on persona"""
        persona_responses = {
            'tech_noob': [
                "I don't understand technology much. Can you explain?",
                "My son usually helps with these things. Is it urgent?",
                "Which bank are you from? I have account in SBI.",
                "I am not good with smartphone. Can we do tomorrow?"
            ],
            'confused_parent': [
                "I didn't get any message from bank. Are you sure?",
                "My husband handles money matters. Let me ask him.",
                "I am afraid of online things. Is it safe?",
                "Can you send SMS? I don't check messages often."
            ],
            'greedy_victim': [
                "Really? How much money will I get?",
                "iPhone free? What model?",
                "No charges at all? That's amazing!",
                "When will I receive the prize?"
            ]
        }
        
        responses = persona_responses.get(persona_type, persona_responses['tech_noob'])
        
        # Vary responses based on turn
        if turn < 3:
            # Initial confusion
            return random.choice(responses[:2])
        elif turn < 6:
            # Mid conversation - mix of confusion and interest
            return random.choice(responses)
        else:
            # Late conversation - more specific responses
            if 'upi' in scammer_message.lower():
                return "Okay, I will send money. What is the UPI ID?"
            elif 'link' in scammer_message.lower():
                return "I clicked but website is not opening. What to do?"
            else:
                return random.choice(responses[-2:])
    
    def _analyze_conversation(self, conversation: List[Dict], scenario: Dict) -> Dict:
        """Analyze the simulated conversation"""
        scammer_messages = [m['message'] for m in conversation if m['sender'] == 'scammer']
        honeypot_messages = [m['message'] for m in conversation if m['sender'] == 'honeypot']
        
        # Extract tactics used
        tactics = []
        all_text = ' '.join(scammer_messages).lower()
        
        if any(word in all_text for word in ['urgent', 'immediate', 'now']):
            tactics.append('urgency')
        
        if any(word in all_text for word in ['bank', 'govt', 'police', 'rbi']):
            tactics.append('impersonation')
        
        if any(word in all_text for word in ['click', 'link', 'website']):
            tactics.append('phishing')
        
        if any(word in all_text for word in ['fee', 'pay', 'money', 'send']):
            tactics.append('financial_request')
        
        # Calculate pressure escalation
        early_pressure = sum(1 for word in ['urgent', 'now', 'quick'] 
                           if word in ' '.join(scammer_messages[:2]).lower())
        late_pressure = sum(1 for word in ['urgent', 'now', 'quick'] 
                          if word in ' '.join(scammer_messages[-2:]).lower())
        
        pressure_escalation = late_pressure > early_pressure
        
        return {
            'total_messages': len(conversation),
            'scammer_messages': len(scammer_messages),
            'honeypot_messages': len(honeypot_messages),
            'tactics_used': tactics,
            'pressure_escalation': pressure_escalation,
            'scenario_goals': scenario['goals'],
            'estimated_success_probability': random.uniform(0.2, 0.8)
        }