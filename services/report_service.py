"""
Report Generation Service
Generates comprehensive market research reports using Gemini AI and exports to DOCX format
"""
import google.generativeai as genai
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime
import os
import re
import time
from config import Config


class ReportService:
    """Service for generating comprehensive analysis reports"""
    
    def __init__(self):
        self.config = Config()
        if self.config.GEMINI_API_KEY:
            genai.configure(api_key=self.config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
        else:
            self.model = None
            print("⚠️  Gemini API key not configured - Report generation will be disabled")
    
    def is_available(self):
        """Check if report service is available"""
        return self.model is not None
    
    @staticmethod
    def sanitize_filename(filename):
        """Sanitize filename by removing or replacing invalid characters for Windows"""
        # Remove or replace invalid characters: < > : " / \ | ? *
        invalid_chars = r'[<>:"/\\|?*]'
        sanitized = re.sub(invalid_chars, '_', filename)
        
        # Remove leading/trailing spaces and dots
        sanitized = sanitized.strip('. ')
        
        # Replace multiple underscores with single underscore
        sanitized = re.sub(r'_+', '_', sanitized)
        
        # Limit filename length
        max_length = 150
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length]
        
        # Ensure filename is not empty
        if not sanitized:
            sanitized = 'report'
        
        return sanitized
    
    def generate_report_content(self, search_data):
        """Generate comprehensive report content using Gemini AI"""
        if not self.is_available():
            raise Exception("Report service not available - Gemini API key not configured")
        
        try:
            print("🤖 Generating comprehensive report content with Gemini AI...")
            
            # Extract key information from search data
            product_name = search_data.get('search_query', 'Unknown Product')
            total_comments = search_data.get('total_comments', 0)
            total_replies = search_data.get('total_replies', 0)
            grand_total = search_data.get('grand_total', 0)
            unique_comments = search_data.get('unique_comments', 0)
            search_type = search_data.get('search_type', 'standard')
            
            print(f"📊 Search Data Summary:")
            print(f"   Product: {product_name}")
            print(f"   Search Type: {search_type}")
            print(f"   Total Comments: {total_comments}")
            print(f"   Total Replies: {total_replies}")
            print(f"   Grand Total: {grand_total}")
            print(f"   Unique Comments: {unique_comments}")
            
            # Extract ALL comments from search data - comprehensive approach for YouTube data
            all_comments = []
            
            print("🔍 Extracting comments from search data...")
            
            # Method 1: Handle YouTube data structure (primary source)
            if 'youtube_data' in search_data and search_data['youtube_data']:
                youtube_data = search_data['youtube_data']
                print(f"   Found {len(youtube_data)} videos in youtube_data")
                
                for video in youtube_data:
                    # Extract comments from each video
                    if 'comments' in video and video['comments']:
                        video_comments = video['comments']
                        print(f"   Video has {len(video_comments)} comments")
                        
                        for comment in video_comments:
                            if isinstance(comment, dict):
                                # Extract main comment text
                                comment_text = comment.get('text', '').strip()
                                if comment_text and len(comment_text) > 5:  # Filter out very short comments
                                    all_comments.append(comment_text)
                                
                                # Extract replies
                                if 'replies' in comment and comment['replies']:
                                    for reply in comment['replies']:
                                        if isinstance(reply, dict):
                                            reply_text = reply.get('text', '').strip()
                                            if reply_text and len(reply_text) > 5:
                                                all_comments.append(f"Reply: {reply_text}")
                            
                            elif isinstance(comment, str) and len(comment.strip()) > 5:
                                all_comments.append(comment.strip())
                    
                    # Also extract video description if substantial
                    video_info = video.get('video_info', {})
                    description = video_info.get('description', '').strip()
                    if description and len(description) > 50:  # Only substantial descriptions
                        all_comments.append(f"Video Description: {description}")
            
            # Method 2: Check for 'raw_comments' field (fallback)
            if 'raw_comments' in search_data and search_data['raw_comments']:
                raw_comments = search_data['raw_comments']
                print(f"   Found {len(raw_comments)} in 'raw_comments' field")
                for comment in raw_comments:
                    if isinstance(comment, dict):
                        text = comment.get('text', comment.get('comment', ''))
                        if text and text.strip() and text not in all_comments:
                            all_comments.append(text.strip())
                    elif isinstance(comment, str) and comment.strip() and comment not in all_comments:
                        all_comments.append(comment.strip())
            
            # Method 3: Check for 'comments' field (formatted comments)
            if 'comments' in search_data and search_data['comments']:
                comments_list = search_data['comments']
                print(f"   Found {len(comments_list)} in 'comments' field")
                for comment in comments_list:
                    if isinstance(comment, dict):
                        # Try multiple text fields
                        text = (comment.get('full_text') or 
                               comment.get('text') or 
                               comment.get('comment') or '')
                        if text and text.strip() and text not in all_comments:
                            all_comments.append(text.strip())
                    elif isinstance(comment, str) and comment.strip() and comment not in all_comments:
                        all_comments.append(comment.strip())
            
            # Method 4: Extract from videos/posts structure (legacy support)
            videos = search_data.get('videos', [])
            if videos:
                print(f"   Found {len(videos)} videos/posts in legacy structure")
                for video in videos:
                    video_comments = video.get('comments', [])
                    for comment in video_comments:
                        if isinstance(comment, dict):
                            text = comment.get('text', comment.get('comment', ''))
                            if text and text.strip() and text not in all_comments:
                                all_comments.append(text.strip())
                        elif isinstance(comment, str) and comment.strip() and comment not in all_comments:
                            all_comments.append(comment.strip())
            
            # Remove duplicates while preserving order
            unique_comments_list = []
            seen = set()
            for comment in all_comments:
                if comment not in seen:
                    unique_comments_list.append(comment)
                    seen.add(comment)
            
            all_comments = unique_comments_list
            
            print(f"✅ Extracted {len(all_comments)} unique comments for analysis")
            
            # Debug: Show sample comments
            if all_comments:
                print("📝 Sample comments:")
                for i, comment in enumerate(all_comments[:3]):
                    preview = comment[:100] + ('...' if len(comment) > 100 else '')
                    print(f"   {i+1}: {preview}")
            else:
                print("⚠️  No comments found in any data structure!")
            
            # If no comments found, provide fallback
            if not all_comments:
                print("⚠️  Warning: No comments found in search data!")
                all_comments = ["No customer feedback data available for analysis."]
            
            # Smart sampling for AI analysis (to avoid token limits while maintaining diversity)
            max_comments_for_ai = 300  # Increased limit for better analysis
            
            if len(all_comments) > max_comments_for_ai:
                print(f"📊 Sampling {max_comments_for_ai} comments from {len(all_comments)} total for AI analysis")
                
                # Stratified sampling: first quarter, middle quarter, last quarter
                quarter_size = len(all_comments) // 4
                sampled_comments = []
                
                # First quarter (recent/most relevant comments)
                sampled_comments.extend(all_comments[:quarter_size])
                
                # Middle section (diverse opinions)
                mid_start = len(all_comments) // 2 - quarter_size // 2
                mid_end = len(all_comments) // 2 + quarter_size // 2
                sampled_comments.extend(all_comments[mid_start:mid_end])
                
                # Last quarter (recent comments)
                sampled_comments.extend(all_comments[-quarter_size:])
                
                # Remove duplicates while preserving order
                seen = set()
                all_comments = [x for x in sampled_comments if not (x in seen or seen.add(x))]
                
                print(f"✅ Sampled down to {len(all_comments)} diverse comments")
            else:
                print(f"📊 Using all {len(all_comments)} comments for AI analysis")
            
            # Combine comments for analysis with better formatting
            comments_text = "\n\n".join([f"[{i+1}] {comment}" 
                                         for i, comment in enumerate(all_comments)])
            
            # Ensure we have substantial content
            if len(comments_text) < 500:
                comments_text = "Limited customer feedback available for analysis. " + comments_text
            
            print(f"📝 Prepared {len(all_comments)} comments ({len(comments_text)} characters) for Gemini analysis")
            
            print(f"📝 Using {len(all_comments)} comments ({len(comments_text)} characters) for AI analysis")
            
            # Create comprehensive prompt for report generation
            prompt = f"""
            Generate a comprehensive market research report for "{product_name}" based on customer feedback analysis.
            
            DATA SUMMARY:
            - Product/Service: {product_name}
            - Total Comments Analyzed: {total_comments:,}
            - Total Replies Analyzed: {total_replies:,}
            - Grand Total Data Points: {grand_total:,}
            - Unique Comments: {unique_comments:,}
            - Analysis Type: {search_type.upper()}
            - Comments Sample Size: {len(all_comments)}
            
            CUSTOMER FEEDBACK DATA:
            {comments_text}
            
            IMPORTANT: This is real customer feedback about purchasing/buying decisions, product reviews, and user experiences. Analyze this data to provide insights about whether customers recommend buying this product, their satisfaction levels, common complaints, and overall sentiment.
            
            Generate a detailed professional market research report with the following sections:
            
            1. EXECUTIVE SUMMARY (2-3 paragraphs)
               - Brief overview of the product based on customer feedback
               - Key findings from the analysis
               - Overall customer sentiment and recommendation (BUY/AVOID/CONSIDER)
               - Most important insights for potential buyers
            
            2. METHODOLOGY (1-2 paragraphs)
               - Data collection approach and sources
               - Sample size and analysis methods
               - Time period and scope of feedback
            
            3. SENTIMENT ANALYSIS (3-4 paragraphs)
               - Overall sentiment breakdown (Positive/Neutral/Negative percentages based on feedback)
               - Emotional tone analysis from customer comments
               - Customer satisfaction levels and enthusiasm indicators
               - Confidence score in the overall recommendation
            
            4. KEY FINDINGS (Detailed bullet points)
               - Top 5-7 Strengths/Positive Aspects mentioned by customers
               - Top 5-7 Weaknesses/Negative Aspects and complaints
               - Common themes and patterns in feedback
               - Unexpected insights or surprising findings
            
            5. DETAILED THEMATIC ANALYSIS (3-5 subsections)
               For each major theme identified in customer feedback:
               - Theme description and frequency
               - Representative customer quotes
               - Impact on purchase decision
               - Customer recommendations related to this theme
            
            6. COMPETITIVE POSITIONING (2-3 paragraphs)
               - How this product compares to alternatives mentioned by customers
               - Unique selling points highlighted by users
               - Areas where competitors perform better
               - Market positioning insights from customer perspective
            
            7. CUSTOMER PAIN POINTS (Detailed analysis)
               - Most frequently mentioned problems and frustrations
               - Critical issues affecting customer satisfaction
               - Quality/durability concerns
               - Customer service and support issues
               - Price/value concerns and buyer's remorse factors
            
            8. CUSTOMER SATISFACTION DRIVERS (Detailed analysis)
               - What customers love most about the product
               - Features that exceed expectations
               - Brand perception and loyalty factors
               - Post-purchase satisfaction indicators
            
            9. PURCHASE RECOMMENDATIONS (Structured)
               - Who should buy this product (ideal customer profile)
               - Who should avoid this product and why
               - Optimal use cases and scenarios
               - Best practices for potential buyers
               - Alternative products customers recommend instead
            
            10. RISK ASSESSMENT (2-3 paragraphs)
                - Potential risks in purchasing based on customer experiences
                - Common buyer's remorse factors mentioned
                - Long-term ownership concerns
                - Warranty and support reliability issues
            
            11. CONCLUSION (2 paragraphs)
                - Summary of key insights from customer feedback
                - Final verdict with confidence score
                - Action items for potential buyers
            
            FORMATTING REQUIREMENTS:
            - Use clear section headers without markdown symbols
            - Write in professional, objective tone
            - Include specific percentages and statistics where supported by data
            - Use bullet points for lists (use - or • symbols)
            - Provide actionable insights based on real customer feedback
            - Make it suitable for a professional market research report
            - Each section should be detailed and comprehensive
            - Focus on purchase decisions and buying recommendations
            - Base all analysis on the actual customer comments provided
            
            Generate the complete report content now:
            """
            
            print("📝 Sending request to Gemini AI for report generation...")
            print(f"   Prompt length: {len(prompt)} characters")
            
            try:
                # Add timeout and error handling for Gemini API call
                start_time = time.time()
                
                # Set a reasonable timeout for the API call (5 minutes)
                response = self.model.generate_content(prompt, request_options={"timeout": 300})
                
                end_time = time.time()
                duration = end_time - start_time
                print(f"   Gemini API call completed in {duration:.2f} seconds")
                
                report_content = response.text.strip()
                
                print(f"✅ Report content generated successfully ({len(report_content)} characters)")
                
            except Exception as api_error:
                print(f"❌ Gemini API Error: {str(api_error)}")
                print(f"   Error type: {type(api_error).__name__}")
                
                # Try to provide a fallback response
                fallback_content = f"""
EXECUTIVE SUMMARY

We encountered an error while generating the detailed report for "{product_name}". However, based on the available data, we can provide some basic insights.

Data Summary:
- Total Comments Analyzed: {total_comments:,}
- Total Replies Analyzed: {total_replies:,}
- Grand Total Data Points: {grand_total:,}
- Unique Comments: {unique_comments:,}
- Search Type: {search_type.upper()}

Error Details: {str(api_error)}

METHODOLOGY

This report was intended to be generated using advanced AI analysis of customer feedback data collected from various sources. The analysis would have included sentiment analysis, thematic categorization, and detailed insights into customer satisfaction and purchase recommendations.

Due to the API error, we recommend retrying the report generation or checking the Gemini API configuration.

CONCLUSION

Please try generating the report again. If the error persists, check your API key configuration and network connectivity.
"""
                report_content = fallback_content.strip()
                print("⚠️  Using fallback report content due to API error")
            
            # Clean markdown formatting if present
            report_content = self._clean_markdown(report_content)
            print(f"✅ Markdown cleaned ({len(report_content)} characters)")
            
            # Parse the report into sections for structured document creation
            report_data = {
                'product_name': product_name,
                'generated_date': datetime.now().strftime('%B %d, %Y'),
                'report_content': report_content,
                'statistics': {
                    'total_comments': total_comments,
                    'total_replies': total_replies,
                    'grand_total': grand_total,
                    'unique_comments': unique_comments,
                    'search_type': search_type,
                    'comments_analyzed': len(all_comments)
                },
                'metadata': search_data
            }
            
            return report_data
            
        except Exception as e:
            print(f"❌ Error generating report: {e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Failed to generate report: {str(e)}")
    
    @staticmethod
    def _clean_markdown(text):
        """Remove markdown formatting from text"""
        # Remove bold
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'__(.+?)__', r'\1', text)
        
        # Remove italic
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        text = re.sub(r'_(.+?)_', r'\1', text)
        
        # Remove headers
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
        
        # Remove inline code
        text = re.sub(r'`(.+?)`', r'\1', text)
        
        # Remove code blocks
        text = re.sub(r'```[\s\S]*?```', '', text)
        
        # Clean bullet points
        text = re.sub(r'^\s*[-\*\+]\s+', '  ', text, flags=re.MULTILINE)
        
        # Remove links
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
        
        # Remove horizontal rules
        text = re.sub(r'^[\-\*_]{3,}$', '', text, flags=re.MULTILINE)
        
        # Clean extra blank lines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text.strip()
    
    def create_docx_report(self, report_data, output_filename=None):
        """Create professionally formatted DOCX report"""
        try:
            print("📄 Creating DOCX document...")
            
            doc = Document()
            self._setup_document_styles(doc)
            self._add_report_header(doc, report_data)
            self._add_report_content(doc, report_data)
            self._add_report_footer(doc, report_data)
            
            # Generate filename
            if not output_filename:
                product_name_clean = self.sanitize_filename(report_data['product_name'])
                product_name_clean = product_name_clean.replace(' ', '_').lower()
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_filename = f"report_{product_name_clean}_{timestamp}.docx"
            else:
                output_filename = self.sanitize_filename(output_filename)
                if not output_filename.endswith('.docx'):
                    output_filename += '.docx'
            
            # Save document
            reports_dir = os.path.join(self.config.DATA_DIRECTORY, 'reports')
            os.makedirs(reports_dir, exist_ok=True)
            
            output_path = os.path.join(reports_dir, output_filename)
            doc.save(output_path)
            
            print(f"✅ Report saved to: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Error creating DOCX: {e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Failed to create DOCX report: {str(e)}")
    
    def _setup_document_styles(self, doc):
        """Configure document styles"""
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Calibri'
        font.size = Pt(11)
        
        heading1 = doc.styles['Heading 1']
        heading1.font.size = Pt(18)
        heading1.font.color.rgb = RGBColor(0, 51, 102)
        heading1.font.bold = True
        
        heading2 = doc.styles['Heading 2']
        heading2.font.size = Pt(14)
        heading2.font.color.rgb = RGBColor(0, 102, 204)
        heading2.font.bold = True
    
    def _add_report_header(self, doc, report_data):
        """Add professional report header"""
        title = doc.add_heading('COMPREHENSIVE PRODUCT ANALYSIS REPORT', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title.runs[0]
        title_run.font.color.rgb = RGBColor(0, 51, 102)
        title_run.font.size = Pt(24)
        
        product_heading = doc.add_heading(report_data['product_name'].upper(), 1)
        product_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        subtitle = doc.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle_run = subtitle.add_run(
            f"AI-Powered Market Research & Sentiment Analysis\n"
            f"{report_data['statistics']['search_type'].upper()} ANALYSIS MODE"
        )
        subtitle_run.font.size = Pt(12)
        subtitle_run.font.color.rgb = RGBColor(102, 102, 102)
        subtitle_run.italic = True
        
        date_para = doc.add_paragraph()
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        date_run = date_para.add_run(f"Report Generated: {report_data['generated_date']}")
        date_run.font.size = Pt(10)
        date_run.font.color.rgb = RGBColor(128, 128, 128)
        
        doc.add_paragraph()
    
    def _add_metadata_section(self, doc, report_data):
        """Add metadata and statistics section"""
        doc.add_heading('Analysis Overview', 1)
        
        stats = report_data['statistics']
        
        table = doc.add_table(rows=5, cols=2)
        table.style = 'Light Grid Accent 1'
        
        metrics = [
            ('Total Comments Analyzed', f"{stats['total_comments']:,}"),
            ('Total Replies Analyzed', f"{stats['total_replies']:,}"),
            ('Grand Total Data Points', f"{stats['grand_total']:,}"),
            ('Unique Comments', f"{stats['unique_comments']:,}"),
            ('Analysis Type', stats['search_type'].upper())
        ]
        
        for i, (label, value) in enumerate(metrics):
            row = table.rows[i]
            row.cells[0].text = label
            row.cells[1].text = str(value)
            
            for cell in row.cells:
                cell.paragraphs[0].runs[0].font.size = Pt(10)
                cell.paragraphs[0].runs[0].font.bold = True if cell == row.cells[0] else False
        
        doc.add_paragraph()
    
    def _add_report_content(self, doc, report_data):
        """Add the main report content"""
        content = report_data['report_content']
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect headings
            if line.isupper() and len(line) < 100:
                doc.add_heading(line, 1)
            elif line.startswith(tuple(f"{i}." for i in range(1, 20))):
                doc.add_heading(line, 1)
            elif line.startswith('-') or line.startswith('•'):
                para = doc.add_paragraph(line[1:].strip(), style='List Bullet')
                para.paragraph_format.left_indent = Inches(0.25)
            elif line.startswith('  -') or line.startswith('  •'):
                para = doc.add_paragraph(line[3:].strip(), style='List Bullet 2')
                para.paragraph_format.left_indent = Inches(0.5)
            else:
                doc.add_paragraph(line)
        
        doc.add_paragraph()
    
    def _add_report_footer(self, doc, report_data):
        """Add report footer"""
        doc.add_page_break()
        
        doc.add_heading('Disclaimer', 2)
        disclaimer_text = (
            "This report is generated using AI-powered analysis of publicly available customer "
            "feedback. Insights should be used as one factor in purchase decisions. "
            "Individual experiences may vary."
        )
        doc.add_paragraph(disclaimer_text)
        
        doc.add_paragraph()
        footer = doc.add_paragraph()
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer_run = footer.add_run(
            f"Generated by GetOpinion.tech\n"
            f"© {datetime.now().year} - All Rights Reserved"
        )
        footer_run.font.size = Pt(9)
        footer_run.font.color.rgb = RGBColor(128, 128, 128)
        footer_run.italic = True
    
    def generate_complete_report(self, search_data):
        """Complete workflow: Generate content and create DOCX report"""
        try:
            print("🚀 Starting complete report generation...")

            # If batch_id is provided, load data from JSON file first
            if 'batch_id' in search_data:
                batch_id = search_data['batch_id']
                print(f"📂 Loading data from JSON file using batch_id: {batch_id}")

                # Find the JSON file with this batch_id
                data_dir = os.path.join(os.getcwd(), 'data')
                json_file = None

                if os.path.exists(data_dir):
                    for filename in os.listdir(data_dir):
                        if filename.endswith('.json') and batch_id in filename:
                            json_file = os.path.join(data_dir, filename)
                            break

                if json_file and os.path.exists(json_file):
                    print(f"✅ Found JSON file: {json_file}")
                    from utils.file_utils import load_from_json_file
                    loaded_data = load_from_json_file(json_file)

                    if loaded_data:
                        print("✅ Data loaded from JSON file successfully")
                        # Merge loaded data with search_data
                        search_data = {**loaded_data, **search_data}
                    else:
                        print("❌ Failed to load data from JSON file, using provided data")
                else:
                    print(f"❌ JSON file not found for batch_id: {batch_id}, using provided data")

            report_data = self.generate_report_content(search_data)
            output_path = self.create_docx_report(report_data)

            relative_path = os.path.relpath(output_path, start=os.getcwd())

            result = {
                'success': True,
                'filepath': output_path,
                'relative_path': relative_path,
                'filename': os.path.basename(output_path),
                'product_name': report_data['product_name'],
                'generated_date': report_data['generated_date'],
                'file_size': os.path.getsize(output_path)
            }

            print(f"🎉 Report generation completed!")
            print(f"   File: {result['filename']}")
            print(f"   Size: {result['file_size'] / 1024:.2f} KB")

            return result
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return {
                'success': False,
                'error': str(e)
            }


# Global report service instance
report_service = ReportService()
