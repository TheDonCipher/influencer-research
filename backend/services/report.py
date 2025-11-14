from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import io
import base64
from datetime import datetime
from typing import Dict, Any, List
import structlog

logger = structlog.get_logger()

class ReportService:
    def __init__(self):
        self.styles = self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Create custom styles for the PDF report"""
        styles = getSampleStyleSheet()
        
        # Custom styles
        styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=styles['Title'],
            fontSize=24,
            spaceAfter=30,
            textColor=HexColor('#1e40af'),
            alignment=TA_CENTER
        ))
        
        styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=12,
            textColor=HexColor('#1e40af'),
            alignment=TA_LEFT
        ))
        
        styles.add(ParagraphStyle(
            name='ScoreHeader',
            parent=styles['Heading2'],
            fontSize=16,
            spaceAfter=8,
            textColor=HexColor('#059669')
        ))
        
        styles.add(ParagraphStyle(
            name='InsightText',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_JUSTIFY
        ))
        
        styles.add(ParagraphStyle(
            name='RecommendationText',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=4,
            leftIndent=20,
            bulletIndent=10
        ))
        
        return styles
    
    async def generate_pdf_report(self, analysis_data: Dict[str, Any]) -> bytes:
        """
        Generate a comprehensive PDF report from analysis data
        """
        try:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*inch, bottomMargin=1*inch)
            
            # Build the story (content) for the PDF
            story = []
            
            # Title page
            story.extend(self._create_title_page(analysis_data))
            story.append(PageBreak())
            
            # Executive summary
            story.extend(self._create_executive_summary(analysis_data))
            story.append(PageBreak())
            
            # Detailed analysis sections
            story.extend(self._create_engagement_section(analysis_data))
            story.append(PageBreak())
            
            story.extend(self._create_sentiment_section(analysis_data))
            story.append(PageBreak())
            
            story.extend(self._create_brand_safety_section(analysis_data))
            story.append(PageBreak())
            
            story.extend(self._create_credibility_section(analysis_data))
            story.append(PageBreak())
            
            # Recommendations
            story.extend(self._create_recommendations_section(analysis_data))
            
            # Build PDF
            doc.build(story)
            
            # Get PDF bytes
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            logger.info("PDF report generated successfully")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            raise
    
    def _create_title_page(self, data: Dict[str, Any]) -> List:
        """Create the title page"""
        story = []
        
        # Title
        title = Paragraph("SponsorScope.ai", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 0.5*inch))
        
        # Subtitle
        subtitle = Paragraph("Influencer Credibility Report", self.styles['SectionHeader'])
        story.append(subtitle)
        story.append(Spacer(1, 0.3*inch))
        
        # Profile info
        profile_data = data.get('profile', {})
        handle = profile_data.get('username', 'Unknown')
        platform = data.get('platform', 'Unknown')
        
        profile_info = f"""
        <para alignment="center">
        <b>Influencer:</b> @{handle}<br/>
        <b>Platform:</b> {platform.title()}<br/>
        <b>Analysis Date:</b> {datetime.now().strftime('%B %d, %Y')}<br/>
        <b>Overall Score:</b> {data.get('overall_score', 0):.1f}/100
        </para>
        """
        
        story.append(Paragraph(profile_info, self.styles['Normal']))
        story.append(Spacer(1, 0.5*inch))
        
        # Overall score visualization
        score = data.get('overall_score', 0)
        score_color = self._get_score_color(score)
        
        score_table_data = [
            ['Overall Credibility Score', f'{score:.1f}/100'],
            ['Recommendation', self._get_recommendation_text(score)]
        ]
        
        score_table = Table(score_table_data, colWidths=[3*inch, 2*inch])
        score_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), score_color),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 12),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ]))
        
        story.append(score_table)
        
        return story
    
    def _create_executive_summary(self, data: Dict[str, Any]) -> List:
        """Create executive summary section"""
        story = []
        
        # Header
        header = Paragraph("Executive Summary", self.styles['SectionHeader'])
        story.append(header)
        story.append(Spacer(1, 0.2*inch))
        
        # Summary text
        recommendations = data.get('recommendations', {})
        summary = recommendations.get('executive_summary', 'No summary available.')
        
        summary_para = Paragraph(summary, self.styles['InsightText'])
        story.append(summary_para)
        story.append(Spacer(1, 0.3*inch))
        
        # Key metrics table
        story.append(Paragraph("Key Metrics", self.styles['ScoreHeader']))
        story.append(Spacer(1, 0.1*inch))
        
        metrics_data = [
            ['Engagement Score', f"{data.get('engagement', {}).get('score', 0):.1f}/100"],
            ['Sentiment Score', f"{data.get('sentiment', {}).get('score', 0):.1f}/100"],
            ['Brand Safety Score', f"{data.get('brand_safety', {}).get('score', 0):.1f}/100"],
            ['Credibility Score', f"{data.get('credibility', {}).get('score', 0):.1f}/100"],
        ]
        
        metrics_table = Table(metrics_data, colWidths=[3*inch, 2*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e5e7eb')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        
        story.append(metrics_table)
        
        return story
    
    def _create_engagement_section(self, data: Dict[str, Any]) -> List:
        """Create engagement analysis section"""
        story = []
        
        engagement_data = data.get('engagement', {})
        
        # Header
        header = Paragraph("Engagement Analysis", self.styles['SectionHeader'])
        story.append(header)
        story.append(Spacer(1, 0.2*inch))
        
        # Engagement rate
        story.append(Paragraph(f"True Engagement Rate: {engagement_data.get('engagement_rate', 0):.2f}%", self.styles['ScoreHeader']))
        story.append(Spacer(1, 0.1*inch))
        
        # Insights
        for insight in engagement_data.get('insights', []):
            story.append(Paragraph(f"• {insight}", self.styles['InsightText']))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Engagement metrics table
        metrics = [
            ['Average Likes', f"{engagement_data.get('avg_likes', 0):,.0f}"],
            ['Average Comments', f"{engagement_data.get('avg_comments', 0):,.0f}"],
            ['Average Shares', f"{engagement_data.get('avg_shares', 0):,.0f}"],
            ['Total Posts Analyzed', f"{engagement_data.get('total_posts', 0)}"],
        ]
        
        metrics_table = Table(metrics, colWidths=[2.5*inch, 2*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
        ]))
        
        story.append(metrics_table)
        
        return story
    
    def _create_sentiment_section(self, data: Dict[str, Any]) -> List:
        """Create sentiment analysis section"""
        story = []
        
        sentiment_data = data.get('sentiment', {})
        
        # Header
        header = Paragraph("Audience Sentiment & Psychographics", self.styles['SectionHeader'])
        story.append(header)
        story.append(Spacer(1, 0.2*inch))
        
        # Sentiment breakdown
        story.append(Paragraph("Sentiment Breakdown:", self.styles['ScoreHeader']))
        story.append(Spacer(1, 0.1*inch))
        
        sentiment_metrics = [
            ['Positive Content', f"{sentiment_data.get('positive_ratio', 0):.1%}"],
            ['Negative Content', f"{sentiment_data.get('negative_ratio', 0):.1%}"],
            ['Neutral Content', f"{sentiment_data.get('neutral_ratio', 0):.1%}"],
        ]
        
        sentiment_table = Table(sentiment_metrics, colWidths=[2.5*inch, 2*inch])
        sentiment_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
        ]))
        
        story.append(sentiment_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Psychographics
        psychographics = sentiment_data.get('psychographics', {})
        if psychographics:
            story.append(Paragraph("Audience Psychographics:", self.styles['ScoreHeader']))
            story.append(Spacer(1, 0.1*inch))
            story.append(Paragraph(f"Personality Type: {psychographics.get('personality_type', 'Unknown')}", self.styles['InsightText']))
            
            themes = psychographics.get('content_themes', [])
            if themes:
                story.append(Paragraph(f"Content Themes: {', '.join(themes)}", self.styles['InsightText']))
        
        # Insights
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("Key Insights:", self.styles['ScoreHeader']))
        story.append(Spacer(1, 0.1*inch))
        
        for insight in sentiment_data.get('insights', []):
            story.append(Paragraph(f"• {insight}", self.styles['InsightText']))
        
        return story
    
    def _create_brand_safety_section(self, data: Dict[str, Any]) -> List:
        """Create brand safety analysis section"""
        story = []
        
        brand_safety_data = data.get('brand_safety', {})
        
        # Header
        header = Paragraph("Brand Safety & Professionalism", self.styles['SectionHeader'])
        story.append(header)
        story.append(Spacer(1, 0.2*inch))
        
        # Safety grade
        grade = brand_safety_data.get('grade', 'Unknown')
        risk_level = brand_safety_data.get('risk_level', 'Unknown')
        
        story.append(Paragraph(f"Brand Safety Grade: {grade}", self.styles['ScoreHeader']))
        story.append(Paragraph(f"Risk Level: {risk_level}", self.styles['InsightText']))
        story.append(Spacer(1, 0.2*inch))
        
        # Professionalism metrics
        professionalism = brand_safety_data.get('professionalism', {})
        if professionalism:
            story.append(Paragraph("Professionalism Indicators:", self.styles['ScoreHeader']))
            story.append(Spacer(1, 0.1*inch))
            
            prof_metrics = [
                ['Professionalism Score', f"{professionalism.get('professionalism_score', 0):.1%}"],
                ['Content Appropriateness', professionalism.get('content_appropriateness', 'Unknown')],
                ['Language Quality', professionalism.get('language_quality', 'Unknown')],
            ]
            
            prof_table = Table(prof_metrics, colWidths=[2.5*inch, 2*inch])
            prof_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f3f4f6')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
            ]))
            
            story.append(prof_table)
        
        # Risk factors
        risk_factors = brand_safety_data.get('risk_factors', [])
        if risk_factors:
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph("Risk Factors Identified:", self.styles['ScoreHeader']))
            story.append(Spacer(1, 0.1*inch))
            
            for factor in risk_factors:
                story.append(Paragraph(f"• {factor['category']} ({factor['severity']} severity)", self.styles['InsightText']))
        
        # Insights
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("Key Insights:", self.styles['ScoreHeader']))
        story.append(Spacer(1, 0.1*inch))
        
        for insight in brand_safety_data.get('insights', []):
            story.append(Paragraph(f"• {insight}", self.styles['InsightText']))
        
        return story
    
    def _create_credibility_section(self, data: Dict[str, Any]) -> List:
        """Create credibility analysis section"""
        story = []
        
        credibility_data = data.get('credibility', {})
        
        # Header
        header = Paragraph("Niche Market Credibility", self.styles['SectionHeader'])
        story.append(header)
        story.append(Spacer(1, 0.2*inch))
        
        # Credibility level
        credibility_level = credibility_data.get('credibility_level', 'Unknown')
        authority_level = credibility_data.get('authority_level', 'Unknown')
        
        story.append(Paragraph(f"Credibility Level: {credibility_level}", self.styles['ScoreHeader']))
        story.append(Paragraph(f"Authority Level: {authority_level}", self.styles['InsightText']))
        story.append(Spacer(1, 0.2*inch))
        
        # Niche consistency
        niche_consistency = credibility_data.get('niche_consistency', {})
        if niche_consistency:
            story.append(Paragraph("Niche Consistency:", self.styles['ScoreHeader']))
            story.append(Spacer(1, 0.1*inch))
            
            consistency_metrics = [
                ['Consistency Score', f"{niche_consistency.get('consistency_score', 0):.1%}"],
                ['Primary Niche', niche_consistency.get('primary_niche', 'Unknown')],
                ['Consistency Level', niche_consistency.get('consistency_level', 'Unknown')],
            ]
            
            consistency_table = Table(consistency_metrics, colWidths=[2.5*inch, 2*inch])
            consistency_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f3f4f6')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
            ]))
            
            story.append(consistency_table)
        
        # Authority signals
        authority_signals = credibility_data.get('authority_signals', {})
        if authority_signals:
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph("Authority Signals:", self.styles['ScoreHeader']))
            story.append(Spacer(1, 0.1*inch))
            
            for signal in authority_signals.get('authority_signals', []):
                story.append(Paragraph(f"• {signal}", self.styles['InsightText']))
        
        # Insights
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("Key Insights:", self.styles['ScoreHeader']))
        story.append(Spacer(1, 0.1*inch))
        
        for insight in credibility_data.get('insights', []):
            story.append(Paragraph(f"• {insight}", self.styles['InsightText']))
        
        return story
    
    def _create_recommendations_section(self, data: Dict[str, Any]) -> List:
        """Create recommendations section"""
        story = []
        
        recommendations = data.get('recommendations', {})
        
        # Header
        header = Paragraph("Recommendations & Next Steps", self.styles['SectionHeader'])
        story.append(header)
        story.append(Spacer(1, 0.2*inch))
        
        # Overall recommendation
        go_no_go = recommendations.get('go_no_go', 'UNKNOWN')
        risk_level = recommendations.get('risk_level', 'Unknown')
        
        recommendation_color = self._get_recommendation_color(go_no_go)
        
        recommendation_data = [
            ['Partnership Recommendation', go_no_go],
            ['Risk Level', risk_level],
            ['Overall Score', f"{recommendations.get('overall_score', 0):.1f}/100"],
        ]
        
        recommendation_table = Table(recommendation_data, colWidths=[3*inch, 2*inch])
        recommendation_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), recommendation_color),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 12),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ]))
        
        story.append(recommendation_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Specific recommendations
        specific_recommendations = recommendations.get('specific_recommendations', [])
        if specific_recommendations:
            story.append(Paragraph("Specific Recommendations:", self.styles['ScoreHeader']))
            story.append(Spacer(1, 0.1*inch))
            
            for rec in specific_recommendations:
                story.append(Paragraph(f"• {rec}", self.styles['RecommendationText']))
        
        # Next steps
        next_steps = recommendations.get('next_steps', [])
        if next_steps:
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph("Next Steps:", self.styles['ScoreHeader']))
            story.append(Spacer(1, 0.1*inch))
            
            for step in next_steps:
                story.append(Paragraph(f"• {step}", self.styles['RecommendationText']))
        
        return story
    
    def _get_score_color(self, score: float) -> HexColor:
        """Get color based on score"""
        if score >= 80:
            return HexColor('#10b981')  # Green
        elif score >= 60:
            return HexColor('#f59e0b')  # Yellow
        else:
            return HexColor('#ef4444')  # Red
    
    def _get_recommendation_color(self, recommendation: str) -> HexColor:
        """Get color based on recommendation"""
        if recommendation == "GO":
            return HexColor('#10b981')  # Green
        elif recommendation == "PROCEED WITH CAUTION":
            return HexColor('#f59e0b')  # Yellow
        else:  # NO-GO
            return HexColor('#ef4444')  # Red
    
    def _get_recommendation_text(self, score: float) -> str:
        """Get recommendation text based on score"""
        if score >= 80:
            return "Strong Partnership Candidate"
        elif score >= 60:
            return "Potential with Caution"
        else:
            return "Not Recommended"
    
    def _create_score_visualization(self, score: float, title: str) -> Table:
        """Create a simple score visualization"""
        # This is a simplified visualization - in a real implementation,
        # you might want to use more sophisticated charting libraries
        
        score_color = self._get_score_color(score)
        
        data = [
            [title, f'{score:.1f}/100'],
        ]
        
        table = Table(data, colWidths=[2*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, 0), score_color),
            ('TEXTCOLOR', (0, 0), (0, 0), colors.white),
            ('BACKGROUND', (1, 0), (1, 0), colors.lightgrey),
            ('TEXTCOLOR', (1, 0), (1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        
        return table