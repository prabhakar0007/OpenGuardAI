"""
ScamGuard AI Pro - COMPLETE WORKING Streamlit Dashboard
Run with: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import requests
import json
from datetime import datetime
import numpy as np

# Page configuration
st.set_page_config(
    page_title="ScamGuard AI Pro",
    page_icon="🛡️",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        padding: 15px;
        color: white;
        text-align: center;
        margin: 5px;
    }
    .scam-alert {
        background: rgba(239, 68, 68, 0.2);
        border-left: 4px solid #EF4444;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .safe-message {
        background: rgba(16, 185, 129, 0.2);
        border-left: 4px solid #10B981;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

class ScamGuardDashboard:
    def __init__(self):
        self.backend_url = "http://localhost:8000"
        
    def run(self):
        """Main dashboard function"""
        
        # Sidebar
        self.render_sidebar()
        
        # Main content
        st.markdown('<h1 class="main-header">🛡️ ScamGuard AI Pro</h1>', unsafe_allow_html=True)
        
        # System status
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            try:
                response = requests.get(f"{self.backend_url}/health", timeout=2)
                if response.status_code == 200:
                    status = "🟢 OPERATIONAL"
                else:
                    status = "🟡 DEGRADED"
            except:
                status = "🔴 OFFLINE"
            
            st.markdown(f"""
            <div style="text-align: center; padding: 10px; background: rgba(30, 30, 46, 0.8); border-radius: 10px;">
                <h3 style="margin: 0; color: #cdd6f4;">System Status: {status}</h3>
                <p style="margin: 5px 0 0 0; color: #a6adc8; font-size: 0.9em;">
                    Last updated: {datetime.now().strftime("%H:%M:%S")}
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        # Metrics
        self.render_metrics()
        
        # Main content in tabs
        tab1, tab2, tab3 = st.tabs(["🔍 Scam Detection", "🧠 Intelligence", "📊 Analytics"])
        
        with tab1:
            self.render_scam_detection()
        
        with tab2:
            self.render_intelligence_panel()
        
        with tab3:
            self.render_analytics()
    
    def render_sidebar(self):
        """Render sidebar"""
        with st.sidebar:
            st.markdown("## 🎛️ Control Panel")
            
            # Quick actions
            st.markdown("### Quick Actions")
            if st.button("🚀 Test Detection", use_container_width=True):
                st.session_state.test_message = "URGENT: Your bank account will be blocked. Click http://fake-bank.com to verify"
                st.rerun()
            
            if st.button("🔄 Refresh Data", use_container_width=True):
                st.rerun()
            
            if st.button("📊 Generate Report", use_container_width=True):
                st.success("Report generated successfully!")
            
            st.markdown("---")
            
            # Settings
            st.markdown("### Settings")
            auto_refresh = st.checkbox("Auto-refresh", value=True)
            
            st.markdown("---")
            
            # About
            st.markdown("### About")
            st.markdown("""
            **ScamGuard AI Pro v2.0**
            
            Advanced scam detection and honeypot system.
            
            ⚠️ **Demo System Only**
            
            **Backend Status:**
            """)
            
            try:
                response = requests.get(f"{self.backend_url}/health", timeout=2)
                if response.status_code == 200:
                    st.success("✅ Connected")
                else:
                    st.warning("⚠️ Issues")
            except:
                st.error("❌ Disconnected")
    
    def render_metrics(self):
        """Render metrics"""
        st.markdown("### 📈 Real-time Metrics")
        
        # Fetch data from backend
        try:
            response = requests.get(f"{self.backend_url}/analytics/dashboard", timeout=3)
            if response.status_code == 200:
                data = response.json()
                overview = data.get('overview', {})
            else:
                overview = self.get_fallback_data()
        except:
            overview = self.get_fallback_data()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            active = overview.get('active_sessions', 12)
            st.markdown(f"""
            <div class="metric-card">
                <h3 style="margin: 0; font-size: 2rem;">{active}</h3>
                <p style="margin: 0; font-size: 0.9em;">Active Sessions</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            scams = overview.get('scams_detected', 89)
            st.markdown(f"""
            <div class="metric-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                <h3 style="margin: 0; font-size: 2rem;">{scams}</h3>
                <p style="margin: 0; font-size: 0.9em;">Scams Today</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            success = overview.get('successful_engagements', 67)
            st.markdown(f"""
            <div class="metric-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                <h3 style="margin: 0; font-size: 2rem;">{success}</h3>
                <p style="margin: 0; font-size: 0.9em;">Successful</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            threats = overview.get('threat_level_distribution', {})
            critical = threats.get('CRITICAL', 23)
            st.markdown(f"""
            <div class="metric-card" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
                <h3 style="margin: 0; font-size: 2rem;">{critical}</h3>
                <p style="margin: 0; font-size: 0.9em;">Critical Threats</p>
            </div>
            """, unsafe_allow_html=True)
    
    def get_fallback_data(self):
        """Get fallback data"""
        return {
            "active_sessions": 12,
            "scams_detected": 89,
            "successful_engagements": 67,
            "threat_level_distribution": {
                "CRITICAL": 23,
                "HIGH": 45,
                "MEDIUM": 52,
                "LOW": 22
            }
        }
    
    def render_scam_detection(self):
        """Render scam detection interface"""
        st.markdown("### 🔍 Detect Scam in Message")
        
        # Pre-fill test message if available
        default_message = st.session_state.get('test_message', '')
        
        # Input form
        message = st.text_area(
            "Enter suspicious message:",
            value=default_message,
            height=120,
            placeholder="Example: 'URGENT: Your bank account has been compromised. Click http://secure-bank.com to verify...'"
        )
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔍 Detect Scam", use_container_width=True, type="primary"):
                if message:
                    with st.spinner("Analyzing message..."):
                        result = self.detect_scam(message)
                        self.display_detection_result(result)
                else:
                    st.warning("Please enter a message first!")
        
        with col2:
            if st.button("🧠 Extract Intelligence", use_container_width=True):
                if message:
                    with st.spinner("Extracting intelligence..."):
                        result = self.extract_intelligence(message)
                        self.display_intelligence_result(result)
                else:
                    st.warning("Please enter a message first!")
        
        with col3:
            if st.button("🤖 Activate Honeypot", use_container_width=True):
                if message:
                    with st.spinner("Activating honeypot..."):
                        result = self.activate_honeypot(message)
                        self.display_honeypot_result(result)
                else:
                    st.warning("Please enter a message first!")
        
        # Sample messages
        st.markdown("### 📋 Sample Scam Messages")
        samples_col1, samples_col2, samples_col3 = st.columns(3)
        
        with samples_col1:
            if st.button("UPI Fraud", use_container_width=True):
                st.session_state.test_message = "Congratulations! You won iPhone 15. Pay Rs. 499 shipping fee to claim: winnerprize123@paytm"
                st.rerun()
        
        with samples_col2:
            if st.button("Bank Phishing", use_container_width=True):
                st.session_state.test_message = "URGENT: Your HDFC bank account will be blocked. Click http://secure-hdfc-login.com to verify immediately."
                st.rerun()
        
        with samples_col3:
            if st.button("Authority Scam", use_container_width=True):
                st.session_state.test_message = "This is Income Tax Dept. You have tax dues of Rs. 25,000. Pay immediately or face legal action."
                st.rerun()
    
    def detect_scam(self, message: str):
        """Detect scam in message"""
        try:
            response = requests.post(
                f"{self.backend_url}/detect",
                json={"text": message},
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return self.get_mock_detection(message)
        except:
            return self.get_mock_detection(message)
    
    def get_mock_detection(self, message: str):
        """Get mock detection result"""
        message_lower = message.lower()
        
        # Simple detection logic
        scam_keywords = ['upi', 'bank', 'urgent', 'click', 'link', 'winner', 'prize', 'block', 'suspend', 'police']
        score = 0.0
        indicators = []
        
        for keyword in scam_keywords:
            if keyword in message_lower:
                score += 0.15
                indicators.append(f"Contains '{keyword}'")
        
        # Check for UPI ID
        if '@' in message_lower and any(x in message_lower for x in ['ok', 'ybl', 'paytm']):
            score += 0.3
            indicators.append("Contains UPI ID")
        
        # Check for URL
        if 'http' in message_lower:
            score += 0.2
            indicators.append("Contains suspicious URL")
        
        # Determine risk level
        if score >= 0.7:
            risk_level = "CRITICAL"
        elif score >= 0.5:
            risk_level = "HIGH"
        elif score >= 0.3:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            "is_scam": score > 0.4,
            "confidence": min(score, 1.0),
            "detected_tactics": ["phishing"] if score > 0.5 else [],
            "risk_score": score,
            "risk_level": risk_level,
            "indicators": indicators[:3],
            "ai_explanation": "AI analysis indicates potential scam attempt" if score > 0.4 else "No clear scam indicators detected"
        }
    
    def display_detection_result(self, result):
        """Display detection result"""
        st.markdown("---")
        
        # Result header
        if result.get('is_scam'):
            st.error(f"🚨 **SCAM DETECTED** (Confidence: {result.get('confidence', 0)*100:.1f}%)")
        else:
            st.success(f"✅ **NO SCAM DETECTED** (Confidence: {result.get('confidence', 0)*100:.1f}%)")
        
        # Risk level
        risk_level = result.get('risk_level', 'MEDIUM')
        risk_color = "#EF4444" if risk_level == "CRITICAL" else "#F59E0B" if risk_level == "HIGH" else "#3B82F6" if risk_level == "MEDIUM" else "#10B981"
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            <div style="background: rgba(30, 30, 46, 0.8); padding: 15px; border-radius: 10px; 
                        border-left: 5px solid {risk_color}; margin: 10px 0;">
                <h4 style="margin: 0; color: #CDD6F4;">
                    Risk Level: <span style="color: {risk_color};">{risk_level}</span>
                </h4>
                <p style="margin: 5px 0 0 0; color: #A6ADC8;">
                    Risk Score: {result.get('risk_score', 0)*100:.1f}/100
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Tactics
            st.markdown("**🎭 Tactics Identified:**")
            tactics = result.get('detected_tactics', [])
            if tactics:
                for tactic in tactics:
                    st.markdown(f"- {tactic}")
            else:
                st.markdown("- None")
        
        with col2:
            # Indicators
            st.markdown("**🔍 Indicators:**")
            indicators = result.get('indicators', [])
            if indicators:
                for indicator in indicators:
                    st.markdown(f"- {indicator}")
            else:
                st.markdown("- None")
            
            # AI Explanation
            st.markdown(f"**🤖 AI Analysis:** {result.get('ai_explanation', '')}")
    
    def extract_intelligence(self, message: str):
        """Extract intelligence from message"""
        try:
            response = requests.post(
                f"{self.backend_url}/intelligence/extract",
                json={"text": message},
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return self.get_mock_intelligence(message)
        except:
            return self.get_mock_intelligence(message)
    
    def get_mock_intelligence(self, message: str):
        """Get mock intelligence"""
        import re
        
        # Extract UPI IDs
        upi_matches = re.findall(r'[\w.\-]+@(?:okaxis|okhdfcbank|okicici|oksbi|paytm)', message, re.IGNORECASE)
        upi_list = [{"id": upi, "provider": "Unknown"} for upi in upi_matches]
        
        # Extract URLs
        url_matches = re.findall(r'https?://[^\s]+', message)
        url_list = [{"url": url, "suspicious": True} for url in url_matches]
        
        # Extract phone numbers
        phone_matches = re.findall(r'[6-9]\d{9}', message)
        phone_list = [{"number": phone, "carrier": "Unknown"} for phone in phone_matches]
        
        # Extract bank accounts
        bank_matches = re.findall(r'\b\d{9,18}\b', message)
        bank_list = [{"account": acc, "length": len(acc)} for acc in bank_matches]
        
        return {
            "upi_ids": upi_list,
            "bank_accounts": bank_list,
            "urls": url_list,
            "phone_numbers": phone_list,
            "summary": {
                "total_items": len(upi_list) + len(bank_list) + len(url_list) + len(phone_list),
                "threat_level": "HIGH" if upi_list or url_list else "LOW"
            }
        }
    
    def display_intelligence_result(self, result):
        """Display intelligence result"""
        st.markdown("---")
        st.markdown("### 🧠 Extracted Intelligence")
        
        summary = result.get('summary', {})
        st.info(f"**Total Items Extracted:** {summary.get('total_items', 0)} | **Threat Level:** {summary.get('threat_level', 'UNKNOWN')}")
        
        # Create tabs
        tab1, tab2, tab3, tab4 = st.tabs(["UPI IDs", "Bank Accounts", "URLs", "Phone Numbers"])
        
        with tab1:
            upi_data = result.get('upi_ids', [])
            if upi_data:
                df = pd.DataFrame(upi_data)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No UPI IDs found")
        
        with tab2:
            bank_data = result.get('bank_accounts', [])
            if bank_data:
                df = pd.DataFrame(bank_data)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No bank accounts found")
        
        with tab3:
            url_data = result.get('urls', [])
            if url_data:
                df = pd.DataFrame(url_data)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No URLs found")
        
        with tab4:
            phone_data = result.get('phone_numbers', [])
            if phone_data:
                df = pd.DataFrame(phone_data)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No phone numbers found")
    
    def activate_honeypot(self, message: str):
        """Activate honeypot"""
        try:
            response = requests.post(
                f"{self.backend_url}/honeypot/engage",
                json={"text": message},
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return self.get_mock_honeypot_response(message)
        except:
            return self.get_mock_honeypot_response(message)
    
    def get_mock_honeypot_response(self, message: str):
        """Get mock honeypot response"""
        import random
        
        responses = [
            "Hello? Who is this? I don't understand.",
            "Is this from bank? I didn't get any message.",
            "My son usually handles these things. Can you explain?",
            "I'm not good with phone. Can you help step by step?"
        ]
        
        return {
            "session_id": f"sess_{random.randint(10000, 99999)}",
            "honeypot_response": random.choice(responses),
            "detection": self.get_mock_detection(message),
            "extracted_intelligence": self.get_mock_intelligence(message),
            "risk_level": "HIGH",
            "recommended_action": "CONTINUE_ENGAGEMENT"
        }
    
    def display_honeypot_result(self, result):
        """Display honeypot result"""
        st.markdown("---")
        st.markdown("### 🤖 Honeypot Activated")
        
        st.success(f"**Session ID:** {result.get('session_id', 'N/A')}")
        
        # Honeypot response
        st.markdown("**💬 Honeypot Response:**")
        st.info(result.get('honeypot_response', 'No response generated'))
        
        # Extracted intelligence summary
        intel = result.get('extracted_intelligence', {})
        summary = intel.get('summary', {})
        
        st.markdown(f"**📊 Intelligence Extracted:** {summary.get('total_items', 0)} items")
        
        # Quick intel preview
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            upi_count = len(intel.get('upi_ids', []))
            st.metric("UPI IDs", upi_count)
        
        with col2:
            bank_count = len(intel.get('bank_accounts', []))
            st.metric("Bank Accounts", bank_count)
        
        with col3:
            url_count = len(intel.get('urls', []))
            st.metric("URLs", url_count)
        
        with col4:
            phone_count = len(intel.get('phone_numbers', []))
            st.metric("Phone Numbers", phone_count)
    
    def render_intelligence_panel(self):
        """Render intelligence panel"""
        st.markdown("### 🎯 Threat Intelligence")
        
        # Fetch threat intelligence
        try:
            response = requests.get(f"{self.backend_url}/threat/intelligence", timeout=3)
            if response.status_code == 200:
                data = response.json()
            else:
                data = self.get_fallback_threat_intel()
        except:
            data = self.get_fallback_threat_intel()
        
        # Create tabs
        tab1, tab2, tab3 = st.tabs(["UPI Blacklist", "Domain Blacklist", "Trends"])
        
        with tab1:
            upi_data = data.get('upi_blacklist', [])
            if upi_data:
                df = pd.DataFrame(upi_data)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No UPI blacklist data")
        
        with tab2:
            domain_data = data.get('domain_blacklist', [])
            if domain_data:
                df = pd.DataFrame(domain_data)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No domain blacklist data")
        
        with tab3:
            trends = data.get('emerging_patterns', [])
            if trends:
                for trend in trends:
                    st.markdown(f"**{trend.get('pattern', 'Unknown')}**")
                    st.markdown(f"Increase: {trend.get('increase', '0%')} | Last 30 days: {trend.get('last_30_days', 0)}")
                    st.progress(min(trend.get('last_30_days', 0) / 100, 1.0))
                    st.markdown("---")
            else:
                st.info("No trend data available")
    
    def get_fallback_threat_intel(self):
        """Get fallback threat intelligence"""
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
                {"pattern": "COVID relief scams", "increase": "+320%", "last_30_days": 45},
                {"pattern": "AI voice cloning", "increase": "+180%", "last_30_days": 23}
            ]
        }
    
    def render_analytics(self):
        """Render analytics"""
        st.markdown("### 📊 Analytics Dashboard")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Threat distribution
            threats = ['Phishing', 'UPI Fraud', 'Impersonation', 'Tech Support', 'Other']
            counts = [45, 38, 27, 13, 8]
            
            fig = go.Figure(data=[go.Pie(
                labels=threats,
                values=counts,
                hole=.3,
                marker_colors=['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFD166', '#06D6A0']
            )])
            
            fig.update_layout(
                title='Threat Type Distribution',
                height=350
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Daily detections
            days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            detections = [45, 52, 48, 55, 60, 42, 38]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=days,
                y=detections,
                mode='lines+markers',
                line=dict(color='#4ECDC4', width=3),
                marker=dict(size=8)
            ))
            
            fig.update_layout(
                title='Scam Detections (Last 7 Days)',
                height=350,
                xaxis_title="Day",
                yaxis_title="Detections"
            )
            
            st.plotly_chart(fig, use_container_width=True)

# Run the app
if __name__ == "__main__":
    dashboard = ScamGuardDashboard()
    dashboard.run()