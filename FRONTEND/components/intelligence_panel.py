import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
from datetime import datetime
import json
from typing import List, Dict

class IntelligencePanel:
    """Panel for displaying extracted intelligence"""
    
    def __init__(self):
        self.intel_types = {
            'upi_ids': {'icon': '💰', 'color': '#10B981'},
            'bank_accounts': {'icon': '🏦', 'color': '#3B82F6'},
            'urls': {'icon': '🔗', 'color': '#EF4444'},
            'phone_numbers': {'icon': '📱', 'color': '#8B5CF6'},
            'email_addresses': {'icon': '📧', 'color': '#F59E0B'},
            'cryptocurrency_wallets': {'icon': '₿', 'color': '#F97316'}
        }
    
    def render_intelligence_dashboard(self, intelligence_data: Dict):
        """Render intelligence dashboard"""
        
        if not intelligence_data:
            st.info("No intelligence data available yet.")
            return
        
        # Summary cards
        st.markdown("### 🧠 Extracted Intelligence Summary")
        
        cols = st.columns(len(self.intel_types))
        for idx, (intel_type, config) in enumerate(self.intel_types.items()):
            with cols[idx]:
                if isinstance(intelligence_data, dict) and intel_type in intelligence_data:
                    items = intelligence_data[intel_type]
                    if isinstance(items, list):
                        count = len(items)
                    else:
                        count = 0
                else:
                    count = 0
                
                st.markdown(f"""
                <div style="text-align: center; padding: 10px; background: {config['color']}20; 
                            border-radius: 10px; border: 1px solid {config['color']}40;">
                    <div style="font-size: 2rem;">{config['icon']}</div>
                    <div style="font-size: 1.5rem; font-weight: bold; color: {config['color']};">{count}</div>
                    <div style="font-size: 0.8em; color: #6B7280;">
                        {intel_type.replace('_', ' ').title()}
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # Detailed views in tabs
        tab_names = [f"{config['icon']} {intel_type.replace('_', ' ').title()}" 
                    for intel_type, config in self.intel_types.items()]
        
        tabs = st.tabs(tab_names)
        
        for idx, (intel_type, config) in enumerate(self.intel_types.items()):
            with tabs[idx]:
                items = intelligence_data.get(intel_type, []) if isinstance(intelligence_data, dict) else []
                self.render_intel_type(items, intel_type)
    
    def render_intel_type(self, items: List, intel_type: str):
        """Render specific intelligence type"""
        
        if not items:
            st.info(f"No {intel_type.replace('_', ' ')} extracted yet.")
            return
        
        # Convert to DataFrame for display
        if isinstance(items, list) and len(items) > 0:
            if isinstance(items[0], dict):
                # Convert list of dicts to DataFrame
                df = pd.DataFrame(items)
                
                # Clean up column names
                df.columns = [col.replace('_', ' ').title() for col in df.columns]
                
                # Display with pagination
                items_per_page = 10
                total_pages = max(1, (len(df) - 1) // items_per_page + 1)
                
                if total_pages > 1:
                    page = st.number_input(
                        f"Page (1-{total_pages})",
                        min_value=1,
                        max_value=total_pages,
                        value=1,
                        key=f"page_{intel_type}"
                    )
                    start_idx = (page - 1) * items_per_page
                    end_idx = min(page * items_per_page, len(df))
                    
                    st.dataframe(df.iloc[start_idx:end_idx], use_container_width=True)
                    st.caption(f"Showing items {start_idx + 1}-{end_idx} of {len(df)}")
                else:
                    st.dataframe(df, use_container_width=True)
            else:
                # Simple list display
                for i, item in enumerate(items[:50]):  # Limit to 50 items
                    st.code(str(item), language='text')
                
                if len(items) > 50:
                    st.info(f"Showing 50 of {len(items)} items. Use export for full list.")
        else:
            st.info(f"No {intel_type.replace('_', ' ')} data available.")
        
        # Export button
        if st.button(f"Export {intel_type.replace('_', ' ').title()}", 
                    key=f"export_{intel_type}"):
            self.export_intelligence(items, intel_type)
    
    def render_threat_correlation(self, intelligence_data: Dict):
        """Render threat correlation analysis"""
        st.markdown("### 🔗 Threat Correlation Analysis")
        
        # Create correlation matrix (sample data)
        intel_types = list(self.intel_types.keys())
        n_types = len(intel_types)
        
        # Generate sample correlation data
        correlation_data = []
        for i in range(n_types):
            row = []
            for j in range(n_types):
                if i == j:
                    row.append(1.0)
                else:
                    # Generate realistic correlations
                    base_corr = 0.3 if ('upi' in intel_types[i] and 'bank' in intel_types[j]) else 0.1
                    row.append(round(base_corr + (np.random.random() * 0.2), 2))
            correlation_data.append(row)
        
        # Create heatmap
        fig = go.Figure(data=go.Heatmap(
            z=correlation_data,
            x=[t.replace('_', '\n').title() for t in intel_types],
            y=[t.replace('_', '\n').title() for t in intel_types],
            colorscale='RdBu',
            zmid=0,
            colorbar=dict(title="Correlation")
        ))
        
        fig.update_layout(
            title='Intelligence Type Correlations',
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white')
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Insights
        st.markdown("#### Insights:")
        
        insights = [
            "🔍 **UPI IDs and Bank Accounts** often appear together in financial scams",
            "🔗 **Phishing URLs** frequently contain links to fake banking sites",
            "📱 **Phone Numbers** are commonly used for follow-up scams",
            "💰 **Crypto Wallets** appear in investment and romance scams"
        ]
        
        for insight in insights:
            st.markdown(f"- {insight}")
    
    def render_timeline_analysis(self):
        """Render intelligence collection timeline"""
        st.markdown("### 📅 Collection Timeline")
        
        # Generate sample timeline data
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        
        fig = go.Figure()
        
        for intel_type, config in self.intel_types.items():
            # Generate sample collection data
            counts = np.random.poisson(lam=3, size=30) + np.random.randint(0, 5, 30)
            
            fig.add_trace(go.Scatter(
                x=dates,
                y=counts,
                mode='lines+markers',
                name=intel_type.replace('_', ' ').title(),
                line=dict(color=config['color'], width=2),
                marker=dict(size=6)
            ))
        
        fig.update_layout(
            title='Intelligence Collection Over Time',
            xaxis_title="Date",
            yaxis_title="Items Collected",
            height=400,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_geographic_analysis(self):
        """Render geographic analysis of intelligence"""
        st.markdown("### 🌍 Geographic Analysis")
        
        # Sample geographic data for India
        states = ['Maharashtra', 'Delhi', 'Karnataka', 'Tamil Nadu', 
                 'Uttar Pradesh', 'Gujarat', 'West Bengal', 'Rajasthan']
        
        threat_levels = np.random.randint(10, 100, size=len(states))
        
        fig = go.Figure(data=go.Choropleth(
            locations=states,
            z=threat_levels,
            locationmode='country names',
            colorscale='RdYlBu_r',
            colorbar_title="Threat Level",
            marker_line_color='white',
            marker_line_width=0.5
        ))
        
        fig.update_layout(
            title='Threat Distribution Across India',
            geo=dict(
                showframe=False,
                showcoastlines=False,
                projection_type='equirectangular',
                scope='asia',
                center=dict(lat=22, lon=79),
                lonaxis_range=[68, 98],
                lataxis_range=[8, 38]
            ),
            height=500,
            margin=dict(l=0, r=0, t=50, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Top states table
        df = pd.DataFrame({
            'State': states,
            'Threat Level': threat_levels,
            'Scams Reported': np.random.randint(50, 500, size=len(states))
        }).sort_values('Threat Level', ascending=False)
        
        st.dataframe(df, use_container_width=True)
    
    def export_intelligence(self, items: List, intel_type: str):
        """Export intelligence data"""
        if not items:
            st.warning("No data to export")
            return
        
        # Create export data
        export_data = {
            'export_type': intel_type,
            'export_date': datetime.now().isoformat(),
            'total_items': len(items),
            'items': items
        }
        
        # Convert to JSON
        json_str = json.dumps(export_data, indent=2, default=str)
        
        # Create download button
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{intel_type}_export_{timestamp}.json"
        
        st.download_button(
            label="📥 Download JSON",
            data=json_str,
            file_name=filename,
            mime="application/json"
        )
        
        # Also create CSV if items are dictionaries
        if items and isinstance(items[0], dict):
            df = pd.DataFrame(items)
            csv_str = df.to_csv(index=False)
            
            st.download_button(
                label="📥 Download CSV",
                data=csv_str,
                file_name=f"{intel_type}_export_{timestamp}.csv",
                mime="text/csv"
            )