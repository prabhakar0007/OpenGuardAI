import asyncio
import random
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import uuid

class HoneypotOrchestrator:
    """Master controller for honeypot operations"""
    
    def __init__(self, config, detection_engine, intelligence_extractor):
        self.config = config
        self.detection_engine = detection_engine
        self.intelligence_extractor = intelligence_extractor
        self.active_sessions = {}
        self.persona_agents = {}
        self.intelligence_miners = {}
        
        # Conversation memory
        self.conversation_memory = {}
        self.scammer_profiles = {}
        
        # Initialize agents
        self._initialize_agents()
    
    def _initialize_agents(self):
        """Initialize all specialized agents"""
        from .persona_agent import PersonaAgent
        from .intelligence_miner import IntelligenceMiner
        from .scammer_profiler import ScammerProfiler
        
        # Create persona agents for each persona type
        for persona_name, persona_config in self.config.PERSONAS.items():
            self.persona_agents[persona_name] = PersonaAgent(
                persona_config, 
                self.config,
                self.detection_engine
            )
        
        # Create intelligence miners
        self.intelligence_miners['basic'] = IntelligenceMiner(self.config)
        self.intelligence_miners['advanced'] = IntelligenceMiner(
            self.config, 
            advanced_mode=True
        )
        
        # Create scammer profiler
        self.scammer_profiler = ScammerProfiler(self.config)
    
    async def process_incoming_message(self, message: str, session_id: Optional[str] = None) -> Dict:
        """Main entry point for scam detection and honeypot activation"""
        
        # Step 1: Detect scam
        detection_result = self.detection_engine.detect(message)
        
        # Step 2: Extract intelligence immediately
        extracted_intel = self.intelligence_miners['advanced'].extract(message)
        
        # Step 3: Create or retrieve session
        if not session_id:
            session_id = str(uuid.uuid4())
            session = self._create_new_session(message, detection_result)
            self.active_sessions[session_id] = session
        else:
            session = self.active_sessions.get(session_id)
            if session:
                self._update_session(session, message)
        
        # Step 4: Activate honeypot if scam detected
        response = None
        if detection_result.is_scam:
            response = await self._activate_honeypot(
                session_id, message, detection_result, extracted_intel
            )
            
            # Update session with response
            session['conversation_log'].append({
                'text': response,
                'sender': 'honeypot',
                'timestamp': datetime.utcnow()
            })
        
        # Step 5: Profile scammer
        scammer_profile = self.scammer_profiler.profile(
            message, 
            detection_result, 
            extracted_intel
        )
        
        return {
            'session_id': session_id,
            'detection': detection_result,
            'extracted_intelligence': extracted_intel,
            'scammer_profile': scammer_profile,
            'honeypot_response': response,
            'risk_level': detection_result.risk_level,
            'recommended_action': self._get_recommended_action(detection_result)
        }
    
    def _create_new_session(self, initial_message: str, detection_result) -> Dict:
        """Create a new honeypot session"""
        return {
            'session_id': str(uuid.uuid4()),
            'initial_message': initial_message,
            'detection_result': detection_result,
            'conversation_log': [{
                'text': initial_message,
                'sender': 'scammer',
                'timestamp': datetime.utcnow()
            }],
            'extracted_intelligence': [],
            'honeypot_active': False,
            'persona_selected': None,
            'engagement_score': 0.0,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
    
    async def _activate_honeypot(self, session_id: str, message: str, 
                               detection_result, extracted_intel) -> str:
        """Activate appropriate honeypot persona"""
        session = self.active_sessions[session_id]
        
        # Select persona based on scam type
        persona_name = self._select_persona(detection_result, extracted_intel)
        session['persona_selected'] = persona_name
        
        # Get persona agent
        persona_agent = self.persona_agents[persona_name]
        
        # Generate response
        response = await persona_agent.generate_response(
            message, 
            session['conversation_log'],
            detection_result,
            extracted_intel
        )
        
        # Update engagement score
        session['engagement_score'] = self._calculate_engagement_score(
            session, response
        )
        
        session['honeypot_active'] = True
        session['updated_at'] = datetime.utcnow()
        
        return response
    
    def _select_persona(self, detection_result, extracted_intel) -> str:
        """Select the most appropriate honeypot persona"""
        tactics = detection_result.tactics
        
        if 'impersonation' in tactics:
            return 'tech_noob'  # Easily fooled by authority
        elif 'reward' in tactics:
            return 'greedy_victim'  # Tempted by rewards
        else:
            return 'confused_parent'  # Default vulnerable persona
    
    def _calculate_engagement_score(self, session, response) -> float:
        """Calculate how well the honeypot is engaging the scammer"""
        score = 0.0
        
        # Base score for activation
        score += 0.3
        
        # Score based on conversation length
        if len(session['conversation_log']) > 5:
            score += 0.2
        
        # Score based on intelligence extraction
        if session.get('extracted_intelligence'):
            intel_score = min(
                len(session['extracted_intelligence']) * 0.1, 
                0.5
            )
            score += intel_score
        
        return min(score, 1.0)
    
    def _update_session(self, session: Dict, new_message: str):
        """Update session with new message"""
        session['conversation_log'].append({
            'text': new_message,
            'sender': 'scammer',
            'timestamp': datetime.utcnow()
        })
        session['updated_at'] = datetime.utcnow()
    
    def _get_recommended_action(self, detection_result):
        """Get recommended action based on risk"""
        if detection_result.risk_score >= 0.8:
            return "IMMEDIATE_HONEYPOT_ACTIVATION"
        elif detection_result.risk_score >= 0.6:
            return "ENGAGE_AND_MONITOR"
        elif detection_result.risk_score >= 0.4:
            return "PASSIVE_MONITORING"
        else:
            return "OBSERVE_ONLY"
    
    async def terminate_session(self, session_id: str, reason: str = "manual_termination"):
        """Gracefully terminate a honeypot session"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            session['terminated_at'] = datetime.utcnow()
            session['termination_reason'] = reason
            
            # Extract final intelligence
            final_intel = await self._extract_final_intelligence(session)
            session['final_intelligence'] = final_intel
            
            # Archive session
            await self._archive_session(session)
            
            # Remove from active sessions
            del self.active_sessions[session_id]
            
            return {
                'status': 'terminated',
                'session_id': session_id,
                'duration': (datetime.utcnow() - session['created_at']).total_seconds(),
                'total_messages': len(session['conversation_log']),
                'extracted_intelligence': final_intel
            }
        
        return {'status': 'session_not_found'}
    
    async def _extract_final_intelligence(self, session: Dict) -> Dict:
        """Extract comprehensive intelligence from entire conversation"""
        all_messages = [msg['text'] for msg in session['conversation_log']]
        full_conversation = " ".join(all_messages)
        
        # Use advanced intelligence miner
        intel_miner = self.intelligence_miners['advanced']
        extracted = intel_miner.extract(full_conversation)
        
        # Add behavioral analysis
        behavioral_patterns = self._analyze_behavioral_patterns(session['conversation_log'])
        extracted['behavioral_patterns'] = behavioral_patterns
        
        return extracted
    
    def _analyze_behavioral_patterns(self, conversation_log: List[Dict]) -> Dict:
        """Analyze scammer's behavioral patterns"""
        messages = [msg['text'] for msg in conversation_log if msg['sender'] == 'scammer']
        
        patterns = {
            'response_time_variation': self._calculate_response_time_variation(conversation_log),
            'message_length_trend': self._analyze_message_length_trend(messages),
            'urgency_escalation': self._detect_urgency_escalation(messages),
            'persistence_level': len(messages) / 10  # Normalized persistence score
        }
        
        return patterns
    
    def _calculate_response_time_variation(self, conversation_log: List[Dict]) -> float:
        """Calculate variation in response times"""
        if len(conversation_log) < 3:
            return 0.0
        
        response_times = []
        for i in range(1, len(conversation_log)):
            if conversation_log[i]['sender'] == 'scammer':
                time_diff = (
                    conversation_log[i]['timestamp'] - 
                    conversation_log[i-1]['timestamp']
                ).total_seconds()
                response_times.append(time_diff)
        
        if len(response_times) < 2:
            return 0.0
        
        # Calculate coefficient of variation
        mean_time = sum(response_times) / len(response_times)
        variance = sum((t - mean_time) ** 2 for t in response_times) / len(response_times)
        
        return variance / mean_time if mean_time > 0 else 0.0
    
    def _analyze_message_length_trend(self, messages: List[str]) -> str:
        """Analyze trend in message lengths"""
        if len(messages) < 3:
            return "insufficient_data"
        
        lengths = [len(msg) for msg in messages]
        
        # Simple trend detection
        if lengths[-1] > lengths[0] * 1.5:
            return "increasing"
        elif lengths[-1] < lengths[0] * 0.5:
            return "decreasing"
        else:
            return "stable"
    
    def _detect_urgency_escalation(self, messages: List[str]) -> bool:
        """Detect if scammer is escalating urgency"""
        if len(messages) < 2:
            return False
        
        urgency_keywords = ['urgent', 'now', 'quick', 'fast', 'immediate', 'last']
        
        early_urgency = sum(1 for kw in urgency_keywords if kw in messages[0].lower())
        late_urgency = sum(1 for kw in urgency_keywords if kw in messages[-1].lower())
        
        return late_urgency > early_urgency
    
    async def _archive_session(self, session: Dict):
        """Archive session to database"""
        # In production, this would save to MongoDB
        archived_session = {
            **session,
            'archived_at': datetime.utcnow(),
            'analytics': self._generate_session_analytics(session)
        }
        
        # Save to database (placeholder)
        # await database.save_session(archived_session)
        
        return archived_session
    
    def _generate_session_analytics(self, session: Dict) -> Dict:
        """Generate analytics for the session"""
        total_messages = len(session['conversation_log'])
        scammer_messages = [m for m in session['conversation_log'] if m['sender'] == 'scammer']
        
        return {
            'total_messages': total_messages,
            'scammer_messages': len(scammer_messages),
            'honeypot_messages': total_messages - len(scammer_messages),
            'engagement_duration': (
                session.get('terminated_at', datetime.utcnow()) - 
                session['created_at']
            ).total_seconds(),
            'avg_response_time': self._calculate_average_response_time(session['conversation_log']),
            'intelligence_items': len(session.get('extracted_intelligence', [])),
            'success_score': session.get('engagement_score', 0.0)
        }
    
    def _calculate_average_response_time(self, conversation_log: List[Dict]) -> float:
        """Calculate average response time"""
        response_times = []
        
        for i in range(1, len(conversation_log)):
            time_diff = (
                conversation_log[i]['timestamp'] - 
                conversation_log[i-1]['timestamp']
            ).total_seconds()
            response_times.append(time_diff)
        
        return sum(response_times) / len(response_times) if response_times else 0.0
    
    def get_active_sessions(self) -> List[Dict]:
        """Get all active honeypot sessions"""
        return [
            {
                'session_id': sid,
                'persona': session['persona_selected'],
                'engagement_score': session['engagement_score'],
                'message_count': len(session['conversation_log']),
                'duration': (datetime.utcnow() - session['created_at']).total_seconds(),
                'risk_level': session['detection_result'].risk_level
            }
            for sid, session in self.active_sessions.items()
        ]
    
    def get_session_details(self, session_id: str) -> Optional[Dict]:
        """Get detailed information about a specific session"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            return {
                'session_id': session_id,
                'details': session,
                'conversation_preview': session['conversation_log'][-5:],  # Last 5 messages
                'intelligence_summary': session.get('extracted_intelligence', []),
                'scammer_profile': self.scammer_profiler.get_profile(session_id)
            }
        return None