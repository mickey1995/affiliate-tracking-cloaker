#!/usr/bin/env python3
"""
SEO & Keyword Research API Integration Scripts
SEMRush + Ahrefs Integration for AI Tools Niche
"""

import requests
import json
import pandas as pd
from typing import Dict, List, Optional
import time
from datetime import datetime, timedelta

class SEOToolAPI:
    """Base class for SEO tool API integrations"""
    
    def __init__(self, api_key: str, api_endpoint: str):
        self.api_key = api_key
        self.api_endpoint = api_endpoint
        self.session = requests.Session()
        
    def make_request(self, params: Dict) -> Dict:
        """Make API request with error handling"""
        try:
            response = self.session.get(self.api_endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API Request Error: {e}")
            return {}

class SEMRushAPI(SEOToolAPI):
    """SEMRush API Integration"""
    
    def __init__(self, api_key: str):
        super().__init__(api_key, "https://api.semrush.com/")
        
    def get_keyword_overview(self, keyword: str, database: str = "us") -> Dict:
        """Get keyword overview data"""
        params = {
            'type': 'phrase_overview',
            'key': self.api_key,
            'phrase': keyword,
            'database': database
        }
        return self.make_request(params)
    
    def get_related_keywords(self, keyword: str, database: str = "us", limit: int = 100) -> List[Dict]:
        """Get related keywords using Keyword Magic Tool"""
        params = {
            'type': 'phrase_related',
            'key': self.api_key,
            'phrase': keyword,
            'database': database,
            'limit': limit
        }
        result = self.make_request(params)
        return result.get('data', [])
    
    def get_keyword_difficulty(self, keyword: str, database: str = "us") -> Dict:
        """Get keyword difficulty score"""
        params = {
            'type': 'phrase_difficulty',
            'key': self.api_key,
            'phrase': keyword,
            'database': database
        }
        return self.make_request(params)
    
    def get_competitors_organic(self, domain: str, database: str = "us") -> List[Dict]:
        """Get organic competitors for a domain"""
        params = {
            'type': 'domain_organic_organic_competitors',
            'key': self.api_key,
            'domain': domain,
            'database': database,
            'limit': 50
        }
        result = self.make_request(params)
        return result.get('data', [])

class AhrefsAPI(SEOToolAPI):
    """Ahrefs API Integration"""
    
    def __init__(self, api_token: str):
        super().__init__(api_token, "https://api.ahrefs.com/v3/")
        self.headers = {'Authorization': f'Bearer {api_token}'}
        
    def make_request(self, params: Dict) -> Dict:
        """Override to use authorization header"""
        try:
            response = self.session.get(self.api_endpoint, params=params, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Ahrefs API Error: {e}")
            return {}
    
    def get_keywords_explorer(self, keyword: str) -> Dict:
        """Get keyword data from Keywords Explorer"""
        params = {
            'target': keyword,
            'mode': 'exact',
            'limit': 1
        }
        return self.make_request(params)
    
    def get_content_explorer(self, keyword: str) -> List[Dict]:
        """Get top performing content for keyword"""
        params = {
            'target': keyword,
            'mode': 'exact',
            'limit': 50,
            'order_by': 'traffic desc'
        }
        result = self.make_request(params)
        return result.get('pages', [])
    
    def get_keyword_difficulty(self, keyword: str) -> Dict:
        """Get keyword difficulty from Ahrefs"""
        params = {
            'target': keyword,
            'mode': 'exact',
            'limit': 1,
            'output': 'json'
        }
        result = self.make_request(params)
        return result.get('keywords', [{}])[0] if result.get('keywords') else {}

class AIKeywordResearcher:
    """AI Tools Niche Keyword Research Orchestrator"""
    
    def __init__(self, semrush_key: str, ahrefs_token: str):
        self.semrush = SEMRushAPI(semrush_key)
        self.ahrefs = AhrefsAPI(ahrefs_token)
        self.ai_tool_categories = [
            "AI writing tools", "AI image generation", "AI video creation",
            "AI data analysis", "AI code generation", "AI voice tools",
            "AI marketing tools", "AI productivity tools", "AI design tools",
            "AI research tools"
        ]
        
    def discover_zero_volume_keywords(self, seed_keywords: List[str]) -> pd.DataFrame:
        """Discover zero-volume long-tail keywords"""
        zero_volume_keywords = []
        
        for seed in seed_keywords:
            # Get related keywords from SEMRush
            related = self.semrush.get_related_keywords(seed, limit=200)
            
            for keyword_data in related:
                volume = int(keyword_data.get('Volume', 0))
                if volume <= 10:  # Zero or near-zero volume
                    zero_volume_keywords.append({
                        'keyword': keyword_data.get('Keyword'),
                        'volume': volume,
                        'competition': keyword_data.get('Competition', 0),
                        'cpc': keyword_data.get('Cpc', 0),
                        'trend': keyword_data.get('Trend', []),
                        'seed_keyword': seed,
                        'date_discovered': datetime.now().isoformat()
                    })
            
            # Rate limiting
            time.sleep(1)
            
        return pd.DataFrame(zero_volume_keywords)
    
    def analyze_high_intent_keywords(self, commercial_keywords: List[str]) -> pd.DataFrame:
        """Analyze high-intent commercial keywords"""
        high_intent_data = []
        
        for keyword in commercial_keywords:
            # SEMRush data
            semrush_data = self.semrush.get_keyword_overview(keyword)
            
            # Ahrefs data for validation
            ahrefs_data = self.ahrefs.get_keywords_explorer(keyword)
            
            combined_data = {
                'keyword': keyword,
                'volume': int(semrush_data.get('Volume', 0)),
                'competition': semrush_data.get('Competition', 0),
                'keyword_difficulty_semrush': self.semrush.get_keyword_difficulty(keyword).get('Difficulty', 0),
                'keyword_difficulty_ahrefs': ahrefs_data.get('keyword_difficulty', 0),
                'cpc': semrush_data.get('Cpc', 0),
                'intent_type': self.classify_intent(keyword),
                'commercial_score': self.calculate_commercial_score(keyword, semrush_data),
                'date_analyzed': datetime.now().isoformat()
            }
            
            high_intent_data.append(combined_data)
            time.sleep(0.5)
            
        return pd.DataFrame(high_intent_data)
    
    def classify_intent(self, keyword: str) -> str:
        """Classify search intent of keyword"""
        keyword_lower = keyword.lower()
        
        commercial_indicators = ['best', 'vs', 'review', 'pricing', 'cost', 'alternative', 'comparison']
        informational_indicators = ['how to', 'what is', 'guide', 'tutorial', 'learn']
        transactional_indicators = ['buy', 'discount', 'deal', 'purchase', 'sign up']
        
        if any(indicator in keyword_lower for indicator in commercial_indicators):
            return 'commercial'
        elif any(indicator in keyword_lower for indicator in transactional_indicators):
            return 'transactional'
        elif any(indicator in keyword_lower for indicator in informational_indicators):
            return 'informational'
        else:
            return 'navigational'
    
    def calculate_commercial_score(self, keyword: str, data: Dict) -> float:
        """Calculate commercial intent score (0-100)"""
        score = 0
        
        # Base score from CPC
        cpc = float(data.get('Cpc', 0))
        if cpc > 5:
            score += 30
        elif cpc > 2:
            score += 20
        elif cpc > 0.5:
            score += 10
            
        # Volume consideration
        volume = int(data.get('Volume', 0))
        if 50 <= volume <= 500:
            score += 25
        elif 500 < volume <= 2000:
            score += 35
            
        # Keyword intent classification
        if self.classify_intent(keyword) == 'commercial':
            score += 45
        elif self.classify_intent(keyword) == 'transactional':
            score += 35
            
        return min(score, 100)
    
    def generate_ai_tool_seeds(self) -> List[str]:
        """Generate comprehensive AI tool seed keywords"""
        seeds = []
        
        base_patterns = [
            "AI tool for {category}",
            "best AI {category} tool",
            "AI {category} software",
            "{category} AI assistant",
            "automated {category} with AI",
            "AI powered {category} solution"
        ]
        
        industries = [
            "small business", "enterprise", "startup", "freelancer",
            "ecommerce", "healthcare", "education", "marketing",
            "sales", "customer service", "finance", "real estate"
        ]
        
        categories = [
            "writing", "content creation", "image generation", "video editing",
            "data analysis", "coding", "voice synthesis", "automation",
            "research", "design", "translation", "transcription"
        ]
        
        for pattern in base_patterns:
            for category in categories:
                seeds.append(pattern.format(category=category))
                
        for category in self.ai_tool_categories:
            for industry in industries:
                seeds.append(f"{category} for {industry}")
                seeds.append(f"{category} {industry} pricing")
                seeds.append(f"best {category} for {industry}")
                
        return list(set(seeds))  # Remove duplicates
    
    def competitive_gap_analysis(self, target_domain: str, competitors: List[str]) -> Dict:
        """Perform competitive keyword gap analysis"""
        gap_analysis = {
            'target_domain': target_domain,
            'analysis_date': datetime.now().isoformat(),
            'competitors': competitors,
            'keyword_gaps': [],
            'content_opportunities': []
        }
        
        # Get target domain's organic keywords
        target_keywords = self.semrush.get_domain_organic_keywords(target_domain)
        target_keyword_set = {kw['Keyword'] for kw in target_keywords}
        
        for competitor in competitors:
            competitor_keywords = self.semrush.get_domain_organic_keywords(competitor)
            
            # Find competitor keywords not in target domain
            competitor_keyword_set = {kw['Keyword'] for kw in competitor_keywords}
            gap_keywords = competitor_keyword_set - target_keyword_set
            
            # Filter for AI-related keywords
            ai_gaps = [kw for kw in gap_keywords if any(
                indicator in kw.lower() for indicator in ['ai', 'artificial intelligence', 'machine learning', 'automation']
            )]
            
            gap_analysis['keyword_gaps'].extend(ai_gaps)
            time.sleep(1)  # Rate limiting
            
        # Remove duplicates and sort by potential value
        gap_analysis['keyword_gaps'] = list(set(gap_analysis['keyword_gaps']))
        
        return gap_analysis
    
    def content_opportunity_finder(self, keywords: List[str]) -> pd.DataFrame:
        """Find content opportunities based on SERP analysis"""
        opportunities = []
        
        for keyword in keywords[:50]:  # Limit for API efficiency
            # Get top performing content from Ahrefs
            top_content = self.ahrefs.get_content_explorer(keyword)
            
            if top_content:
                # Analyze content patterns
                avg_word_count = sum(item.get('word_count', 0) for item in top_content[:5]) / 5
                has_video = any('video' in item.get('title', '').lower() for item in top_content)
                has_listicle = any(str(item.get('title', '')).count(('|')[0]) > 3 for item in top_content)
                
                opportunity = {
                    'keyword': keyword,
                    'avg_word_count_top_results': int(avg_word_count),
                    'has_video_content': has_video,
                    'has_listicle_format': has_listicle,
                    'content_gap_score': self.calculate_content_gap_score(top_content),
                    'recommended_format': self.recommend_content_format(keyword, top_content),
                    'recommended_length': int(avg_word_count * 1.2),  # 20% longer
                    'date_analyzed': datetime.now().isoformat()
                }
                
                opportunities.append(opportunity)
            time.sleep(0.5)
            
        return pd.DataFrame(opportunities)
    
    def calculate_content_gap_score(self, top_content: List[Dict]) -> float:
        """Calculate content gap score based on SERP analysis"""
        if not top_content:
            return 100  # Complete gap
            
        # Check for missing content types
        has_how_to = any('how to' in item.get('title', '').lower() for item in top_content)
        has_comparison = any('vs' in item.get('title', '').lower() for item in top_content)
        has_review = any('review' in item.get('title', '').lower() for item in top_content)
        has_case_study = any('case study' in item.get('title', '').lower() for item in top_content)
        
        missing_types = sum([not has_how_to, not has_comparison, not has_review, not has_case_study])
        
        return missing_types * 25  # 0-100 scale
    
    def recommend_content_format(self, keyword: str, top_content: List[Dict]) -> str:
        """Recommend best content format based on keyword and SERP"""
        keyword_lower = keyword.lower()
        
        if 'how to' in keyword_lower or 'tutorial' in keyword_lower:
            return 'step_by_step_guide'
        elif 'vs' in keyword_lower or 'comparison' in keyword_lower:
            return 'comparison_table'
        elif 'review' in keyword_lower:
            return 'detailed_review'
        elif any(word in keyword_lower for word in ['best', 'top', 'list']):
            return 'listicle'
        elif any(word in keyword_lower for word in ['cost', 'price', 'pricing']):
            return 'cost_analysis'
        else:
            # Analyze top content format
            titles = [item.get('title', '') for item in top_content]
            if any('guide' in title.lower() for title in titles):
                return 'comprehensive_guide'
            elif any('vs' in title.lower() for title in titles):
                return 'comparison'
            else:
                return 'educational_article'

def main():
    """Main execution function"""
    # Configuration (replace with actual API keys)
    SEMRUSH_API_KEY = "your_semrush_api_key_here"
    AHREFS_API_TOKEN = "your_ahrefs_api_token_here"
    
    # Initialize researcher
    researcher = AIKeywordResearcher(SEMRUSH_API_KEY, AHREFS_API_TOKEN)
    
    # Generate AI tool seed keywords
    print("Generating AI tool seed keywords...")
    seed_keywords = researcher.generate_ai_tool_seeds()
    print(f"Generated {len(seed_keywords)} seed keywords")
    
    # Discover zero-volume keywords (sample with first 50 seeds)
    print("\nDiscovering zero-volume keywords...")
    zero_volume_df = researcher.discover_zero_volume_keywords(seed_keywords[:50])
    print(f"Found {len(zero_volume_df)} zero-volume keywords")
    
    # Analyze high-intent keywords
    print("\nAnalyzing high-intent keywords...")
    commercial_keywords = [
        "best AI writing tool pricing",
        "Jasper AI vs Copy.ai cost",
        "AI image generator commercial license",
        "AI video editor for business pricing"
    ]
    
    high_intent_df = researcher.analyze_high_intent_keywords(commercial_keywords)
    print(f"Analyzed {len(high_intent_df)} high-intent keywords")
    
    # Save results
    zero_volume_df.to_csv('zero_volume_keywords.csv', index=False)
    high_intent_df.to_csv('high_intent_keywords.csv', index=False)
    
    print("\nResults saved to CSV files")

if __name__ == "__main__":
    main()