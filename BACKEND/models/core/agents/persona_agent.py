import random
import asyncio
from typing import List, Dict, Optional
from datetime import datetime

class PersonaAgent:
    """Agent that simulates a specific victim persona"""
    
    def __init__(self, persona_config, global_config, detection_engine):
        self.persona = persona_config
        self.config = global_config
        self.detection_engine = detection_engine
        
        # Conversation memory
        self.memory = {
            'previous_responses': [],
            'extracted_info': {},
            'scammer_promises': [],
            'refusal_count': 0,
            'compliance_level': 0.0
        }
        
        # Response templates for different scenarios
        self.response_templates = self._load_response_templates()
    
    def _load_response_templates(self) -> Dict:
        """Load persona-specific response templates"""
        templates = {
            'initial_confusion': [
                "Hello? Who is this?",
                "I didn't understand. Can you explain?",
                "Is this from bank? I didn't get any message.",
                "My son usually handles these things. Can you tell me more?"
            ],
            'fake_ignorance': [
                "I'm not good with phone. Can you help step by step?",
                "The app is not working. What should I do?",
                "I don't see any option for that. Can you guide?",
                "My phone is old model. Maybe that's why?"
            ],
            'fake_urgency': [
                "Oh no! Is my account blocked? What should I do?",
                "I need it urgently! Please help fast.",
                "My husband will be angry if money is lost. Help!",
                "I have to pay hospital bill today!"
            ],
            'fake_greed': [
                "Really? I won prize? How much is it?",
                "Free iPhone? That's amazing! What do I need to do?",
                "Cashback offer? I shop a lot on Amazon!",
                "No charges at all? That's great!"
            ],
            'delaying_tactics': [
                "Network is slow. Let me try again.",
                "My son is calling. One minute please.",
                "I need to find my glasses. Wait a bit.",
                "Phone battery is low. Let me charge."
            ],
            'info_probing': [
                "Which bank are you from? I have multiple accounts.",
                "Can you send official email? I want to verify.",
                "What is your employee ID? For my records.",
                "Can I call bank customer care to confirm?"
            ]
        }
        
        # Persona-specific variations
        if self.persona['tech_literacy'] == 'Low':
            templates['initial_confusion'].extend([
                "I don't know how to use smartphone properly.",
                "My grandson set up my phone. I don't remember password.",
                "What is UPI? I only use bank branch."
            ])
        
        return templates
    
    async def generate_response(self, scammer_message: str, 
                              conversation_history: List[Dict],
                              detection_result,
                              extracted_intel: Dict) -> str:
        """Generate persona-appropriate response"""
        
        # Analyze scammer's message
        analysis = self._analyze_scammer_message(scammer_message, detection_result)
        
        # Update memory
        self._update_memory(scammer_message, analysis, extracted_intel)
        
        # Determine response strategy
        strategy = self._determine_response_strategy(
            analysis, 
            len(conversation_history),
            self.memory['compliance_level']
        )
        
        # Generate response based on strategy
        response = self._generate_strategic_response(strategy, analysis, extracted_intel)
        
        # Add persona quirks
        response = self._add_persona_quirks(response)
        
        # Add response delay if configured
        if hasattr(self.persona, 'response_delay'):
            delay_range = self.persona.response_delay
            delay = random.uniform(*delay_range)
            await asyncio.sleep(delay)
        
        # Store response in memory
        self.memory['previous_responses'].append({
            'timestamp': datetime.utcnow(),
            'strategy': strategy,
            'response': response
        })
        
        return response
    
    def _analyze_scammer_message(self, message: str, detection_result) -> Dict:
        """Analyze scammer's message for intent and tactics"""
        analysis = {
            'primary_intent': None,
            'requested_action': None,
            'pressure_level': 0.0,
            'trust_building': False,
            'threat_used': False,
            'reward_offered': False
        }
        
        message_lower = message.lower()
        
        # Detect intent
        if any(word in message_lower for word in ['click', 'link', 'open', 'visit']):
            analysis['requested_action'] = 'click_link'
        elif any(word in message_lower for word in ['send', 'transfer', 'pay', 'money']):
            analysis['requested_action'] = 'send_money'
        elif any(word in message_lower for word in ['share', 'tell', 'give', 'number']):
            analysis['requested_action'] = 'share_info'
        elif any(word in message_lower for word in ['call', 'contact', 'phone']):
            analysis['requested_action'] = 'make_call'
        
        # Detect pressure tactics
        urgency_words = ['urgent', 'immediate', 'now', 'quick', 'fast', 'last']
        analysis['pressure_level'] = sum(
            1 for word in urgency_words if word in message_lower
        ) * 0.2
        
        # Detect trust building
        trust_words = ['trust', 'help', 'support', 'care', 'official']
        analysis['trust_building'] = any(
            word in message_lower for word in trust_words
        )
        
        # Detect threats
        threat_words = ['block', 'suspend', 'case', 'police', 'action']
        analysis['threat_used'] = any(
            word in message_lower for word in threat_words
        )
        
        # Detect rewards
        reward_words = ['win', 'prize', 'free', 'cashback', 'reward']
        analysis['reward_offered'] = any(
            word in message_lower for word in reward_words
        )
        
        return analysis
    
    def _update_memory(self, message: str, analysis: Dict, extracted_intel: Dict):
        """Update agent's memory with new information"""
        
        # Track scammer promises
        if analysis['reward_offered']:
            self.memory['scammer_promises'].append('reward')
        
        # Track compliance level
        if analysis['pressure_level'] > 0.5:
            self.memory['compliance_level'] += 0.1
        elif analysis['trust_building']:
            self.memory['compliance_level'] += 0.05
        
        # Store extracted intelligence
        if extracted_intel:
            for key, values in extracted_intel.items():
                if values:
                    if key not in self.memory['extracted_info']:
                        self.memory['extracted_info'][key] = []
                    self.memory['extracted_info'][key].extend(values)
    
    def _determine_response_strategy(self, analysis: Dict, 
                                   conversation_length: int,
                                   compliance_level: float) -> str:
        """Determine the best response strategy"""
        
        if conversation_length == 1:
            return 'initial_confusion'
        
        # Early conversation: Play ignorant
        if conversation_length < 4:
            if analysis['pressure_level'] > 0.6:
                return 'fake_urgency'
            elif analysis['reward_offered']:
                return 'fake_greed'
            else:
                return 'fake_ignorance'
        
        # Mid conversation: Start probing
        if conversation_length < 8:
            if compliance_level > 0.5:
                # Start extracting more info
                return 'info_probing'
            else:
                # Continue playing ignorant
                if random.random() < 0.3:
                    return 'delaying_tactics'
                else:
                    return 'fake_ignorance'
        
        # Late conversation: Vary strategies
        strategies = ['fake_ignorance', 'delaying_tactics', 'info_probing']
        
        # Weight strategies based on analysis
        weights = [0.4, 0.3, 0.3]
        
        if analysis['threat_used']:
            weights = [0.6, 0.2, 0.2]  # More ignorance when threatened
        
        return random.choices(strategies, weights=weights, k=1)[0]
    
    def _generate_strategic_response(self, strategy: str, 
                                   analysis: Dict, 
                                   extracted_intel: Dict) -> str:
        """Generate response based on selected strategy"""
        
        if strategy in self.response_templates:
            template = random.choice(self.response_templates[strategy])
        else:
            template = "I don't understand. Can you explain?"
        
        # Customize based on extracted intelligence
        if strategy == 'info_probing' and extracted_intel:
            # Try to get more specific information
            if 'upi_ids' in extracted_intel and extracted_intel['upi_ids']:
                upi = extracted_intel['upi_ids'][0]
                return f"You said to pay to {upi}. Is this correct UPI ID?"
            elif 'urls' in extracted_intel and extracted_intel['urls']:
                url = extracted_intel['urls'][0]
                return f"You sent link {url}. Is this official website?"
        
        # Add variability based on persona
        if self.persona['tech_literacy'] == 'Very Low':
            # Add more confusion
            confusion_phrases = [
                "But I don't understand... ",
                "My son/daughter usually does this... ",
                "Can you speak in Hindi? "
            ]
            template = random.choice(confusion_phrases) + template
        
        return template
    
    def _add_persona_quirks(self, response: str) -> str:
        """Add persona-specific quirks to the response"""
        
        # Add typos based on persona
        if random.random() < self.persona.get('typos_probability', 0.2):
            response = self._add_typos(response)
        
        # Add hesitation markers
        if self.persona.get('trust_level') == 'High':
            hesitation_phrases = ['Um... ', 'Actually... ', 'I think... ', 'Maybe... ']
            if random.random() < 0.3:
                response = random.choice(hesitation_phrases) + response
        
        # Add polite markers for Indian context
        polite_suffixes = [' ji', ' sir', ' madam']
        if random.random() < 0.4:
            response = response + random.choice(polite_suffixes)
        
        return response
    
    def _add_typos(self, text: str) -> str:
        """Add realistic typos to text"""
        typos = {
            'the': 'teh',
            'this': 'tihs',
            'bank': 'bnak',
            'account': 'acount',
            'money': 'mony',
            'please': 'plese',
            'understand': 'undrestand',
            'mobile': 'moble'
        }
        
        words = text.split()
        for i, word in enumerate(words):
            if word.lower() in typos and random.random() < 0.5:
                words[i] = typos[word.lower()]
        
        # Add missing spaces
        if random.random() < 0.2:
            text = ' '.join(words)
            if len(text) > 10:
                pos = random.randint(5, len(text)-5)
                text = text[:pos] + ' ' + text[pos:]
        
        return ' '.join(words)
    
    def get_memory_summary(self) -> Dict:
        """Get summary of agent's memory"""
        return {
            'persona': self.persona['name'],
            'conversation_count': len(self.memory['previous_responses']),
            'extracted_info_types': list(self.memory['extracted_info'].keys()),
            'scammer_promises': self.memory['scammer_promises'],
            'compliance_level': self.memory['compliance_level'],
            'last_updated': datetime.utcnow()
        }