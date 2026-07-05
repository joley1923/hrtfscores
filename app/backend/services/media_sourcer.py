"""
Media Sourcer Service
Searches for real images and videos from official sources
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import urllib.parse
import re


class MediaSourcer:
    """
    Sources real media (images and videos) from official websites.
    Uses web scraping and search APIs to find high-quality, relevant media.
    """
    
    # Official sources for different content types
    FOOTBALL_SOURCES = [
        "https://www.premierleague.com",
        "https://www.uefa.com",
        "https://www.fifa.com",
        "https://www.skysports.com",
        "https://www.bbc.com/sport/football",
        "https://www.espn.com/soccer",
        "https://www.goal.com",
        "https://www.marca.com/en",
        "https://www.as.com",
    ]
    
    BUSINESS_SOURCES = [
        "https://www.bloomberg.com",
        "https://www.reuters.com",
        "https://www.ft.com",
        "https://www.cnbc.com",
        "https://www.forbes.com",
        "https://www.businessinsider.com",
    ]
    
    GENERAL_SOURCES = [
        "https://www.google.com",
        "https://www.bing.com",
    ]
    
    @classmethod
    def get_sources(cls, content_type: str, subniche: str) -> List[str]:
        """Get relevant sources based on content type"""
        content_type = content_type.lower()
        
        if "football" in content_type or "soccer" in content_type:
            return cls.FOOTBALL_SOURCES
        elif "business" in content_type:
            return cls.BUSINESS_SOURCES
        else:
            return cls.GENERAL_SOURCES
    
    @classmethod
    def search_google_images(cls, query: str, max_results: int = 10) -> List[str]:
        """Search Google Images for relevant images"""
        try:
            # Use Google Custom Search JSON API (would need API key)
            # For now, use a simple web search
            url = f"https://www.google.com/search?q={urllib.parse.quote(query)}&tbm=isch"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract image URLs (this is a simplified approach)
            image_urls = []
            for img in soup.find_all('img', limit=max_results):
                src = img.get('src') or img.get('data-src')
                if src and src.startswith('http'):
                    # Filter out tracking pixels and small images
                    if not any(x in src for x in ['/s2/','/gstatic.com','/google.com']):
                        image_urls.append(src)
            
            return image_urls[:max_results]
            
        except Exception as e:
            print(f"Google image search failed: {e}")
            return []
    
    @classmethod
    def search_youtube(cls, query: str, max_results: int = 5) -> List[Dict]:
        """Search YouTube for relevant videos"""
        try:
            url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract video URLs (simplified)
            videos = []
            for a in soup.find_all('a', href=True, limit=max_results):
                href = a['href']
                if '/watch?v=' in href:
                    video_id = href.split('v=')[1].split('&')[0]
                    video_url = f"https://www.youtube.com/watch?v={video_id}"
                    # Get thumbnail
                    thumbnail = f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
                    videos.append({
                        'url': video_url,
                        'thumbnail': thumbnail,
                        'source': 'YouTube'
                    })
            
            return videos[:max_results]
            
        except Exception as e:
            print(f"YouTube search failed: {e}")
            return []
    
    @classmethod
    def search_site(cls, site_url: str, query: str, media_type: str = "image", max_results: int = 5) -> List[str]:
        """Search a specific site for media"""
        try:
            # Add query to URL
            if not site_url.endswith('/'):
                site_url += '/'
            
            search_url = f"{site_url}search?q={urllib.parse.quote(query)}"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            
            response = requests.get(search_url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            media_urls = []
            
            if media_type == "image":
                for img in soup.find_all('img', limit=max_results):
                    src = img.get('src') or img.get('data-src')
                    if src:
                        # Make absolute URL
                        if not src.startswith('http'):
                            if src.startswith('//'):
                                src = 'https:' + src
                            else:
                                src = site_url + src
                        media_urls.append(src)
            elif media_type == "video":
                # Look for video elements
                for video in soup.find_all('video', limit=max_results):
                    src = video.get('src')
                    if src:
                        if not src.startswith('http'):
                            if src.startswith('//'):
                                src = 'https:' + src
                            else:
                                src = site_url + src
                        media_urls.append(src)
                
                # Also look for iframe videos (YouTube, etc.)
                for iframe in soup.find_all('iframe', limit=max_results):
                    src = iframe.get('src')
                    if src and 'youtube.com' in src:
                        media_urls.append(src)
            
            return media_urls[:max_results]
            
        except Exception as e:
            print(f"Site search failed for {site_url}: {e}")
            return []
    
    @classmethod
    def search_all_sources(cls, query: str, content_type: str, subniche: str, 
                          media_type: str = "image", max_results: int = 10) -> List[Dict]:
        """
        Search all relevant sources for media.
        Returns a list of media items with URLs and metadata.
        """
        sources = cls.get_sources(content_type, subniche)
        all_media = []
        
        # Search each source
        for source in sources[:3]:  # Limit to 3 sources for speed
            media_urls = cls.search_site(source, query, media_type, max_results // len(sources))
            for url in media_urls:
                all_media.append({
                    'url': url,
                    'source': source,
                    'type': media_type
                })
        
        # Also search Google Images
        if media_type == "image":
            google_images = cls.search_google_images(query, max_results // 2)
            for url in google_images:
                all_media.append({
                    'url': url,
                    'source': 'Google Images',
                    'type': 'image'
                })
        
        # Also search YouTube for videos
        if media_type == "video":
            youtube_videos = cls.search_youtube(query, max_results // 2)
            for video in youtube_videos:
                all_media.append({
                    'url': video['url'],
                    'source': video['source'],
                    'type': 'video',
                    'thumbnail': video.get('thumbnail')
                })
        
        return all_media[:max_results]
    
    @classmethod
    def filter_high_quality(cls, media_items: List[Dict]) -> List[Dict]:
        """Filter media to only high-quality items"""
        filtered = []
        
        for item in media_items:
            url = item['url']
            
            # Skip small images
            if 'w=' in url or 'h=' in url:
                # Check if dimensions are reasonable
                if 'w=100' in url or 'h=100' in url:
                    continue
            
            # Skip known low-quality sources
            low_quality_sources = [
                'thumbnail', 'small', 'tiny', 'icon', 'avatar',
                '100x100', '50x50', '150x150'
            ]
            if any(lq in url.lower() for lq in low_quality_sources):
                continue
            
            # Skip non-media URLs
            valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.mp4', '.mov', '.webm']
            if not any(url.lower().endswith(ext) for ext in valid_extensions):
                # Allow YouTube and other video URLs
                if not any(x in url for x in ['youtube.com', 'youtu.be', 'vimeo.com']):
                    continue
            
            filtered.append(item)
        
        return filtered
    
    @classmethod
    def search(cls, query: str, content_type: str = "Football", 
               subniche: str = "Match Analysis", media_type: str = "image",
               max_results: int = 10) -> List[Dict]:
        """
        Main search method. Returns high-quality media items.
        
        Args:
            query: Search query
            content_type: Type of content (Football, Business, etc.)
            subniche: Subniche (Match Analysis, Player Review, etc.)
            media_type: "image" or "video"
            max_results: Maximum number of results to return
            
        Returns:
            List of media items with URLs and metadata
        """
        # Build better query
        enhanced_query = f"{query} {content_type} {subniche}"
        
        # Search all sources
        all_media = cls.search_all_sources(
            enhanced_query, content_type, subniche, media_type, max_results * 2
        )
        
        # Filter for high quality
        high_quality = cls.filter_high_quality(all_media)
        
        # Return unique URLs
        seen_urls = set()
        unique_media = []
        for item in high_quality:
            if item['url'] not in seen_urls:
                seen_urls.add(item['url'])
                unique_media.append(item)
        
        return unique_media[:max_results]


# Example usage
if __name__ == "__main__":
    # Test the media sourcer
    results = MediaSourcer.search(
        query="Haaland hat-trick",
        content_type="Football",
        subniche="Match Analysis",
        media_type="image",
        max_results=5
    )
    
    print(f"Found {len(results)} media items:")
    for i, item in enumerate(results, 1):
        print(f"{i}. {item['url']} (from {item['source']})")
