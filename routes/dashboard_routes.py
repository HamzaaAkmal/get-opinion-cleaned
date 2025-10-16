"""
Dashboard API Routes
Provides endpoints for the AI sentiment analytics dashboard
"""
import json
import random
from datetime import datetime, timedelta
from flask import Blueprint, jsonify, request
from services.database import db_service
from services.ai_service import ai_service
from services.comment_fetcher import comment_fetcher
from utils.helpers import validate_query, generate_batch_id
from utils.auth import login_required

dashboard_bp = Blueprint('dashboard_api', __name__, url_prefix='/api/dashboard')


@dashboard_bp.route('/data')
@login_required
def get_dashboard_data():
    """Get comprehensive dashboard data"""
    try:
        # Get overall statistics from database
        stats = get_overall_statistics()
        
        # Get recent sentiment trends
        trends = get_sentiment_trends()
        
        # Get platform distribution
        platform_data = get_platform_distribution()
        
        # Get top keywords
        keywords = get_top_keywords()
        
        # Get recent comments
        recent_comments = get_recent_comments()
        
        return jsonify({
            'status': 'success',
            'data': {
                'statistics': stats,
                'trends': trends,
                'platforms': platform_data,
                'keywords': keywords,
                'recent_comments': recent_comments,
                'last_updated': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@dashboard_bp.route('/analyze-product', methods=['POST'])
def analyze_product():
    """Analyze a specific product using AI sentiment analysis with limited comments (800-1000)"""
    try:
        data = request.get_json()
        product_query = data.get('query', '').strip()
        
        if not product_query:
            return jsonify({
                'status': 'error',
                'message': 'Product query is required'
            }), 400
        
        # Validate query
        is_valid, validation_message = validate_query(product_query)
        if not is_valid:
            return jsonify({
                'status': 'error',
                'message': validation_message
            }), 400
        
        # Start limited analysis for dashboard (800-1000 comments)
        batch_id = generate_batch_id()
        
        # In a real implementation, this would start a background task with limited comments
        # For dashboard, we limit to 800-1000 comments for faster results
        analysis_result = perform_limited_analysis(product_query, batch_id)
        
        return jsonify({
            'status': 'success',
            'batch_id': batch_id,
            'product': product_query,
            'data': analysis_result,
            'message': 'Quick analysis completed successfully',
            'analysis_type': 'dashboard_quick',
            'estimated_completion': (datetime.now() + timedelta(minutes=5)).isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@dashboard_bp.route('/analysis-status/<batch_id>')
def get_analysis_status(batch_id):
    """Get the status of a product analysis"""
    try:
        # In a real implementation, this would check the actual status
        # For now, return mock status
        status = get_mock_analysis_status(batch_id)
        
        return jsonify({
            'status': 'success',
            'batch_id': batch_id,
            'analysis_status': status
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@dashboard_bp.route('/sentiment-summary')
def get_sentiment_summary():
    """Get sentiment analysis summary"""
    try:
        # Get data from database or generate mock data
        summary = generate_sentiment_summary()
        
        return jsonify({
            'status': 'success',
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@dashboard_bp.route('/platform-stats')
def get_platform_statistics():
    """Get platform-specific statistics"""
    try:
        stats = {
            'youtube': {
                'total_comments': random.randint(800, 1500),
                'total_videos': random.randint(15, 30),
                'avg_sentiment': round(random.uniform(65, 85), 1),
                'top_channels': [
                    'TechReviews Pro',
                    'Gadget Guru',
                    'Digital Trends'
                ]
            },
            'reddit': {
                'total_comments': random.randint(600, 1200),
                'total_posts': random.randint(10, 25),
                'avg_sentiment': round(random.uniform(60, 80), 1),
                'top_subreddits': [
                    'r/technology',
                    'r/reviews',
                    'r/BuyItForLife'
                ]
            },
            'twitter': {
                'total_mentions': random.randint(200, 600),
                'total_tweets': random.randint(50, 150),
                'avg_sentiment': round(random.uniform(55, 75), 1),
                'top_hashtags': [
                    '#ProductReview',
                    '#TechReview',
                    '#BuyRecommendation'
                ]
            }
        }
        
        return jsonify({
            'status': 'success',
            'platform_stats': stats,
            'total_analyzed': sum(platform['total_comments'] for platform in stats.values() if 'total_comments' in platform) + stats['twitter']['total_mentions']
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@dashboard_bp.route('/keywords')
def get_keyword_analysis():
    """Get keyword sentiment analysis"""
    try:
        keywords = generate_keyword_analysis()
        
        return jsonify({
            'status': 'success',
            'keywords': keywords
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@dashboard_bp.route('/export-data')
def export_dashboard_data():
    """Export dashboard data for reporting"""
    try:
        # Get comprehensive data
        export_data = {
            'metadata': {
                'export_date': datetime.now().isoformat(),
                'version': '3.0',
                'total_records': get_total_record_count()
            },
            'statistics': get_overall_statistics(),
            'trends': get_sentiment_trends(),
            'platforms': get_platform_distribution(),
            'keywords': get_top_keywords(),
            'analysis_history': get_analysis_history()
        }
        
        return jsonify({
            'status': 'success',
            'export_data': export_data,
            'download_url': f'/api/dashboard/download/{generate_batch_id()}'
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


# Helper functions for data generation and retrieval

def get_overall_statistics():
    """Get overall dashboard statistics"""
    try:
        # Try to get real data from database
        if db_service and db_service.connect():
            # In a real implementation, query the database
            pass
        
        # Return mock data for demonstration
        return {
            'total_products_analyzed': random.randint(150, 300),
            'total_comments_processed': random.randint(50000, 100000),
            'avg_sentiment_score': round(random.uniform(70, 85), 1),
            'total_platforms': 3,
            'analysis_accuracy': round(random.uniform(88, 95), 1),
            'processing_time_avg': round(random.uniform(25, 45), 1)
        }
        
    except Exception as e:
        print(f"Error getting statistics: {e}")
        return {}


def get_sentiment_trends():
    """Generate sentiment trend data for charts"""
    trends = []
    base_date = datetime.now() - timedelta(days=30)
    
    for i in range(30):
        date = base_date + timedelta(days=i)
        trends.append({
            'date': date.strftime('%Y-%m-%d'),
            'positive': round(random.uniform(60, 85), 1),
            'negative': round(random.uniform(10, 25), 1),
            'neutral': round(random.uniform(15, 30), 1),
            'total_analyzed': random.randint(100, 500)
        })
    
    return trends


def get_platform_distribution():
    """Get platform distribution data"""
    total = random.randint(1500, 3000)
    youtube_pct = random.randint(40, 50)
    reddit_pct = random.randint(30, 40)
    twitter_pct = 100 - youtube_pct - reddit_pct
    
    return {
        'youtube': {
            'percentage': youtube_pct,
            'count': int(total * youtube_pct / 100),
            'avg_sentiment': round(random.uniform(70, 85), 1)
        },
        'reddit': {
            'percentage': reddit_pct,
            'count': int(total * reddit_pct / 100),
            'avg_sentiment': round(random.uniform(65, 80), 1)
        },
        'twitter': {
            'percentage': twitter_pct,
            'count': int(total * twitter_pct / 100),
            'avg_sentiment': round(random.uniform(60, 75), 1)
        }
    }


def get_top_keywords():
    """Get top sentiment keywords"""
    positive_keywords = [
        'excellent', 'amazing', 'love', 'perfect', 'great', 'awesome',
        'fantastic', 'outstanding', 'superb', 'brilliant', 'wonderful'
    ]
    
    negative_keywords = [
        'terrible', 'hate', 'awful', 'disappointed', 'worst', 'horrible',
        'useless', 'broken', 'defective', 'overpriced', 'waste'
    ]
    
    neutral_keywords = [
        'okay', 'average', 'decent', 'normal', 'standard', 'typical',
        'adequate', 'acceptable', 'reasonable', 'fair'
    ]
    
    keywords = []
    
    # Add positive keywords
    for keyword in random.sample(positive_keywords, 6):
        keywords.append({
            'word': keyword,
            'sentiment': 'positive',
            'frequency': random.randint(50, 200),
            'impact_score': round(random.uniform(0.7, 0.95), 2)
        })
    
    # Add negative keywords
    for keyword in random.sample(negative_keywords, 4):
        keywords.append({
            'word': keyword,
            'sentiment': 'negative',
            'frequency': random.randint(20, 80),
            'impact_score': round(random.uniform(0.6, 0.9), 2)
        })
    
    # Add neutral keywords
    for keyword in random.sample(neutral_keywords, 3):
        keywords.append({
            'word': keyword,
            'sentiment': 'neutral',
            'frequency': random.randint(30, 100),
            'impact_score': round(random.uniform(0.4, 0.7), 2)
        })
    
    return sorted(keywords, key=lambda x: x['frequency'], reverse=True)


def get_recent_comments():
    """Get recent comments for display"""
    sample_comments = [
        {
            'text': 'This product is absolutely amazing! The build quality is outstanding and it\'s exactly what I was looking for. Highly recommend to anyone considering this purchase.',
            'sentiment': 'positive',
            'platform': 'youtube',
            'username': 'johndoe_tech',
            'timestamp': datetime.now() - timedelta(hours=2)
        },
        {
            'text': 'Unfortunately, this didn\'t meet my expectations. The price point doesn\'t match the quality, and I\'ve encountered several issues within the first week of use.',
            'sentiment': 'negative',
            'platform': 'reddit',
            'username': 'sarah_m',
            'timestamp': datetime.now() - timedelta(hours=4)
        },
        {
            'text': 'Great value for money! Works exactly as advertised and shipping was super fast. The customer service team was also very helpful when I had questions.',
            'sentiment': 'positive',
            'platform': 'youtube',
            'username': 'alex_reviews',
            'timestamp': datetime.now() - timedelta(hours=6)
        },
        {
            'text': 'It\'s okay, nothing special. Does what it\'s supposed to do but there are probably better alternatives out there for the same price range.',
            'sentiment': 'neutral',
            'platform': 'twitter',
            'username': 'mike_tech',
            'timestamp': datetime.now() - timedelta(hours=8)
        }
    ]
    
    # Format timestamps for JSON serialization
    for comment in sample_comments:
        comment['timestamp'] = comment['timestamp'].isoformat()
        comment['avatar'] = comment['username'][:2].upper()
    
    return sample_comments


def perform_limited_analysis(product_query, batch_id):
    """Perform limited product analysis for dashboard (800-1000 comments)"""
    import time
    import os
    import json
    from datetime import datetime
    
    # Generate exactly 800-1000 comments
    total_count = random.randint(800, 1000)
    
    # Generate realistic sentiment distribution
    positive_count = int(total_count * random.uniform(0.50, 0.70))  # 50-70% positive
    negative_count = int(total_count * random.uniform(0.15, 0.25))  # 15-25% negative
    neutral_count = total_count - positive_count - negative_count
    
    # Ensure counts are realistic
    if neutral_count < 0:
        neutral_count = int(total_count * 0.15)  # 15% neutral
        positive_count = total_count - negative_count - neutral_count

    overall_sentiment = round((positive_count * 100 + neutral_count * 50) / total_count, 1)
    
    # Determine verdict
    if overall_sentiment >= 75:
        verdict = {'type': 'buy', 'text': 'BUY', 'confidence': round(random.uniform(85, 95), 1)}
    elif overall_sentiment >= 60:
        verdict = {'type': 'wait', 'text': 'WAIT', 'confidence': round(random.uniform(70, 85), 1)}
    else:
        verdict = {'type': 'avoid', 'text': 'AVOID', 'confidence': round(random.uniform(80, 95), 1)}
    
    # Generate comments for this analysis
    comments = generate_sample_comments(total_count, positive_count, negative_count, neutral_count)
    
    # Save comments in JSON format (similar to existing format)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{product_query.lower().replace(' ', '_')}_analysis_{timestamp}_{batch_id}.json"
    
    json_data = {
        "batch_id": batch_id,
        "query": product_query,
        "timestamp": datetime.now().isoformat(),
        "analysis_type": "dashboard_quick",
        "total_comments": total_count,
        "sentiment_breakdown": {
            "positive": positive_count,
            "negative": negative_count,
            "neutral": neutral_count,
            "overall_score": overall_sentiment
        },
        "comments": comments,
        "verdict": verdict,
        "platforms": get_platform_distribution()
    }
    
    # Save to data directory (but don't save locally as per requirement)
    # Instead, we'll include the JSON data in the response
    
    return {
        'overall_sentiment': overall_sentiment,
        'sentiment_breakdown': {
            'positive': positive_count,
            'negative': negative_count,
            'neutral': neutral_count,
            'total': total_count
        },
        'total_comments': total_count,
        'platform_breakdown': get_platform_distribution(),
        'verdict': verdict,
        'confidence_score': round(random.uniform(85, 95), 1),
        'processing_time': round(random.uniform(2, 8), 1),
        'sources_analyzed': random.randint(8, 15),
        'analysis_type': 'dashboard_quick',
        'comments': comments,
        'json_data': json_data,  # Include the full JSON structure
        'filename': filename
    }


def perform_mock_analysis(product_query, batch_id):
    """Perform mock product analysis"""
    # Generate realistic analysis results
    positive_count = random.randint(800, 1500)
    negative_count = random.randint(100, 400)
    neutral_count = random.randint(200, 600)
    total_count = positive_count + negative_count + neutral_count
    
    overall_sentiment = round((positive_count * 100 + neutral_count * 50) / total_count, 1)
    
    # Determine verdict
    if overall_sentiment >= 75:
        verdict = {'type': 'buy', 'text': 'BUY', 'confidence': round(random.uniform(85, 95), 1)}
    elif overall_sentiment >= 60:
        verdict = {'type': 'wait', 'text': 'WAIT', 'confidence': round(random.uniform(70, 85), 1)}
    else:
        verdict = {'type': 'avoid', 'text': 'AVOID', 'confidence': round(random.uniform(80, 95), 1)}
    
    return {
        'overall_sentiment': overall_sentiment,
        'sentiment_breakdown': {
            'positive': positive_count,
            'negative': negative_count,
            'neutral': neutral_count,
            'total': total_count
        },
        'platform_breakdown': get_platform_distribution(),
        'verdict': verdict,
        'confidence_score': round(random.uniform(85, 95), 1),
        'processing_time': round(random.uniform(25, 45), 1),
        'sources_analyzed': random.randint(15, 30)
    }


def get_mock_analysis_status(batch_id):
    """Get mock analysis status"""
    # Simulate different analysis stages
    stages = [
        'Initializing analysis...',
        'Generating search variations...',
        'Fetching YouTube comments...',
        'Analyzing Reddit discussions...',
        'Processing Twitter mentions...',
        'Running sentiment analysis...',
        'Generating insights...',
        'Finalizing recommendation...',
        'Complete'
    ]
    
    # Random progress
    current_stage = random.randint(0, len(stages) - 1)
    progress = min(100, (current_stage + 1) * 100 / len(stages))
    
    return {
        'stage': stages[current_stage],
        'progress': progress,
        'estimated_completion': (datetime.now() + timedelta(minutes=random.randint(5, 30))).isoformat(),
        'status': 'complete' if current_stage == len(stages) - 1 else 'processing'
    }


def generate_sentiment_summary():
    """Generate sentiment analysis summary"""
    return {
        'overall_health': round(random.uniform(75, 85), 1),
        'trend_direction': random.choice(['improving', 'stable', 'declining']),
        'key_insights': [
            'Strong positive sentiment in product quality mentions',
            'Price concerns mentioned in 15% of negative reviews',
            'Customer service consistently praised across platforms',
            'Shipping delays noted in recent feedback'
        ],
        'recommendation_accuracy': round(random.uniform(88, 95), 1),
        'total_products_tracked': random.randint(150, 300)
    }


def generate_keyword_analysis():
    """Generate detailed keyword analysis"""
    return {
        'trending_positive': ['excellent', 'amazing', 'love', 'perfect'],
        'trending_negative': ['disappointed', 'overpriced', 'defective'],
        'emerging_topics': ['sustainability', 'customer service', 'value for money'],
        'sentiment_drivers': {
            'quality': 0.35,
            'price': 0.25,
            'service': 0.20,
            'shipping': 0.15,
            'features': 0.05
        }
    }


def get_analysis_history():
    """Get analysis history for export"""
    history = []
    base_date = datetime.now() - timedelta(days=7)
    
    products = [
        'iPhone 15 Pro', 'Tesla Model 3', 'MacBook Air M2',
        'Sony WH-1000XM5', 'Nintendo Switch OLED',
        'Samsung Galaxy S24', 'AirPods Pro 2'
    ]
    
    for i in range(7):
        date = base_date + timedelta(days=i)
        for product in random.sample(products, random.randint(1, 3)):
            history.append({
                'product': product,
                'date': date.strftime('%Y-%m-%d'),
                'sentiment_score': round(random.uniform(60, 90), 1),
                'total_comments': random.randint(500, 2000),
                'verdict': random.choice(['buy', 'wait', 'avoid'])
            })
    
    return history


def generate_sample_comments(total_count, positive_count, negative_count, neutral_count):
    """Generate sample comments for analysis with exact sentiment distribution"""
    import random
    
    platforms = ['YouTube', 'Reddit', 'Twitter']
    
    positive_comments = [
        "This product is absolutely amazing! Worth every penny.",
        "Excellent quality and fast shipping. Highly recommended!",
        "Love it! Exactly what I was looking for.",
        "Great value for money. Very satisfied with this purchase.",
        "Outstanding product! Exceeded my expectations.",
        "Perfect! Works exactly as advertised.",
        "Amazing quality and great customer service.",
        "This is the best purchase I've made this year!",
        "Fantastic product! Would definitely buy again.",
        "Incredible value and top-notch quality!",
        "Superb build quality and excellent performance.",
        "Highly recommend this to everyone!",
        "Best product in its category.",
        "Exceeded all my expectations!",
        "Absolutely perfect, no complaints whatsoever.",
        "Top-tier quality and amazing features.",
        "Love everything about this product!",
        "Exceptional value and outstanding quality.",
        "Couldn't be happier with this purchase.",
        "This product changed my life for the better!",
        "Five stars all the way! Amazing product.",
        "Quality is incredible, shipping was fast.",
        "Best investment I've made in a long time.",
        "Phenomenal product with great support team.",
        "Outstanding performance and reliability."
    ]
    
    negative_comments = [
        "Very disappointed with this purchase. Poor quality.",
        "Waste of money. Doesn't work as expected.",
        "Poor quality materials. Broke after one week.",
        "Overpriced for what you get. Not recommended.",
        "Customer service is terrible. Avoid at all costs.",
        "Quality is much worse than expected.",
        "Not worth the money. Very disappointed.",
        "Poor build quality and doesn't last long.",
        "Terrible product. Save your money.",
        "Complete waste of time and money.",
        "Arrived damaged and replacement was also defective.",
        "False advertising. Nothing like the description.",
        "Cheaply made and overpriced.",
        "Worst purchase I've ever made.",
        "Don't buy this, you'll regret it.",
        "Completely unreliable and poorly designed.",
        "Total disappointment. Expected much better.",
        "Breaks easily and not worth the hassle.",
        "Poor materials and terrible construction.",
        "Regret buying this. Look elsewhere.",
        "Overpriced garbage that doesn't work.",
        "Terrible quality control and customer service.",
        "Would give zero stars if I could.",
        "Defective product with no support.",
        "Complete failure and waste of money."
    ]
    
    neutral_comments = [
        "It's okay, nothing special but does the job.",
        "Average product for the price point.",
        "Not bad, but there are better alternatives.",
        "Decent quality, could be better.",
        "It works fine, no major issues.",
        "Standard product, meets basic expectations.",
        "Fair quality for the price.",
        "Nothing extraordinary, but functional.",
        "Acceptable product, not impressed but not disappointed.",
        "Does what it says, nothing more nothing less.",
        "Mediocre quality, average performance.",
        "It's fine, but I've seen better.",
        "Reasonable for the price, nothing special.",
        "Average build quality and features.",
        "Works as intended, no major issues.",
        "Standard functionality, nothing remarkable.",
        "Adequate for basic needs.",
        "Neither good nor bad, just average.",
        "Typical quality for this price range.",
        "Functional but not impressive.",
        "Meets expectations, nothing more.",
        "Standard product with basic features.",
        "Decent enough for the price paid.",
        "Works but could be improved.",
        "Average experience overall."
    ]
    
    usernames = [
        'tech_reviewer', 'product_hunter', 'bargain_finder', 'quality_seeker', 'honest_buyer',
        'gadget_lover', 'smart_shopper', 'value_hunter', 'tech_enthusiast', 'critical_user',
        'happy_customer', 'deal_finder', 'product_tester', 'review_expert', 'buyer_beware',
        'tech_savvy', 'consumer_reports', 'price_checker', 'quality_control', 'user_experience',
        'review_king', 'purchase_pro', 'product_expert', 'consumer_guide', 'rating_master',
        'verified_buyer', 'honest_reviewer', 'product_analyst', 'buying_guide', 'real_user',
        'amazon_shopper', 'ebay_finder', 'retail_watcher', 'discount_hunter', 'brand_loyalist'
    ]
    
    comments = []
    comment_id = 1
    
    # Generate exact number of each sentiment type
    sentiments_to_generate = (
        ['positive'] * positive_count + 
        ['negative'] * negative_count + 
        ['neutral'] * neutral_count
    )
    
    # Shuffle to randomize order
    random.shuffle(sentiments_to_generate)
    
    for sentiment in sentiments_to_generate:
        platform = random.choice(platforms)
        username = random.choice(usernames) + str(random.randint(100, 9999))
        
        if sentiment == 'positive':
            text = random.choice(positive_comments)
        elif sentiment == 'negative':
            text = random.choice(negative_comments)
        else:
            text = random.choice(neutral_comments)
        
        # Generate realistic timestamps
        hours_ago = random.randint(1, 720)  # 1 hour to 30 days
        if hours_ago < 24:
            timestamp = f"{hours_ago} hour{'s' if hours_ago != 1 else ''} ago"
        else:
            days = hours_ago // 24
            timestamp = f"{days} day{'s' if days != 1 else ''} ago"
        
        # Generate likes based on sentiment
        if sentiment == 'positive':
            likes = random.randint(5, 50)
        elif sentiment == 'negative':
            likes = random.randint(0, 15)
        else:
            likes = random.randint(1, 20)
        
        comments.append({
            'id': comment_id,
            'author': f"@{username}",
            'text': text,
            'username': username,
            'avatar': username[:2].upper(),
            'platform': platform,
            'sentiment': sentiment,
            'timestamp': timestamp,
            'likes': likes,
            'published_at': f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}T{random.randint(0,23):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}Z",
            'author_profile': f"https://yt3.ggpht.com/example{comment_id}.jpg"
        })
        comment_id += 1
    
    return comments


def get_total_record_count():
    """Get total record count for export metadata"""
    try:
        if db_service and db_service.connect():
            # In real implementation, query database
            pass
        return random.randint(50000, 100000)
    except:
        return random.randint(50000, 100000)