"""
Report Generation Routes
Handles report generation and download endpoints
"""
from flask import Blueprint, request, jsonify, send_file, send_from_directory
from services.report_service import report_service
from services.database import db_service
from utils.auth import login_required
import os

report_bp = Blueprint('report', __name__)


@report_bp.route('/api/generate-report', methods=['POST'])
@login_required
def generate_report():
    """Generate a comprehensive DOCX report from search results"""
    print("=== REPORT GENERATION ENDPOINT CALLED ===")
    
    try:
        data = request.get_json()
        print(f"Received report generation request: {data.keys()}")
        
        # Check if report service is available
        if not report_service.is_available():
            return jsonify({
                'error': 'Report generation service not available. Please check GEMINI_API_KEY configuration.'
            }), 500
        
        # Validate required data
        if 'search_query' not in data:
            return jsonify({'error': 'Missing search_query in request data'}), 400
        
        print(f"🚀 Generating report for: {data['search_query']}")
        
        # Generate the complete report
        result = report_service.generate_complete_report(data)
        
        if not result.get('success'):
            return jsonify({
                'error': result.get('error', 'Report generation failed')
            }), 500
        
        print(f"✅ Report generated successfully: {result['filename']}")
        
        # Return success response with download information
        return jsonify({
            'success': True,
            'message': 'Report generated successfully',
            'filename': result['filename'],
            'download_url': f"/api/download-report/{result['filename']}",
            'file_size': result['file_size'],
            'product_name': result['product_name'],
            'generated_date': result['generated_date']
        })
        
    except Exception as e:
        print(f"ERROR in report generation: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Report generation failed: {str(e)}'}), 500


@report_bp.route('/api/download-report/<filename>', methods=['GET'])
def download_report(filename):
    """Download a generated report file"""
    try:
        # Security: Only allow downloading from reports directory
        reports_dir = os.path.join('data', 'reports')
        
        # Validate filename (prevent directory traversal)
        if '..' in filename or '/' in filename or '\\' in filename:
            return jsonify({'error': 'Invalid filename'}), 400
        
        # Check if file exists
        filepath = os.path.join(reports_dir, filename)
        if not os.path.exists(filepath):
            return jsonify({'error': 'Report file not found'}), 404
        
        print(f"📥 Serving report file: {filename}")
        
        # Send file for download
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        
    except Exception as e:
        print(f"ERROR downloading report: {str(e)}")
        return jsonify({'error': f'Failed to download report: {str(e)}'}), 500


@report_bp.route('/api/list-reports', methods=['GET'])
def list_reports():
    """List all available reports"""
    try:
        reports_dir = os.path.join('data', 'reports')
        
        if not os.path.exists(reports_dir):
            return jsonify({'reports': []})
        
        # Get all .docx files
        reports = []
        for filename in os.listdir(reports_dir):
            if filename.endswith('.docx'):
                filepath = os.path.join(reports_dir, filename)
                stat = os.stat(filepath)
                
                reports.append({
                    'filename': filename,
                    'size': stat.st_size,
                    'created': stat.st_ctime,
                    'download_url': f"/api/download-report/{filename}"
                })
        
        # Sort by creation time (newest first)
        reports.sort(key=lambda x: x['created'], reverse=True)
        
        return jsonify({
            'reports': reports,
            'count': len(reports)
        })
        
    except Exception as e:
        print(f"ERROR listing reports: {str(e)}")
        return jsonify({'error': f'Failed to list reports: {str(e)}'}), 500


@report_bp.route('/api/delete-report/<filename>', methods=['DELETE'])
def delete_report(filename):
    """Delete a report file"""
    try:
        # Security: Only allow deleting from reports directory
        reports_dir = os.path.join('data', 'reports')
        
        # Validate filename (prevent directory traversal)
        if '..' in filename or '/' in filename or '\\' in filename:
            return jsonify({'error': 'Invalid filename'}), 400
        
        # Check if file exists
        filepath = os.path.join(reports_dir, filename)
        if not os.path.exists(filepath):
            return jsonify({'error': 'Report file not found'}), 404
        
        # Delete the file
        os.remove(filepath)
        
        print(f"🗑️ Deleted report file: {filename}")
        
        return jsonify({
            'success': True,
            'message': f'Report {filename} deleted successfully'
        })
        
    except Exception as e:
        print(f"ERROR deleting report: {str(e)}")
        return jsonify({'error': f'Failed to delete report: {str(e)}'}), 500
