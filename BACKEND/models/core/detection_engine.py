import re
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass
from collections import Counter
import spacy
from sentence_transformers import SentenceTransformer, util

@dataclass
class DetectionResult:
    is_scam: bool
    confidence: float
    tactics: List[str]
    risk_score: float
    indicators: List[str]
    explanation: str

class AdvancedDetectionEngine:
    def __init__(self, config):
        self.config = config
        self.nlp = spacy.load("en_core_web_sm")
        self.embedder = SentenceTransformer(config.EMBEDDING_MODEL)
        
        # Known scam patterns database (in production, this would be in DB)
        self.known_scam_patterns = [
            "Your account has been compromised",
            "Click this link to verify your identity",
            "You have won a lottery",
            "Pay small fee to receive large amount",
            "This is your last warning",
            "Urgent action required",
            "Government authority calling"
        ]
        
        # Pre-compute embeddings for known patterns
        self.pattern_embeddings = self.embedder.encode(self.known_scam_patterns)
    
    def detect(self, message: str) -> DetectionResult:
        """Multi-layered scam detection with AI reasoning"""
        
        # Layer 1: Rule-based keyword matching
        keyword_results = self._keyword_detection(message)
        
        # Layer 2: Semantic similarity with known scams
        semantic_results = self._semantic_detection(message)
        
        # Layer 3: Linguistic pattern analysis
        linguistic_results = self._linguistic_analysis(message)
        
        # Layer 4: Contextual anomaly detection
        contextual_results = self._contextual_analysis(message)
        
        # Combine all detections
        combined_confidence = self._combine_detections(
            keyword_results, semantic_results, 
            linguistic_results, contextual_results
        )
        
        # Extract tactics
        tactics = self._identify_tactics(message)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(
            message, tactics, combined_confidence
        )
        
        # Generate explanation
        explanation = self._generate_explanation(
            keyword_results, semantic_results, 
            tactics, risk_score
        )
        
        return DetectionResult(
            is_scam=combined_confidence > 0.6,
            confidence=combined_confidence,
            tactics=tactics,
            risk_score=risk_score,
            indicators=self._extract_indicators(message),
            explanation=explanation
        )
    
    def _keyword_detection(self, message: str) -> Dict:
        """Enhanced keyword detection with weighting"""
        results = {
            'score': 0,
            'matches': [],
            'categories': set()
        }
        
        message_lower = message.lower()
        
        for category, keywords in self.config.SCAM_KEYWORDS.items():
            matches = [kw for kw in keywords if kw in message_lower]
            if matches:
                results['matches'].extend(matches)
                results['categories'].add(category)
                # Weight based on category importance
                weights = {
                    'financial': 0.3,
                    'urgency': 0.25,
                    'threats': 0.2,
                    'credentials': 0.15,
                    'authority': 0.1
                }
                results['score'] += weights.get(category, 0.1) * len(matches)
        
        return results
    
    def _semantic_detection(self, message: str) -> Dict:
        """AI-powered semantic similarity detection"""
        message_embedding = self.embedder.encode([message])[0]
        
        # Calculate similarity with known scam patterns
        similarities = util.cos_sim(message_embedding, self.pattern_embeddings)[0]
        max_similarity = float(torch.max(similarities)) if similarities.numel() > 0 else 0
        
        return {
            'similarity_score': max_similarity,
            'closest_pattern': self.known_scam_patterns[
                torch.argmax(similarities).item()
            ] if similarities.numel() > 0 else None
        }
    
    def _linguistic_analysis(self, message: str) -> Dict:
        """Analyze linguistic patterns characteristic of scams"""
        doc = self.nlp(message)
        
        # Check for urgency markers
        urgency_indicators = 0
        for token in doc:
            if token.tag_ in ['JJR', 'JJS', 'RB'] and token.text in ['urgent', 'immediate', 'now']:
                urgency_indicators += 1
        
        # Check for imperative mood (commands)
        imperative_count = sum(1 for token in doc if token.dep_ == 'ROOT' and token.tag_ == 'VB')
        
        # Check for excessive punctuation
        exclamation_count = message.count('!')
        question_count = message.count('?')
        
        return {
            'urgency_score': min(urgency_indicators / 3, 1.0),
            'imperative_score': min(imperative_count / 2, 1.0),
            'punctuation_intensity': min((exclamation_count + question_count) / 5, 1.0)
        }
    
    def _contextual_analysis(self, message: str) -> Dict:
        """Analyze contextual anomalies"""
        # Check for unusual character patterns
        unusual_chars = len(re.findall(r'[^\w\s.,!?@-]', message))
        char_diversity = len(set(message.lower())) / len(message) if message else 0
        
        # Check for mixed languages (common in Indian scams)
        hindi_chars = len(re.findall(r'[\u0900-\u097F]', message))
        mixed_language = hindi_chars > 0 and len(message) > 10
        
        return {
            'unusual_char_score': min(unusual_chars / 10, 1.0),
            'char_diversity': char_diversity,
            'mixed_language': mixed_language
        }
    
    def _identify_tactics(self, message: str) -> List[str]:
        """Identify specific scam tactics being used"""
        tactics = []
        message_lower = message.lower()
        
        tactic_patterns = {
            'phishing': ['click', 'link', 'verify', 'login'],
            'impersonation': ['bank', 'govt', 'police', 'income tax'],
            'urgency': ['urgent', 'immediate', 'last chance', 'hours'],
            'reward': ['won', 'prize', 'lottery', 'reward'],
            'tech_support': ['virus', 'hacked', 'technical', 'support']
        }
        
        for tactic, patterns in tactic_patterns.items():
            if any(pattern in message_lower for pattern in patterns):
                tactics.append(tactic)
        
        return tactics
    
    def _calculate_risk_score(self, message: str, tactics: List[str], confidence: float) -> float:
        """Calculate comprehensive risk score"""
        base_score = confidence * 0.6
        
        # Tactics multiplier
        tactics_multiplier = 1.0
        if 'phishing' in tactics:
            tactics_multiplier *= 1.3
        if 'impersonation' in tactics:
            tactics_multiplier *= 1.4
        
        # Content-based risk
        content_risk = 0
        if re.search(r'http[s]?://', message):
            content_risk += 0.2
        if re.search(r'\d{9,18}', message):  # Possible account number
            content_risk += 0.15
        
        # Urgency risk
        urgency_words = ['urgent', 'immediate', 'now', 'quick', 'fast']
        urgency_risk = sum(1 for word in urgency_words if word in message.lower()) * 0.05
        
        return min((base_score * tactics_multiplier) + content_risk + urgency_risk, 1.0)
    
    def _combine_detections(self, *detection_results) -> float:
        """Combine multiple detection methods with weighted average"""
        weights = {
            'keyword': 0.35,
            'semantic': 0.30,
            'linguistic': 0.20,
            'contextual': 0.15
        }
        
        scores = [
            detection_results[0]['score'],  # keyword
            detection_results[1]['similarity_score'],  # semantic
            (detection_results[2]['urgency_score'] + 
             detection_results[2]['imperative_score']) / 2,  # linguistic
            detection_results[3]['unusual_char_score']  # contextual
        ]
        
        return sum(w * s for w, s in zip(weights.values(), scores))
    
    def _extract_indicators(self, message: str) -> List[str]:
        """Extract specific scam indicators"""
        indicators = []
        
        # Financial indicators
        if any(word in message.lower() for word in ['upi', 'bank', 'account', 'money']):
            indicators.append("Financial transaction request")
        
        # Urgency indicators
        if any(word in message.lower() for word in ['urgent', 'immediate', 'hours']):
            indicators.append("Creates false urgency")
        
        # Authority indicators
        if any(word in message.lower() for word in ['govt', 'police', 'court', 'rbi']):
            indicators.append("False authority claim")
        
        return indicators
    
    def _generate_explanation(self, keyword_results, semantic_results, tactics, risk_score) -> str:
        """Generate human-readable explanation"""
        explanations = []
        
        if keyword_results['matches']:
            explanations.append(f"Detected scam keywords: {', '.join(keyword_results['matches'][:3])}")
        
        if semantic_results['similarity_score'] > 0.7:
            explanations.append(f"Similar to known scam pattern: '{semantic_results['closest_pattern'][:50]}...'")
        
        if tactics:
            explanations.append(f"Employed tactics: {', '.join(tactics)}")
        
        if risk_score > 0.8:
            explanations.append("High risk score indicates sophisticated scam attempt")
        
        return " | ".join(explanations) if explanations else "No clear scam indicators detected"