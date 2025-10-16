"""
Main search routes for the YouTube Scrapping API
Handles search requests and AI-powered query generation
"""
import time
from flask import Blueprint, request, jsonify
from services.ai_service import ai_service
from services.comment_fetcher import comment_fetcher
from services.quick_search_service import quick_search_service
from utils.helpers import validate_query, format_duration, get_current_timestamp
from utils.auth import login_required

search_bp = Blueprint('search', __name__)


@search_bp.route('/quick-search', methods=['POST'])
@login_required
def quick_search():
    """Quick search endpoint - fast search with 5 videos and 5 Reddit posts"""
    print("=== QUICK SEARCH ENDPOINT CALLED ===")
    
    try:
        data = request.get_json()
        print(f"Received data: {data}")
        
        original_query = data.get('query', '').strip()
        print(f"Original Query: '{original_query}'")

        # Validate query
        is_valid, validation_message = validate_query(original_query)
        if not is_valid:
            print(f"ERROR: Invalid query - {validation_message}")
            return jsonify({'error': validation_message}), 400

        print(f"⚡ Starting quick search for: '{original_query}'")
        
        # Use the new quick search service
        result = quick_search_service.quick_search_combined(original_query)
        
        if not result['comments']:
            return jsonify({'error': 'No comments found!'}), 404

        # Format comments for display
        formatted_comments = quick_search_service.format_comments_for_display(result)

        print(f"✅ Quick search completed successfully!")
        print(f"📊 Found {len(formatted_comments)} comments to display")

        # Prepare response optimized for quick display
        response = {
            'search_query': original_query,
            'search_type': 'quick',
            'comments': formatted_comments,
            'raw_comments': result['comments'],  # Full data if needed
            'summary': result['summary'],
            'display_ready': True,
            'timestamp': result['timestamp'],
            'processing_complete': True
        }

        return jsonify(response)

    except Exception as e:
        print(f"ERROR in quick search endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Quick search failed: {str(e)}'}), 500


@search_bp.route('/search', methods=['POST'])
def search():
    """Main AI-powered multi-query search endpoint"""
    print("=== AI-POWERED MULTI-QUERY SEARCH ENDPOINT CALLED ===")
    
    try:
        data = request.get_json()
        print(f"Received data: {data}")
        
        original_query = data.get('query', '').strip()
        print(f"Original Query: '{original_query}'")

        # Validate query
        is_valid, validation_message = validate_query(original_query)
        if not is_valid:
            print(f"ERROR: Invalid query - {validation_message}")
            return jsonify({'error': validation_message}), 400

        print("🤖 Generating query variations with Gemini AI...")
        start_time = time.time()

        # Generate query variations using AI
        query_variations = ai_service.generate_query_variations(
            original_query, 
            num_variations=data.get('num_variations', 5)
        )

        if not query_variations:
            return jsonify({'error': 'Failed to generate query variations!'}), 500

        print(f"✅ Generated {len(query_variations)} query variations")

        print("🚀 Starting multi-query aggregation...")

        # Process all query variations and aggregate results
        target_comments = data.get('target_comments', 50000)
        aggregation_result = comment_fetcher.fetch_multiple_queries_aggregated(
            queries=query_variations,
            target_total_comments=target_comments
        )

        # End timing
        end_time = time.time()
        latency_seconds = end_time - start_time

        if not aggregation_result['videos']:
            return jsonify({'error': 'No content found from any query variation!'}), 404

        # Extract final results
        total_comments = aggregation_result['total_processed_comments']
        total_replies = aggregation_result['total_processed_replies']
        grand_total = aggregation_result['grand_total']
        unique_count = aggregation_result['unique_count']
        unique_comments = aggregation_result['unique_comments']

        print(f"🎯 Final Results:")
        print(f"   Total comments processed: {total_comments}")
        print(f"   Total replies processed: {total_replies}")
        print(f"   Grand total processed: {grand_total}")
        print(f"   Unique comments: {unique_count}")
        print(f"   Target achieved: {aggregation_result['target_achieved']}")
        print(f"   Successful queries: {aggregation_result['successful_queries']}")
        print(f"   Failed queries: {aggregation_result['failed_queries']}")
        print(f"   Total latency: {format_duration(latency_seconds)}")

        # Save unified data
        print("💾 Saving unified data...")
        save_result, combined_data = comment_fetcher.save_unified_data(
            original_query,
            aggregation_result['videos'],
            unique_comments,
            unique_count,
            total_replies,
            grand_total,
            ['youtube', 'reddit']
        )

        print(f"✅ Data saved with result: {save_result}")

        # Calculate additional stats
        youtube_videos = [v for v in aggregation_result['videos'] if v.get('source') == 'youtube']
        reddit_posts = [v for v in aggregation_result['videos'] if v.get('source') == 'reddit']

        result = {
            'search_query': original_query,
            'query_variations_generated': len(query_variations),
            'batch_id': combined_data['batch_id'] if combined_data else None,
            'sources': ['youtube', 'reddit'],
            'total_youtube_videos': len(youtube_videos),
            'total_reddit_posts': len(reddit_posts),
            'total_comments': total_comments,
            'total_replies': total_replies,
            'grand_total': grand_total,
            'unique_comments': unique_count,
            'videos': aggregation_result['videos'],
            'saved_to': save_result,
            'storage_type': 'mongodb',
            'target_achieved': aggregation_result['target_achieved'],
            'successful_queries': aggregation_result['successful_queries'],
            'failed_queries': aggregation_result['failed_queries'],
            'latency_seconds': round(latency_seconds, 2),
            'query_results': aggregation_result['query_results'],
            'processing_complete': True,
            'ai_powered': True,
            'timestamp': get_current_timestamp()
        }

        print("🎉 AI-powered multi-query search completed successfully!")
        return jsonify(result)

    except Exception as e:
        print(f"ERROR in AI search endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'AI-powered search failed: {str(e)}'}), 500


@search_bp.route('/search/simple', methods=['POST'])
def simple_search():
    """Simple search endpoint for single query without AI variations"""
    print("=== SIMPLE SEARCH ENDPOINT CALLED ===")
    
    try:
        data = request.get_json()
        query = data.get('query', '').strip()

        # Validate query
        is_valid, validation_message = validate_query(query)
        if not is_valid:
            return jsonify({'error': validation_message}), 400

        print(f"🔍 Starting simple search for: '{query}'")
        start_time = time.time()

        # Fetch comments using single query
        result = comment_fetcher.fetch_all_comments_parallel(
            query=query,
            min_total_comments=data.get('target_comments', 10000),
            max_retries=data.get('max_retries', 2)
        )

        end_time = time.time()
        latency_seconds = end_time - start_time

        if not result['videos']:
            return jsonify({'error': 'No content found!'}), 404

        # Get unique comments
        unique_comments, unique_count, total_replies = comment_fetcher.get_unique_comments_unified(result['videos'])

        # Save data
        save_result, combined_data = comment_fetcher.save_unified_data(
            query,
            result['videos'],
            unique_comments,
            unique_count,
            total_replies,
            result['total_comments'],
            result['sources']
        )

        response = {
            'search_query': query,
            'batch_id': combined_data['batch_id'] if combined_data else None,
            'sources': result['sources'],
            'total_comments': result['total_comments'],
            'total_replies': result['total_replies'],
            'grand_total': result['grand_total'],
            'unique_comments': unique_count,
            'videos': result['videos'],
            'saved_to': save_result,
            'target_achieved': result['target_achieved'],
            'attempts_made': result['attempts_made'],
            'latency_seconds': round(latency_seconds, 2),
            'processing_complete': True,
            'ai_powered': False,
            'timestamp': get_current_timestamp()
        }

        print("✅ Simple search completed successfully!")
        return jsonify(response)

    except Exception as e:
        print(f"ERROR in simple search endpoint: {str(e)}")
        return jsonify({'error': f'Simple search failed: {str(e)}'}), 500


@search_bp.route('/search/status/<batch_id>', methods=['GET'])
def get_search_status(batch_id):
    """Get status of a search operation by batch ID"""
    try:
        from services.database import db_service
        
        result = db_service.get_search_result(batch_id)
        
        if not result:
            return jsonify({'error': 'Search result not found'}), 404
        
        return jsonify({
            'batch_id': batch_id,
            'status': 'completed',
            'result': result
        })
        
    except Exception as e:
        print(f"Error getting search status for {batch_id}: {e}")
        return jsonify({'error': str(e)}), 500


@search_bp.route('/advanced-search', methods=['POST'])
def advanced_search():
    """Advanced search endpoint with 20 query variations and target comment selection"""
    print("=== ADVANCED SEARCH ENDPOINT CALLED ===")
    
    try:
        data = request.get_json()
        print(f"Received data: {data}")
        
        original_query = data.get('query', '').strip()
        target_comments = data.get('target_comments', data.get('target', 25000))  # Support both parameter names
        
        print(f"Original Query: '{original_query}'")
        print(f"Target Comments: {target_comments}")

        # Validate query
        is_valid, validation_message = validate_query(original_query)
        if not is_valid:
            print(f"ERROR: Invalid query - {validation_message}")
            return jsonify({'error': validation_message}), 400

        print("🤖 Generating 20 query variations with Gemini AI...")
        start_time = time.time()
        
        # Check if AI service is available
        if not ai_service.is_available():
            print("❌ AI service not available - check GEMINI_API_KEY configuration")
            return jsonify({'error': 'AI service not available. Please check GEMINI_API_KEY configuration.'}), 500

        # Generate exactly 20 query variations for advanced search
        try:
            query_variations = ai_service.generate_query_variations(
                original_query, 
                num_variations=20
            )
        except Exception as e:
            print(f"❌ Error generating query variations: {e}")
            return jsonify({'error': f'Failed to generate query variations: {str(e)}'}), 500

        if not query_variations:
            print("❌ No query variations generated")
            return jsonify({'error': 'Failed to generate query variations! AI service returned empty result.'}), 500

        print(f"✅ Generated {len(query_variations)} query variations")
        print(f"Query variations: {query_variations}")

        print(f"🚀 Starting advanced search with target {target_comments} comments...")

        # Process all query variations and aggregate results
        try:
            aggregation_result = comment_fetcher.fetch_multiple_queries_aggregated(
                queries=query_variations,
                target_total_comments=target_comments
            )
        except Exception as e:
            print(f"❌ Error during comment aggregation: {e}")
            # Return partial results if any were collected
            return jsonify({
                'error': f'Analysis failed during processing: {str(e)}',
                'partial_data': True,
                'search_query': original_query,
                'query_variations_generated': len(query_variations),
                'total_comments': 0,
                'message': 'Search failed but basic data is available'
            }), 500

        # End timing
        end_time = time.time()
        latency_seconds = end_time - start_time

        # Always return results, even if no content found or target not reached
        total_comments = aggregation_result.get('total_processed_comments', 0)
        total_replies = aggregation_result.get('total_processed_replies', 0)
        grand_total = aggregation_result.get('grand_total', 0)
        unique_count = aggregation_result.get('unique_count', 0)
        unique_comments = aggregation_result.get('unique_comments', [])
        videos = aggregation_result.get('videos', [])

        if not videos and total_comments == 0:
            # Still return a response with the attempt information
            return jsonify({
                'error': 'No content found from any query variation',
                'search_query': original_query,
                'query_variations_generated': len(query_variations),
                'query_variations': query_variations,
                'target_comments': target_comments,
                'total_comments': 0,
                'total_replies': 0,
                'grand_total': 0,
                'unique_comments': 0,
                'successful_queries': aggregation_result.get('successful_queries', 0),
                'failed_queries': aggregation_result.get('failed_queries', len(query_variations)),
                'latency_seconds': round(latency_seconds, 2),
                'processing_complete': True,
                'partial_results': True,
                'message': 'Search completed but no data was found',
                'timestamp': get_current_timestamp()
            }), 200  # Return 200 so frontend can display the information

        # Extract final results
        total_comments = aggregation_result['total_processed_comments']
        total_replies = aggregation_result['total_processed_replies']
        grand_total = aggregation_result['grand_total']
        unique_count = aggregation_result['unique_count']
        unique_comments = aggregation_result['unique_comments']

        print(f"🎯 Advanced Search Final Results:")
        print(f"   Total comments processed: {total_comments}")
        print(f"   Total replies processed: {total_replies}")
        print(f"   Grand total processed: {grand_total}")
        print(f"   Unique comments: {unique_count}")
        print(f"   Target achieved: {aggregation_result['target_achieved']}")
        print(f"   Successful queries: {aggregation_result['successful_queries']}")
        print(f"   Failed queries: {aggregation_result['failed_queries']}")
        print(f"   Total latency: {format_duration(latency_seconds)}")

        # Save unified data with advanced search prefix
        print("💾 Saving advanced search data...")
        save_result, combined_data = comment_fetcher.save_unified_data(
            f"advanced_{original_query}",
            aggregation_result['videos'],
            unique_comments,
            unique_count,
            total_replies,
            grand_total,
            ['youtube', 'reddit']
        )

        print(f"✅ Advanced search data saved with result: {save_result}")

        # Calculate additional stats
        youtube_videos = [v for v in aggregation_result['videos'] if v.get('source') == 'youtube']
        reddit_posts = [v for v in aggregation_result['videos'] if v.get('source') == 'reddit']

        result = {
            'search_query': original_query,
            'search_type': 'advanced',
            'query_variations_generated': len(query_variations),
            'query_variations': query_variations,
            'target_comments': target_comments,
            'batch_id': combined_data['batch_id'] if combined_data else None,
            'sources': ['youtube', 'reddit'],
            'total_youtube_videos': len(youtube_videos),
            'total_reddit_posts': len(reddit_posts),
            'total_comments': total_comments,
            'total_replies': total_replies,
            'grand_total': grand_total,
            'unique_comments': unique_count,
            'videos': aggregation_result['videos'][:50],  # Limit videos in response for performance
            'total_videos_found': len(aggregation_result['videos']),
            'saved_to': save_result,
            'storage_type': 'mongodb',
            'target_achieved': aggregation_result['target_achieved'],
            'successful_queries': aggregation_result['successful_queries'],
            'failed_queries': aggregation_result['failed_queries'],
            'latency_seconds': round(latency_seconds, 2),
            'query_results': aggregation_result['query_results'],
            'processing_complete': True,
            'ai_powered': True,
            'advanced_mode': True,
            'timestamp': get_current_timestamp()
        }

        print("🎉 Advanced search completed successfully!")
        return jsonify(result)

    except Exception as e:
        print(f"ERROR in advanced search endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Advanced search failed: {str(e)}'}), 500


@search_bp.route('/search/suggestions', methods=['POST'])
def get_search_suggestions():
    """Get AI-generated search suggestions based on a query"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Validate query
        is_valid, validation_message = validate_query(query)
        if not is_valid:
            return jsonify({'error': validation_message}), 400
        
        # Generate suggestions using AI
        suggestions = ai_service.suggest_related_queries(
            query, 
            num_suggestions=data.get('num_suggestions', 5)
        )
        
        return jsonify({
            'original_query': query,
            'suggestions': suggestions,
            'count': len(suggestions)
        })
        
    except Exception as e:
        print(f"Error generating search suggestions: {e}")
        return jsonify({'error': str(e)}), 500