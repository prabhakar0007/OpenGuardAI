import streamlit as st
import json
from datetime import datetime
from typing import List, Dict

class ConversationViewer:
    """Interactive conversation viewer for honeypot sessions"""
    
    def __init__(self):
        self.message_styles = {
            'scammer': {
                'bg_color': 'rgba(239, 68, 68, 0.2)',
                'border_color': '#EF4444',
                'icon': '👤'
            },
            'honeypot': {
                'bg_color': 'rgba(59, 130, 246, 0.2)',
                'border_color': '#3B82F6',
                'icon': '🤖'
            },
            'system': {
                'bg_color': 'rgba(107, 114, 128, 0.2)',
                'border_color': '#6B7280',
                'icon': '⚙️'
            }
        }
    
    def render_conversation(self, messages: List[Dict], session_id: str = None):
        """Render conversation with interactive controls"""
        
        # Header
        if session_id:
            st.markdown(f"### 💬 Conversation: `{session_id[:8]}...`")
        
        # Controls
        col1, col2, col3 = st.columns(3)
        with col1:
            show_timestamps = st.checkbox("Show timestamps", value=True)
        with col2:
            auto_scroll = st.checkbox("Auto-scroll to latest", value=True)
        with col3:
            if st.button("Export Conversation"):
                self.export_conversation(messages, session_id)
        
        # Conversation container
        conversation_html = """
        <style>
            .conversation-container {
                background: rgba(30, 30, 46, 0.8);
                border-radius: 10px;
                padding: 20px;
                margin: 10px 0;
                max-height: 600px;
                overflow-y: auto;
                border: 1px solid rgba(205, 214, 244, 0.1);
            }
            .message {
                margin: 10px 0;
                padding: 12px 16px;
                border-radius: 10px;
                border-left: 4px solid;
                animation: fadeIn 0.3s ease-in;
            }
            .message-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 5px;
                font-size: 0.9em;
                opacity: 0.8;
            }
            .message-content {
                line-height: 1.5;
                word-wrap: break-word;
            }
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(10px); }
                to { opacity: 1; transform: translateY(0); }
            }
        </style>
        <div class="conversation-container">
        """
        
        # Add messages
        for i, msg in enumerate(messages):
            sender = msg.get('sender', 'unknown')
            style = self.message_styles.get(sender, self.message_styles['system'])
            
            # Format timestamp
            timestamp = ""
            if show_timestamps and 'timestamp' in msg:
                try:
                    ts = datetime.fromisoformat(msg['timestamp'].replace('Z', '+00:00'))
                    timestamp = ts.strftime("%H:%M:%S")
                except:
                    timestamp = msg['timestamp']
            
            # Create message HTML
            message_html = f"""
            <div class="message" style="background: {style['bg_color']}; border-color: {style['border_color']};">
                <div class="message-header">
                    <span>{style['icon']} <strong>{sender.title()}</strong></span>
                    <span>{timestamp}</span>
                </div>
                <div class="message-content">{msg.get('message', msg.get('text', ''))}</div>
            </div>
            """
            
            conversation_html += message_html
        
        conversation_html += "</div>"
        
        # Render conversation
        st.markdown(conversation_html, unsafe_allow_html=True)
        
        # Analysis section
        self.render_conversation_analysis(messages)
    
    def render_conversation_analysis(self, messages: List[Dict]):
        """Analyze and display conversation insights"""
        if not messages:
            return
        
        st.markdown("### 🔍 Conversation Analysis")
        
        # Calculate statistics
        scammer_msgs = [m for m in messages if m.get('sender') == 'scammer']
        honeypot_msgs = [m for m in messages if m.get('sender') == 'honeypot']
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Messages", len(messages))
        
        with col2:
            st.metric("Scammer Messages", len(scammer_msgs))
        
        with col3:
            avg_length = sum(len(m.get('message', m.get('text', ''))) 
                           for m in scammer_msgs) / max(len(scammer_msgs), 1)
            st.metric("Avg Scammer Msg", f"{avg_length:.0f} chars")
        
        with col4:
            response_time = self.calculate_avg_response_time(messages)
            st.metric("Avg Response Time", f"{response_time:.1f}s")
        
        # Extract keywords
        keywords = self.extract_keywords(messages)
        if keywords:
            st.markdown("**Common Keywords:**")
            keyword_cols = st.columns(4)
            for i, (word, count) in enumerate(keywords[:8]):
                with keyword_cols[i % 4]:
                    st.markdown(f"`{word}` ({count})")
        
        # Sentiment analysis (placeholder)
        st.markdown("**Sentiment Analysis:**")
        sentiment_score = self.analyze_sentiment(messages)
        st.progress(sentiment_score / 100, text=f"Scammer Aggressiveness: {sentiment_score}/100")
    
    def calculate_avg_response_time(self, messages: List[Dict]) -> float:
        """Calculate average response time between messages"""
        if len(messages) < 2:
            return 0.0
        
        response_times = []
        for i in range(1, len(messages)):
            try:
                if 'timestamp' in messages[i] and 'timestamp' in messages[i-1]:
                    t1 = datetime.fromisoformat(messages[i-1]['timestamp'].replace('Z', '+00:00'))
                    t2 = datetime.fromisoformat(messages[i]['timestamp'].replace('Z', '+00:00'))
                    response_times.append((t2 - t1).total_seconds())
            except:
                continue
        
        return sum(response_times) / len(response_times) if response_times else 0.0
    
    def extract_keywords(self, messages: List[Dict]) -> List[tuple]:
        """Extract common keywords from messages"""
        scam_keywords = {
            'urgent', 'immediate', 'now', 'click', 'link', 'verify',
            'bank', 'account', 'money', 'payment', 'transfer', 'upi',
            'secure', 'block', 'suspend', 'police', 'govt', 'rbi',
            'winner', 'prize', 'free', 'offer', 'limited', 'chance'
        }
        
        word_counts = {}
        for msg in messages:
            text = msg.get('message', msg.get('text', '')).lower()
            words = text.split()
            for word in words:
                if word in scam_keywords:
                    word_counts[word] = word_counts.get(word, 0) + 1
        
        return sorted(word_counts.items(), key=lambda x: x[1], reverse=True)
    
    def analyze_sentiment(self, messages: List[Dict]) -> float:
        """Analyze sentiment/aggressiveness of scammer messages"""
        aggressive_words = {
            'urgent', 'immediate', 'now', 'block', 'suspend',
            'arrest', 'police', 'case', 'warning', 'last',
            'final', 'terminate', 'close', 'danger', 'risk'
        }
        
        scammer_text = " ".join(
            m.get('message', m.get('text', '')).lower()
            for m in messages if m.get('sender') == 'scammer'
        )
        
        if not scammer_text:
            return 0.0
        
        words = scammer_text.split()
        aggressive_count = sum(1 for word in words if word in aggressive_words)
        
        return min((aggressive_count / len(words)) * 100, 100)
    
    def export_conversation(self, messages: List[Dict], session_id: str):
        """Export conversation to JSON"""
        export_data = {
            'session_id': session_id,
            'export_date': datetime.now().isoformat(),
            'total_messages': len(messages),
            'messages': messages
        }
        
        # Create download link
        json_str = json.dumps(export_data, indent=2, default=str)
        
        st.download_button(
            label="📥 Download Conversation (JSON)",
            data=json_str,
            file_name=f"conversation_{session_id[:8]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )