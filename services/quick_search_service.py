"""
Quick Search Service
Fast comment fetching with minimal processing for immediate display
Fetches from 5 YouTube videos and 5 Reddit posts without relevance filtering
"""
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import Config
from services.youtube_service import youtube_service
from services.reddit_service import reddit_service


class QuickSearchService:
    """Service for quick comment fetching with minimal processing"""
    
    def __init__(self):
        self.config = Config()
        self.youtube_service = youtube_service
        self.reddit_service = reddit_service
    
    def quick_search_youtube(self, query):
        """Quick YouTube search - 5 videos, all comments"""
        try:
            print(f"🚀 Quick YouTube search for: '{query}'")
            
            # Search for 5 videos only
            videos = self.youtube_service.search_videos(query, max_results=5)
            
            if not videos:
                print("❌ No YouTube videos found")
                return []
            
            all_comments = []
            total_comments = 0
            
            for i, video in enumerate(videos):
                try:
                    print(f"📹 Processing video {i+1}/5: {video['title'][:50]}...")
                    
                    # Get all comments (no limit for quick search)
                    comments = self.youtube_service.get_comments(video['video_id'], max_comments=500)
                    
                    # Add all comments to the list with video info
                    for comment in comments:
                        comment_data = {
                            'source': 'youtube',
                            'video_title': video['title'],
                            'video_id': video['video_id'],
                            'channel': video['channel'],
                            'author': comment['author'],
                            'text': comment['text'],
                            'likes': comment['likes'],
                            'published_at': comment['published_at'],
                            'replies_count': len(comment.get('replies', [])),
                            'replies': comment.get('replies', [])
                        }
                        all_comments.append(comment_data)
                        total_comments += 1
                    
                    print(f"  ✅ Got {len(comments)} comments")
                    
                except Exception as e:
                    print(f"  ❌ Error processing video {i+1}: {e}")
                    continue
            
            print(f"🎯 YouTube quick search complete: {len(videos)} videos, {total_comments} comments")
            return all_comments
            
        except Exception as e:
            print(f"❌ Error in YouTube quick search: {e}")
            return []
    
    def quick_search_reddit(self, query):
        """Quick Reddit search - 5 posts, all comments"""
        try:
            print(f"🚀 Quick Reddit search for: '{query}'")
            
            # Get a few relevant subreddits
            subreddits = ['all', 'AskReddit', 'todayilearned', 'news', 'technology'][:3]  # Only 3 subreddits
            all_comments = []
            total_comments = 0
            
            for subreddit_name in subreddits:
                try:
                    print(f"🔍 Searching r/{subreddit_name}...")
                    
                    subreddit = self.reddit_service.reddit.subreddit(subreddit_name)
                    
                    # Search for posts (limit to 2 posts per subreddit = ~6 posts total)
                    search_results = list(subreddit.search(
                        query, 
                        limit=2, 
                        sort='relevance', 
                        time_filter='all'
                    ))
                    
                    posts_processed = 0
                    
                    for post in search_results:
                        if posts_processed >= 2:  # Max 2 posts per subreddit
                            break
                            
                        try:
                            # Get comments from this post
                            post.comments.replace_more(limit=0)
                            
                            comment_count_for_post = 0
                            for comment in post.comments.list():
                                if comment_count_for_post >= 50:  # Max 50 comments per post
                                    break
                                
                                # Skip deleted/removed comments
                                if not hasattr(comment, 'body') or comment.body in ['[deleted]', '[removed]']:
                                    continue
                                
                                # Add ALL comments (no relevance filtering)
                                comment_data = {
                                    'source': 'reddit',
                                    'post_title': post.title,
                                    'post_id': post.id,
                                    'subreddit': subreddit_name,
                                    'author': str(comment.author) if comment.author else 'Anonymous',
                                    'text': comment.body,
                                    'likes': comment.score,
                                    'published_at': datetime.fromtimestamp(comment.created_utc).isoformat(),
                                    'replies_count': 0,
                                    'replies': []
                                }
                                
                                # Add replies
                                if hasattr(comment, 'replies') and comment.replies:
                                    for reply in comment.replies.list()[:3]:  # Max 3 replies per comment
                                        if hasattr(reply, 'body') and reply.body not in ['[deleted]', '[removed]']:
                                            reply_data = {
                                                'author': str(reply.author) if reply.author else 'Anonymous',
                                                'text': reply.body,
                                                'likes': reply.score,
                                                'published_at': datetime.fromtimestamp(reply.created_utc).isoformat()
                                            }
                                            comment_data['replies'].append(reply_data)
                                
                                comment_data['replies_count'] = len(comment_data['replies'])
                                all_comments.append(comment_data)
                                total_comments += 1
                                comment_count_for_post += 1
                            
                            posts_processed += 1
                            print(f"  📝 Post: {post.title[:30]}... - {comment_count_for_post} comments")
                            
                        except Exception as e:
                            print(f"  ⚠️  Error processing post: {e}")
                            continue
                    
                    print(f"✅ r/{subreddit_name}: {posts_processed} posts processed")
                    
                except Exception as e:
                    print(f"❌ Error searching r/{subreddit_name}: {e}")
                    continue
            
            print(f"🎯 Reddit quick search complete: {total_comments} comments from {len(subreddits)} subreddits")
            return all_comments
            
        except Exception as e:
            print(f"❌ Error in Reddit quick search: {e}")
            return []
    
    def quick_search_combined(self, query):
        """Combined quick search from both YouTube and Reddit"""
        print(f"⚡ QUICK SEARCH STARTED for: '{query}'")
        print("=" * 60)
        
        start_time = time.time()
        
        # Run both searches in parallel
        with ThreadPoolExecutor(max_workers=2) as executor:
            youtube_future = executor.submit(self.quick_search_youtube, query)
            reddit_future = executor.submit(self.quick_search_reddit, query)
            
            # Get results
            youtube_comments = []
            reddit_comments = []
            
            try:
                youtube_comments = youtube_future.result(timeout=60)  # 1 minute timeout
            except Exception as e:
                print(f"❌ YouTube quick search failed: {e}")
            
            try:
                reddit_comments = reddit_future.result(timeout=60)  # 1 minute timeout
            except Exception as e:
                print(f"❌ Reddit quick search failed: {e}")
        
        # Combine results
        all_comments = youtube_comments + reddit_comments
        total_youtube = len(youtube_comments)
        total_reddit = len(reddit_comments)
        total_comments = len(all_comments)
        
        # Calculate total replies
        total_replies = sum(comment.get('replies_count', 0) for comment in all_comments)
        
        end_time = time.time()
        search_duration = round(end_time - start_time, 2)
        
        print("\n" + "=" * 60)
        print(f"⚡ QUICK SEARCH COMPLETE in {search_duration} seconds")
        print(f"📊 Results Summary:")
        print(f"   🔴 YouTube: {total_youtube} comments")
        print(f"   🟠 Reddit: {total_reddit} comments")
        print(f"   💬 Total comments: {total_comments}")
        print(f"   🔄 Total replies: {total_replies}")
        print(f"   🎯 Grand total: {total_comments + total_replies}")
        
        return {
            'query': query,
            'comments': all_comments,
            'summary': {
                'total_youtube_comments': total_youtube,
                'total_reddit_comments': total_reddit,
                'total_comments': total_comments,
                'total_replies': total_replies,
                'grand_total': total_comments + total_replies,
                'search_duration': search_duration,
                'search_type': 'quick'
            },
            'timestamp': datetime.now().isoformat()
        }
    
    def format_comments_for_display(self, search_result):
        """Format comments for easy display on screen"""
        if not search_result or 'comments' not in search_result:
            return []
        
        formatted_comments = []
        
        for comment in search_result['comments']:
            formatted_comment = {
                'source': comment['source'],
                'title': comment.get('video_title') or comment.get('post_title', 'Unknown'),
                'author': comment['author'],
                'text': comment['text'][:500] + ('...' if len(comment['text']) > 500 else ''),  # Truncate long comments
                'full_text': comment['text'],
                'likes': comment['likes'],
                'published_at': comment['published_at'],
                'replies_count': comment.get('replies_count', 0),
                'source_info': {
                    'youtube': {
                        'video_id': comment.get('video_id', ''),
                        'channel': comment.get('channel', '')
                    } if comment['source'] == 'youtube' else None,
                    'reddit': {
                        'subreddit': comment.get('subreddit', ''),
                        'post_id': comment.get('post_id', '')
                    } if comment['source'] == 'reddit' else None
                }
            }
            
            # Add replies if any
            if comment.get('replies'):
                formatted_comment['replies'] = [
                    {
                        'author': reply['author'],
                        'text': reply['text'][:200] + ('...' if len(reply['text']) > 200 else ''),
                        'full_text': reply['text'],
                        'likes': reply['likes'],
                        'published_at': reply['published_at']
                    }
                    for reply in comment['replies'][:3]  # Show only first 3 replies
                ]
            
            formatted_comments.append(formatted_comment)
        
        return formatted_comments


# Global quick search service instance
quick_search_service = QuickSearchService()