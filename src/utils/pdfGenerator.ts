import jsPDF from 'jspdf';
import html2canvas from 'html2canvas';
import { InfluencerData } from '../store/influencerStore';

export const generatePDFReport = async (analysis: InfluencerData): Promise<void> => {
  const pdf = new jsPDF('p', 'mm', 'a4');
  const pageWidth = pdf.internal.pageSize.getWidth();
  const pageHeight = pdf.internal.pageSize.getHeight();
  
  // Colors
  const primaryColor = [59, 130, 246]; // Blue
  const successColor = [16, 185, 129]; // Green
  const warningColor = [245, 158, 11]; // Yellow
  const dangerColor = [239, 68, 68]; // Red
  const grayColor = [107, 114, 128]; // Gray
  
  // Helper functions
  const addText = (text: string, x: number, y: number, fontSize: number = 12, color: number[] = [0, 0, 0], isBold: boolean = false) => {
    pdf.setFontSize(fontSize);
    pdf.setTextColor(color[0], color[1], color[2]);
    pdf.setFont(undefined, isBold ? 'bold' : 'normal');
    pdf.text(text, x, y);
  };
  
  const addRect = (x: number, y: number, width: number, height: number, color: number[] = [240, 240, 240]) => {
    pdf.setFillColor(color[0], color[1], color[2]);
    pdf.rect(x, y, width, height, 'F');
  };
  
  let yPosition = 20;
  
  // Header
  addText('SponsorScope.ai', pageWidth / 2, yPosition, 24, primaryColor, true);
  pdf.text('Influencer Credibility Report', pageWidth / 2, yPosition + 10, { align: 'center' });
  yPosition += 25;
  
  // Report Date
  addText(`Generated on: ${new Date().toLocaleDateString()}`, pageWidth / 2, yPosition, 10, grayColor);
  yPosition += 15;
  
  // Profile Section
  addRect(10, yPosition, pageWidth - 20, 40, [248, 250, 252]);
  addText('Profile Overview', 15, yPosition + 8, 16, primaryColor, true);
  addText(`Handle: @${analysis.handle}`, 15, yPosition + 18, 12);
  addText(`Platform: ${analysis.platform}`, 15, yPosition + 28, 12);
  addText(`Followers: ${analysis.profile.followers.toLocaleString()}`, pageWidth - 60, yPosition + 18, 12);
  addText(`Posts: ${analysis.profile.posts.toLocaleString()}`, pageWidth - 60, yPosition + 28, 12);
  yPosition += 50;
  
  // Overall Score
  addRect(10, yPosition, pageWidth - 20, 30, [219, 234, 254]);
  addText('Overall Credibility Score', 15, yPosition + 8, 14, primaryColor, true);
  
  const scoreColor = analysis.analysis.overallScore >= 85 ? successColor : 
                    analysis.analysis.overallScore >= 70 ? warningColor : dangerColor;
  addText(`${analysis.analysis.overallScore}/100`, pageWidth - 40, yPosition + 8, 20, scoreColor, true);
  yPosition += 40;
  
  // Recommendation
  addRect(10, yPosition, pageWidth - 20, 25);
  addText('Recommendation', 15, yPosition + 8, 12, primaryColor, true);
  
  const recColor = analysis.recommendations.goNoGo === 'GO' ? successColor :
                  analysis.recommendations.goNoGo === 'NO-GO' ? dangerColor : warningColor;
  addText(analysis.recommendations.goNoGo, pageWidth - 60, yPosition + 8, 12, recColor, true);
  yPosition += 35;
  
  // Executive Summary
  addText('Executive Summary', 15, yPosition + 5, 14, primaryColor, true);
  yPosition += 10;
  
  const splitSummary = pdf.splitTextToSize(analysis.recommendations.executiveSummary, pageWidth - 30);
  addText(splitSummary, 15, yPosition + 5, 10);
  yPosition += splitSummary.length * 4 + 10;
  
  // Four Pillars Analysis
  const pillars = [
    { 
      title: 'True Engagement Rate', 
      score: analysis.analysis.trueEngagement.score,
      data: analysis.analysis.trueEngagement
    },
    { 
      title: 'Audience Sentiment', 
      score: analysis.analysis.audienceSentiment.score,
      data: analysis.analysis.audienceSentiment
    },
    { 
      title: 'Brand Safety', 
      score: analysis.analysis.brandSafety.score,
      data: analysis.analysis.brandSafety
    },
    { 
      title: 'Niche Authority', 
      score: analysis.analysis.nicheCredibility.score,
      data: analysis.analysis.nicheCredibility
    }
  ];
  
  pillars.forEach((pillar, index) => {
    if (yPosition > pageHeight - 60) {
      pdf.addPage();
      yPosition = 20;
    }
    
    const pillarColor = pillar.score >= 85 ? successColor : 
                       pillar.score >= 70 ? warningColor : dangerColor;
    
    addRect(10, yPosition, pageWidth - 20, 25, [248, 250, 252]);
    addText(pillar.title, 15, yPosition + 8, 12, primaryColor, true);
    addText(`${pillar.score}/100`, pageWidth - 40, yPosition + 8, 12, pillarColor, true);
    yPosition += 30;
    
    // Add pillar-specific details
    if (pillar.title === 'True Engagement Rate') {
      addText(`Engagement Rate: ${(pillar.data as any).rate}%`, 15, yPosition + 3, 10);
      addText(`Benchmark: ${(pillar.data as any).benchmark}`, 15, yPosition + 8, 10);
      yPosition += 15;
    } else if (pillar.title === 'Audience Sentiment') {
      addText(`Positive: ${(pillar.data as any).positive}%`, 15, yPosition + 3, 10);
      addText(`Negative: ${(pillar.data as any).negative}%`, pageWidth - 60, yPosition + 3, 10);
      yPosition += 10;
    } else if (pillar.title === 'Brand Safety') {
      addText(`Safety Grade: ${(pillar.data as any).grade}`, 15, yPosition + 3, 10);
      addText(`Risk Level: ${(pillar.data as any).riskLevel}`, pageWidth - 60, yPosition + 3, 10);
      yPosition += 10;
    } else if (pillar.title === 'Niche Authority') {
      addText(`Purity Score: ${(pillar.data as any).purityScore}%`, 15, yPosition + 3, 10);
      addText(`Authority Level: ${(pillar.data as any).authorityLevel}`, pageWidth - 60, yPosition + 3, 10);
      yPosition += 10;
    }
    
    yPosition += 15;
  });
  
  // Key Strengths and Concerns
  if (yPosition > pageHeight - 80) {
    pdf.addPage();
    yPosition = 20;
  }
  
  addText('Key Strengths', 15, yPosition + 5, 14, successColor, true);
  yPosition += 10;
  
  analysis.recommendations.keyStrengths.forEach((strength, index) => {
    const splitStrength = pdf.splitTextToSize(`• ${strength}`, pageWidth - 30);
    addText(splitStrength, 15, yPosition + 3, 10);
    yPosition += splitStrength.length * 4 + 2;
  });
  
  yPosition += 10;
  
  if (yPosition > pageHeight - 40) {
    pdf.addPage();
    yPosition = 20;
  }
  
  addText('Areas of Concern', 15, yPosition + 5, 14, warningColor, true);
  yPosition += 10;
  
  analysis.recommendations.concerns.forEach((concern, index) => {
    const splitConcern = pdf.splitTextToSize(`• ${concern}`, pageWidth - 30);
    addText(splitConcern, 15, yPosition + 3, 10);
    yPosition += splitConcern.length * 4 + 2;
  });
  
  // Footer
  const totalPages = pdf.internal.pages.length - 1;
  for (let i = 1; i <= totalPages; i++) {
    pdf.setPage(i);
    addText(`Page ${i} of ${totalPages} | Generated by SponsorScope.ai`, pageWidth / 2, pageHeight - 10, 8, grayColor);
  }
  
  // Save the PDF
  const fileName = `sponsorscope-report-${analysis.handle}-${new Date().toISOString().split('T')[0]}.pdf`;
  pdf.save(fileName);
  
  return Promise.resolve();
};