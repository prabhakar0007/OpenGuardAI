import plotly.graph_objects as go
import numpy as np
from typing import List, Dict, Tuple

class ThreatRadarVisualizer:
    """Creates advanced threat radar visualizations"""
    
    def __init__(self):
        self.threat_categories = [
            'Phishing', 'UPI Fraud', 'Impersonation',
            'Tech Support', 'Investment', 'Romance',
            'Loan', 'Job', 'Cryptocurrency'
        ]
    
    def create_radar_chart(self, threat_data: Dict) -> go.Figure:
        """Create a radar chart from threat data"""
        fig = go.Figure()
        
        # Current threats
        fig.add_trace(go.Scatterpolar(
            r=self._extract_threat_scores(threat_data, 'current'),
            theta=self.threat_categories,
            fill='toself',
            name='Current Threats',
            fillcolor='rgba(255, 99, 132, 0.3)',
            line=dict(color='rgb(255, 99, 132)', width=2)
        ))
        
        # Historical average
        fig.add_trace(go.Scatterpolar(
            r=self._extract_threat_scores(threat_data, 'historical'),
            theta=self.threat_categories,
            fill='toself',
            name='Historical Average',
            fillcolor='rgba(54, 162, 235, 0.2)',
            line=dict(color='rgb(54, 162, 235)', width=2, dash='dash')
        ))
        
        # Predicted threats
        fig.add_trace(go.Scatterpolar(
            r=self._extract_threat_scores(threat_data, 'predicted'),
            theta=self.threat_categories,
            fill='toself',
            name='Predicted',
            fillcolor='rgba(75, 192, 192, 0.2)',
            line=dict(color='rgb(75, 192, 192)', width=1, dash='dot')
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    tickfont=dict(size=10),
                    gridcolor='rgba(100, 100, 100, 0.3)'
                ),
                angularaxis=dict(
                    tickfont=dict(size=11),
                    gridcolor='rgba(100, 100, 100, 0.3)'
                ),
                bgcolor='rgba(20, 20, 30, 0.8)'
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                font=dict(size=10)
            ),
            height=500,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        return fig
    
    def create_heatmap(self, threat_data: Dict) -> go.Figure:
        """Create threat heatmap"""
        # Generate time series data
        days = 30
        categories = self.threat_categories
        
        # Create sample data
        data = np.random.rand(days, len(categories)) * 100
        
        fig = go.Figure(data=go.Heatmap(
            z=data,
            x=categories,
            y=[f'Day-{i}' for i in range(days, 0, -1)],
            colorscale='RdYlBu_r',
            colorbar=dict(
                title="Threat Score",
                titleside="right"
            )
        ))
        
        fig.update_layout(
            title='Threat Activity Heatmap (30 days)',
            xaxis_title="Threat Category",
            yaxis_title="Timeline",
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            xaxis=dict(tickangle=45)
        )
        
        return fig
    
    def create_timeline(self, events: List[Dict]) -> go.Figure:
        """Create threat timeline visualization"""
        fig = go.Figure()
        
        # Add events as scatter plot
        for i, event in enumerate(events):
            fig.add_trace(go.Scatter(
                x=[event['timestamp']],
                y=[event['severity']],
                mode='markers',
                name=event['type'],
                marker=dict(
                    size=event['severity'] * 2,
                    color=self._get_threat_color(event['type']),
                    line=dict(width=2, color='white')
                ),
                text=event['description'],
                hoverinfo='text'
            ))
        
        fig.update_layout(
            title='Threat Event Timeline',
            xaxis_title="Time",
            yaxis_title="Severity",
            height=300,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            showlegend=True
        )
        
        return fig
    
    def _extract_threat_scores(self, threat_data: Dict, category: str) -> List[float]:
        """Extract threat scores for radar chart"""
        # This would extract from actual data in production
        # For demo, generate realistic scores
        if category == 'current':
            base_scores = [85, 92, 78, 65, 45, 30, 55, 40, 35]
        elif category == 'historical':
            base_scores = [70, 75, 65, 50, 35, 25, 45, 30, 25]
        else:  # predicted
            base_scores = [90, 95, 80, 70, 50, 40, 60, 45, 40]
        
        # Add some random variation
        variation = np.random.normal(0, 5, len(base_scores))
        scores = np.clip(base_scores + variation, 0, 100)
        
        return scores.tolist()
    
    def _get_threat_color(self, threat_type: str) -> str:
        """Get color for threat type"""
        color_map = {
            'phishing': '#FF6B6B',
            'upi_fraud': '#4ECDC4',
            'impersonation': '#45B7D1',
            'tech_support': '#96CEB4',
            'investment': '#FFEAA7',
            'romance': '#DDA0DD',
            'loan': '#98D8C8',
            'job': '#F7DC6F',
            'cryptocurrency': '#BB8FCE'
        }
        
        return color_map.get(threat_type.lower(), '#666666')