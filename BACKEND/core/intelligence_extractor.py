import re
import hashlib
from typing import Dict, List, Set
import tldextract
from urllib.parse import urlparse, parse_qs

class AdvancedIntelligenceExtractor:
    """Extracts and validates intelligence from scam communications"""
    
    def __init__(self, config):
        self.config = config
        self.compiled_patterns = self._compile_patterns()
        
        # Known scam infrastructure databases (simulated)
        self.known_scam_urls = set()
        self.known_upi_ids = set()
        self.known_phone_numbers = set()
    
    def _compile_patterns(self) -> Dict:
        """Compile regex patterns for intelligence extraction"""
        return {
            'upi': re.compile(self.config.UPI_REGEX, re.IGNORECASE),
            'bank_account': re.compile(self.config.BANK_ACCOUNT_REGEX),
            'url': re.compile(self.config.URL_REGEX, re.IGNORECASE),
            'phone': re.compile(self.config.PHONE_REGEX),
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'crypto_wallet': re.compile(r'\b(?:0x)?[a-fA-F0-9]{40}\b'),
            'ip_address': re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'),
            'whatsapp_link': re.compile(r'wa\.me/\+\d+', re.IGNORECASE),
            'telegram_link': re.compile(r't\.me/[A-Za-z0-9_]+', re.IGNORECASE)
        }
    
    def extract(self, text: str) -> Dict:
        """Extract all intelligence from text"""
        extracted = {
            'upi_ids': self._extract_upi_ids(text),
            'bank_accounts': self._extract_bank_accounts(text),
            'urls': self._extract_and_analyze_urls(text),
            'phone_numbers': self._extract_phone_numbers(text),
            'email_addresses': self._extract_emails(text),
            'cryptocurrency_wallets': self._extract_crypto_wallets(text),
            'ip_addresses': self._extract_ip_addresses(text),
            'social_links': self._extract_social_links(text),
            'patterns': self._extract_patterns(text),
            'metadata': self._extract_metadata(text)
        }
        
        # Validate and score extracted intelligence
        validated = self._validate_intelligence(extracted)
        
        # Enrich with additional analysis
        enriched = self._enrich_intelligence(validated, text)
        
        return enriched
    
    def _extract_upi_ids(self, text: str) -> List[Dict]:
        """Extract and validate UPI IDs"""
        matches = self.compiled_patterns['upi'].findall(text)
        upi_details = []
        
        for upi in matches:
            # Validate UPI format
            if self._validate_upi_format(upi):
                details = {
                    'upi_id': upi,
                    'provider': self._identify_upi_provider(upi),
                    'is_known_scam': upi.lower() in self.known_upi_ids,
                    'hash': self._hash_sensitive_data(upi),
                    'context': self._extract_context(text, upi)
                }
                upi_details.append(details)
        
        return upi_details
    
    def _validate_upi_format(self, upi: str) -> bool:
        """Validate UPI ID format"""
        # Basic validation
        if '@' not in upi:
            return False
        
        # Check for common UPI providers
        providers = ['okaxis', 'okhdfcbank', 'okicici', 'oksbi', 
                    'paytm', 'phonepe', 'gpay', 'ybl', 'axl']
        
        domain = upi.split('@')[-1].lower()
        return any(provider in domain for provider in providers)
    
    def _identify_upi_provider(self, upi: str) -> str:
        """Identify UPI payment service provider"""
        domain = upi.split('@')[-1].lower()
        
        provider_map = {
            'okaxis': 'Axis Bank',
            'okhdfcbank': 'HDFC Bank',
            'okicici': 'ICICI Bank',
            'oksbi': 'SBI',
            'paytm': 'Paytm',
            'phonepe': 'PhonePe',
            'gpay': 'Google Pay',
            'ybl': 'Yes Bank',
            'axl': 'Bank of Baroda'
        }
        
        for key, provider in provider_map.items():
            if key in domain:
                return provider
        
        return 'Unknown'
    
    def _extract_bank_accounts(self, text: str) -> List[Dict]:
        """Extract and validate bank account numbers"""
        matches = self.compiled_patterns['bank_account'].findall(text)
        accounts = []
        
        for account in matches:
            # Basic validation (Indian account numbers are usually 9-18 digits)
            if 9 <= len(account) <= 18:
                details = {
                    'account_number': account,
                    'hash': self._hash_sensitive_data(account),
                    'length': len(account),
                    'context': self._extract_context(text, account),
                    'validation_score': self._validate_account_number(account)
                }
                accounts.append(details)
        
        return accounts
    
    def _validate_account_number(self, account: str) -> float:
        """Simple validation score for account numbers"""
        score = 0.0
        
        # Check for common patterns
        if account.startswith('0'):
            score -= 0.2  # Less likely to start with 0
        
        # Check for sequential digits (suspicious)
        sequential_count = 0
        for i in range(len(account) - 1):
            if int(account[i]) + 1 == int(account[i + 1]):
                sequential_count += 1
        
        if sequential_count > 3:
            score -= 0.3
        
        # Check for repeated digits (also suspicious)
        from collections import Counter
        digit_counts = Counter(account)
        if max(digit_counts.values()) > len(account) * 0.4:
            score -= 0.2
        
        return max(score, 0.0)
    
    def _extract_and_analyze_urls(self, text: str) -> List[Dict]:
        """Extract and analyze URLs for phishing indicators"""
        matches = self.compiled_patterns['url'].findall(text)
        url_details = []
        
        for url in matches:
            # Normalize URL
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url
            
            try:
                parsed = urlparse(url)
                extracted_info = tldextract.extract(url)
                
                details = {
                    'original_url': url,
                    'hash': self._hash_sensitive_data(url),
                    'domain': extracted_info.domain,
                    'suffix': extracted_info.suffix,
                    'full_domain': f"{extracted_info.domain}.{extracted_info.suffix}",
                    'path': parsed.path,
                    'query_params': parse_qs(parsed.query),
                    'phishing_indicators': self._analyze_url_for_phishing(url),
                    'is_known_scam': url in self.known_scam_urls,
                    'creation_date_estimate': self._estimate_domain_age(extracted_info.domain),
                    'context': self._extract_context(text, url)
                }
                
                url_details.append(details)
            except:
                # If URL parsing fails, store basic info
                url_details.append({
                    'original_url': url,
                    'hash': self._hash_sensitive_data(url),
                    'phishing_indicators': ['parsing_failed'],
                    'context': self._extract_context(text, url)
                })
        
        return url_details
    
    def _analyze_url_for_phishing(self, url: str) -> List[str]:
        """Analyze URL for phishing indicators"""
        indicators = []
        
        # Check for suspicious TLDs
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top']
        if any(url.endswith(tld) for tld in suspicious_tlds):
            indicators.append('suspicious_tld')
        
        # Check for IP address in URL
        if re.search(r'\d+\.\d+\.\d+\.\d+', url):
            indicators.append('ip_address_in_url')
        
        # Check for excessive subdomains
        if url.count('.') > 4:
            indicators.append('excessive_subdomains')
        
        # Check for brand impersonation
        brands = ['amazon', 'paypal', 'google', 'microsoft', 'bank', 'rbi', 'gov']
        domain = url.lower()
        for brand in brands:
            if brand in domain and not any(
                f".{brand}." in domain or domain.endswith(f".{brand}")
                for ext in ['.com', '.in', '.org', '.net']
            ):
                indicators.append(f'possible_{brand}_impersonation')
        
        # Check for URL shorteners
        shorteners = ['bit.ly', 'tinyurl', 'goo.gl', 'ow.ly', 'is.gd']
        if any(shortener in url for shortener in shorteners):
            indicators.append('url_shortener_used')
        
        # Check for @ symbol (trick users)
        if '@' in url:
            indicators.append('at_symbol_in_url')
        
        # Check for hexadecimal encoding
        if '%' in url:
            indicators.append('encoded_characters')
        
        return indicators
    
    def _estimate_domain_age(self, domain: str) -> str:
        """Estimate domain age based on patterns (simulated)"""
        # In production, this would query WHOIS
        # For demo, return estimated age based on domain characteristics
        
        new_domain_patterns = ['secure', 'verify', 'update', 'login', 'account']
        if any(pattern in domain for pattern in new_domain_patterns):
            return 'likely_recent'
        
        return 'unknown'
    
    def _extract_phone_numbers(self, text: str) -> List[Dict]:
        """Extract and validate phone numbers"""
        matches = self.compiled_patterns['phone'].findall(text)
        phone_details = []
        
        for phone in matches:
            # Clean phone number
            phone_clean = re.sub(r'[+\-\s]', '', phone)
            
            # Validate Indian mobile number
            if phone_clean.startswith('91') and len(phone_clean) == 12:
                phone_clean = phone_clean[2:]  # Remove country code
            
            if len(phone_clean) == 10 and phone_clean[0] in '6789':
                details = {
                    'original': phone,
                    'cleaned': phone_clean,
                    'hash': self._hash_sensitive_data(phone_clean),
                    'is_known_scam': phone_clean in self.known_phone_numbers,
                    'carrier': self._identify_carrier(phone_clean),
                    'context': self._extract_context(text, phone)
                }
                phone_details.append(details)
        
        return phone_details
    
    def _identify_carrier(self, phone: str) -> str:
        """Identify mobile carrier based on prefix"""
        prefix = phone[:4]
        
        carrier_prefixes = {
            'Airtel': ['9810', '9811', '9812', '9813'],
            'Jio': ['7011', '7012', '7013', '7014'],
            'Vi': ['9820', '9821', '9822', '9823'],
            'BSNL': ['9415', '9416', '9417', '9418']
        }
        
        for carrier, prefixes in carrier_prefixes.items():
            if any(phone.startswith(p) for p in prefixes):
                return carrier
        
        return 'Unknown'
    
    def _extract_emails(self, text: str) -> List[Dict]:
        """Extract and analyze email addresses"""
        matches = self.compiled_patterns['email'].findall(text)
        email_details = []
        
        for email in matches:
            details = {
                'email': email,
                'hash': self._hash_sensitive_data(email),
                'domain': email.split('@')[-1],
                'is_temp_email': self._is_temp_email(email),
                'context': self._extract_context(text, email)
            }
            email_details.append(details)
        
        return email_details
    
    def _is_temp_email(self, email: str) -> bool:
        """Check if email is from temporary email service"""
        temp_domains = ['tempmail', 'mailinator', 'guerrillamail', 
                       '10minutemail', 'throwaway', 'yopmail']
        
        domain = email.split('@')[-1].lower()
        return any(temp in domain for temp in temp_domains)
    
    def _extract_crypto_wallets(self, text: str) -> List[Dict]:
        """Extract cryptocurrency wallet addresses"""
        matches = self.compiled_patterns['crypto_wallet'].findall(text)
        wallet_details = []
        
        for wallet in matches:
            details = {
                'wallet_address': wallet,
                'hash': self._hash_sensitive_data(wallet),
                'type': self._identify_crypto_type(wallet),
                'context': self._extract_context(text, wallet)
            }
            wallet_details.append(details)
        
        return wallet_details
    
    def _identify_crypto_type(self, wallet: str) -> str:
        """Identify cryptocurrency type based on address format"""
        if wallet.startswith('0x') and len(wallet) == 42:
            return 'Ethereum/ERC-20'
        elif wallet.startswith('1') or wallet.startswith('3') or wallet.startswith('bc1'):
            return 'Bitcoin'
        elif len(wallet) == 34 and wallet[0] in 'LM':
            return 'Litecoin'
        else:
            return 'Unknown'
    
    def _extract_ip_addresses(self, text: str) -> List[str]:
        """Extract IP addresses"""
        return self.compiled_patterns['ip_address'].findall(text)
    
    def _extract_social_links(self, text: str) -> List[Dict]:
        """Extract social media links"""
        whatsapp_matches = self.compiled_patterns['whatsapp_link'].findall(text)
        telegram_matches = self.compiled_patterns['telegram_link'].findall(text)
        
        social_links = []
        
        for link in whatsapp_matches:
            social_links.append({
                'platform': 'WhatsApp',
                'link': link,
                'hash': self._hash_sensitive_data(link)
            })
        
        for link in telegram_matches:
            social_links.append({
                'platform': 'Telegram',
                'link': link,
                'hash': self._hash_sensitive_data(link)
            })
        
        return social_links
    
    def _extract_patterns(self, text: str) -> List[str]:
        """Extract patterns and tactics from text"""
        patterns = []
        
        # Check for common scam patterns
        if re.search(r'click.*(?:link|here|below)', text, re.IGNORECASE):
            patterns.append('link_click_request')
        
        if re.search(r'urgent.*action.*required', text, re.IGNORECASE):
            patterns.append('false_urgency')
        
        if re.search(r'(?:won|prize|lottery).*(?:claim|reward)', text, re.IGNORECASE):
            patterns.append('fake_reward')
        
        if re.search(r'(?:bank|govt|police).*(?:calling|message)', text, re.IGNORECASE):
            patterns.append('authority_impersonation')
        
        if re.search(r'send.*money.*(?:upi|account)', text, re.IGNORECASE):
            patterns.append('payment_request')
        
        return patterns
    
    def _extract_metadata(self, text: str) -> Dict:
        """Extract metadata from text"""
        return {
            'length': len(text),
            'word_count': len(text.split()),
            'unique_words': len(set(text.lower().split())),
            'avg_word_length': sum(len(word) for word in text.split()) / len(text.split()) if text.split() else 0,
            'uppercase_ratio': sum(1 for c in text if c.isupper()) / len(text) if text else 0,
            'digit_ratio': sum(1 for c in text if c.isdigit()) / len(text) if text else 0,
            'special_char_ratio': sum(1 for c in text if not c.isalnum() and not c.isspace()) / len(text) if text else 0
        }
    
    def _extract_context(self, text: str, target: str) -> str:
        """Extract context around found intelligence"""
        index = text.find(target)
        if index == -1:
            return ""
        
        start = max(0, index - 50)
        end = min(len(text), index + len(target) + 50)
        
        context = text[start:end]
        
        # Highlight the target
        target_index = context.find(target)
        if target_index != -1:
            context = (
                context[:target_index] + 
                '**' + target + '**' + 
                context[target_index + len(target):]
            )
        
        return context
    
    def _hash_sensitive_data(self, data: str) -> str:
        """Create a secure hash of sensitive data"""
        return hashlib.sha256(data.encode()).hexdigest()[:16]
    
    def _validate_intelligence(self, extracted: Dict) -> Dict:
        """Validate and score extracted intelligence"""
        validated = extracted.copy()
        
        # Add validation scores
        validated['validation_scores'] = {
            'upi_ids': len([upi for upi in extracted['upi_ids'] if upi.get('validation_score', 0) > 0.5]),
            'bank_accounts': len([acc for acc in extracted['bank_accounts'] if acc.get('validation_score', 0) > 0.3]),
            'urls': len([url for url in extracted['urls'] if not url.get('phishing_indicators', [])]),
            'phone_numbers': len([phone for phone in extracted['phone_numbers'] if phone.get('carrier') != 'Unknown']),
            'emails': len([email for email in extracted['email_addresses'] if not email.get('is_temp_email', False)])
        }
        
        # Calculate overall confidence
        total_items = sum(len(items) for key, items in extracted.items() 
                         if key not in ['patterns', 'metadata'])
        valid_items = sum(validated['validation_scores'].values())
        
        validated['overall_confidence'] = (
            valid_items / total_items if total_items > 0 else 0.0
        )
        
        return validated
    
    def _enrich_intelligence(self, validated: Dict, original_text: str) -> Dict:
        """Enrich intelligence with additional analysis"""
        enriched = validated.copy()
        
        # Add behavioral analysis
        enriched['behavioral_indicators'] = self._analyze_behavioral_indicators(original_text)
        
        # Add threat assessment
        enriched['threat_assessment'] = self._assess_threat_level(validated)
        
        # Add recommended actions
        enriched['recommended_actions'] = self._generate_recommendations(validated)
        
        # Add cross-references
        enriched['cross_references'] = self._find_cross_references(validated)
        
        return enriched
    
    def _analyze_behavioral_indicators(self, text: str) -> List[str]:
        """Analyze text for behavioral indicators"""
        indicators = []
        
        if re.search(r'pl[sz]e+|plox|plij', text, re.IGNORECASE):
            indicators.append('deliberate_misspelling')
        
        if text.count('!') > 3:
            indicators.append('excessive_exclamation')
        
        if text.count('?') > 3:
            indicators.append('excessive_questioning')
        
        if len(text) < 20:
            indicators.append('very_short_message')
        
        if len(text) > 500:
            indicators.append('very_long_message')
        
        return indicators
    
    def _assess_threat_level(self, intelligence: Dict) -> Dict:
        """Assess threat level based on extracted intelligence"""
        threat_score = 0.0
        
        # Score based on extracted items
        if intelligence['upi_ids']:
            threat_score += 0.3
        
        if intelligence['bank_accounts']:
            threat_score += 0.25
        
        if intelligence['urls']:
            phishing_count = sum(1 for url in intelligence['urls'] 
                               if url.get('phishing_indicators', []))
            threat_score += phishing_count * 0.15
        
        if intelligence['patterns']:
            threat_score += len(intelligence['patterns']) * 0.05
        
        return {
            'score': min(threat_score, 1.0),
            'level': self._score_to_threat_level(threat_score),
            'primary_vectors': self._identify_threat_vectors(intelligence)
        }
    
    def _score_to_threat_level(self, score: float) -> str:
        """Convert threat score to level"""
        if score >= 0.7:
            return 'CRITICAL'
        elif score >= 0.5:
            return 'HIGH'
        elif score >= 0.3:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _identify_threat_vectors(self, intelligence: Dict) -> List[str]:
        """Identify primary threat vectors"""
        vectors = []
        
        if intelligence['upi_ids']:
            vectors.append('FINANCIAL_FRAUD')
        
        if intelligence['urls']:
            if any('phishing_indicators' in url for url in intelligence['urls']):
                vectors.append('PHISHING')
        
        if 'authority_impersonation' in intelligence.get('patterns', []):
            vectors.append('IMPERSONATION')
        
        if 'fake_reward' in intelligence.get('patterns', []):
            vectors.append('SCAM')
        
        return vectors
    
    def _generate_recommendations(self, intelligence: Dict) -> List[str]:
        """Generate recommendations based on extracted intelligence"""
        recommendations = []
        
        if intelligence['upi_ids']:
            recommendations.append('Report UPI IDs to NPCI')
        
        if intelligence['bank_accounts']:
            recommendations.append('Report account numbers to respective banks')
        
        if intelligence['urls']:
            recommendations.append('Submit URLs to Google Safe Browsing')
        
        if intelligence['phone_numbers']:
            recommendations.append('Report numbers to telecom providers')
        
        if 'PHISHING' in intelligence.get('threat_assessment', {}).get('primary_vectors', []):
            recommendations.append('Issue public warning about phishing campaign')
        
        return recommendations
    
    def _find_cross_references(self, intelligence: Dict) -> Dict:
        """Find cross-references between different intelligence items"""
        cross_refs = {
            'upi_to_bank': [],
            'phone_to_upi': [],
            'email_to_phone': []
        }
        
        # Check for connections
        for upi in intelligence['upi_ids']:
            upi_str = upi.get('upi_id', '')
            for account in intelligence['bank_accounts']:
                account_str = account.get('account_number', '')
                # Simple check for last 4 digits match
                if upi_str[-4:] == account_str[-4:]:
                    cross_refs['upi_to_bank'].append({
                        'upi': upi_str,
                        'account': account_str
                    })
        
        return cross_refs
    
    def add_to_known_scams(self, intelligence: Dict):
        """Add extracted intelligence to known scams database"""
        for upi in intelligence.get('upi_ids', []):
            self.known_upi_ids.add(upi.get('upi_id', '').lower())
        
        for url in intelligence.get('urls', []):
            self.known_scam_urls.add(url.get('original_url', ''))
        
        for phone in intelligence.get('phone_numbers', []):
            self.known_phone_numbers.add(phone.get('cleaned', ''))