from typing import List, Dict, Any
import re

class DataAggregator:
    """
    Aggregates data from multiple sources (PDF, Image, Web) for the same company
    """
    
    def __init__(self):
        self.company_data = {}
    
    def aggregate_multiple_sources(self, all_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Combine multiple analyses of the same company into one comprehensive report
        """
        
        if not all_results:
            return {}
        
        # Group by company name (fuzzy matching)
        company_groups = self.group_by_company(all_results)
        
        # Merge each company group
        merged_results = []
        for company_name, sources in company_groups.items():
            merged = self.merge_company_data(company_name, sources)
            merged_results.append(merged)
        
        return merged_results[0] if len(merged_results) == 1 else merged_results
    
    def group_by_company(self, results: List[Dict[str, Any]]) -> Dict[str, List[Dict]]:
        """Group results by company name"""
        groups = {}
        
        for result in results:
            company = result.get('company', 'Unknown').strip().upper()
            
            # Normalize company name
            company = re.sub(r'\s+(LTD|LIMITED|CORPORATION|CORP|INC)\.?$', '', company, flags=re.IGNORECASE)
            
            # Find similar company in existing groups
            matched = False
            for existing_company in groups.keys():
                if self.is_same_company(company, existing_company):
                    groups[existing_company].append(result)
                    matched = True
                    break
            
            if not matched:
                groups[company] = [result]
        
        return groups
    
    def is_same_company(self, name1: str, name2: str) -> bool:
        """Check if two company names are similar"""
        name1 = name1.upper().replace('.', '').replace(',', '')
        name2 = name2.upper().replace('.', '').replace(',', '')
        
        # Exact match
        if name1 == name2:
            return True
        
        # One contains the other
        if name1 in name2 or name2 in name1:
            return True
        
        # Check significant word overlap
        words1 = set(name1.split())
        words2 = set(name2.split())
        
        common = words1.intersection(words2)
        if len(common) >= 2:  # At least 2 common words
            return True
        
        return False
    
    def merge_company_data(self, company_name: str, sources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Merge data from multiple sources for the same company
        """
        
        # Start with base structure
        merged = {
            'company': sources[0].get('company', company_name),
            'ticker': self.get_best_value(sources, 'ticker'),
            'sources': len(sources),
            'source_types': [s.get('filename', 'Unknown') for s in sources],
        }
        
        # Merge extracted data
        merged['extracted_data'] = self.merge_extracted_data(sources)
        
        # Merge fundamental analysis (take highest scores)
        merged['fundamental_analysis'] = self.merge_fundamental_analysis(sources)
        
        # Merge technical analysis (take most recent/reliable)
        merged['technical_analysis'] = self.merge_technical_analysis(sources)
        
        # Merge sentiment (aggregate sentiments)
        merged['sentiment_analysis'] = self.merge_sentiment(sources)
        
        # Recalculate prediction based on merged data
        merged['prediction_details'] = self.recalculate_prediction(merged)
        
        # Summary fields
        merged['revenue'] = merged['extracted_data']['revenue']['formatted']
        merged['change'] = merged['extracted_data']['growth']
        merged['sentiment'] = merged['sentiment_analysis']['sentiment']
        merged['ai_prediction'] = merged['prediction_details']['prediction']
        merged['confidence'] = merged['prediction_details']['confidence']
        merged['timestamp'] = sources[0].get('timestamp')
        merged['filename'] = f"Merged from {len(sources)} sources"
        
        return merged
    
    def merge_extracted_data(self, sources: List[Dict]) -> Dict[str, Any]:
        """Merge extracted financial data"""
        
        revenues = []
        profits = []
        growths = []
        
        for source in sources:
            extracted = source.get('extracted_data', {})
            
            rev_val = extracted.get('revenue', {}).get('value', 0)
            if rev_val > 0:
                revenues.append(rev_val)
            
            prof_val = extracted.get('profit', {}).get('value', 0)
            if prof_val > 0:
                profits.append(prof_val)
            
            growth_str = extracted.get('growth', '+0%')
            try:
                growth = float(growth_str.replace('%', '').replace('+', ''))
                growths.append(growth)
            except:
                pass
        
        # Take average or most recent
        avg_revenue = sum(revenues) / len(revenues) if revenues else 0
        avg_profit = sum(profits) / len(profits) if profits else 0
        avg_growth = sum(growths) / len(growths) if growths else 0
        
        return {
            'revenue': {
                'value': avg_revenue,
                'unit': 'Cr',
                'formatted': f'₹ {avg_revenue:.2f} Cr'
            },
            'profit': {
                'value': avg_profit,
                'unit': 'Cr',
                'formatted': f'₹ {avg_profit:.2f} Cr'
            },
            'growth': f'+{avg_growth:.2f}%',
            'financials': sources[0].get('extracted_data', {}).get('financials', {})
        }
    
    def merge_fundamental_analysis(self, sources: List[Dict]) -> Dict[str, Any]:
        """Merge fundamental analysis (take best scores)"""
        
        health_scores = []
        
        for source in sources:
            fundamental = source.get('fundamental_analysis', {})
            score = fundamental.get('health_score', 0)
            if score > 0:
                health_scores.append(fundamental)
        
        if not health_scores:
            return sources[0].get('fundamental_analysis', {})
        
        # Take the one with highest health score
        best = max(health_scores, key=lambda x: x.get('health_score', 0))
        
        return best
    
    def merge_technical_analysis(self, sources: List[Dict]) -> Dict[str, Any]:
        """Merge technical analysis (average scores)"""
        
        technical_scores = []
        
        for source in sources:
            technical = source.get('technical_analysis', {})
            score = technical.get('technical_score', 0)
            if score > 0:
                technical_scores.append(technical)
        
        if not technical_scores:
            return sources[0].get('technical_analysis', {})
        
        # Average the scores
        avg_score = sum(t.get('technical_score', 0) for t in technical_scores) / len(technical_scores)
        
        result = technical_scores[0].copy()
        result['technical_score'] = int(avg_score)
        
        return result
    
    def merge_sentiment(self, sources: List[Dict]) -> Dict[str, Any]:
        """Merge sentiment from multiple sources"""
        
        sentiments = []
        
        for source in sources:
            sentiment = source.get('sentiment_analysis', {})
            if sentiment:
                sentiments.append(sentiment)
        
        if not sentiments:
            return {'sentiment': 'Neutral', 'confidence': 50}
        
        # Count sentiment types
        bullish = sum(1 for s in sentiments if s.get('sentiment') == 'Bullish')
        bearish = sum(1 for s in sentiments if s.get('sentiment') == 'Bearish')
        neutral = len(sentiments) - bullish - bearish
        
        # Determine overall sentiment
        if bullish > bearish and bullish > neutral:
            overall = 'Bullish'
        elif bearish > bullish and bearish > neutral:
            overall = 'Bearish'
        else:
            overall = 'Neutral'
        
        # Average confidence
        avg_conf = sum(s.get('confidence', 50) for s in sentiments) / len(sentiments)
        
        return {
            'sentiment': overall,
            'confidence': int(avg_conf),
            'sources_analyzed': len(sentiments)
        }
    
    def recalculate_prediction(self, merged_data: Dict) -> Dict[str, Any]:
        """Recalculate prediction based on merged data"""
        
        fundamental = merged_data.get('fundamental_analysis', {})
        technical = merged_data.get('technical_analysis', {})
        sentiment = merged_data.get('sentiment_analysis', {})
        
        # Calculate confidence
        confidence = 0
        reasons = []
        
        # Fundamental (40%)
        fund_score = fundamental.get('health_score', 50)
        confidence += (fund_score / 100) * 40
        reasons.append(f"Fundamental Score: {fund_score}/100 from {merged_data.get('sources', 1)} sources")
        
        # Technical (30%)
        tech_score = technical.get('technical_score', 50)
        confidence += (tech_score / 100) * 30
        reasons.append(f"Technical Signal: {technical.get('technical_signal', 'Neutral')}")
        
        # Sentiment (20%)
        if sentiment.get('sentiment') == 'Bullish':
            confidence += 20
            reasons.append("Bullish sentiment across sources")
        elif sentiment.get('sentiment') == 'Bearish':
            confidence += 5
            reasons.append("Bearish sentiment detected")
        else:
            confidence += 10
        
        # Multi-source bonus (10%)
        if merged_data.get('sources', 1) >= 2:
            confidence += 10
            reasons.append(f"Data verified from {merged_data.get('sources')} independent sources")
        
        confidence = min(100, int(confidence))
        
        prediction = "HOLD" if confidence >= 65 else "NOT HOLD"
        
        return {
            'prediction': prediction,
            'confidence': confidence,
            'reasons': reasons,
            'recommendation': f"{'Good' if confidence >= 65 else 'Weak'} investment opportunity based on {merged_data.get('sources', 1)} sources",
            'breakdown': {
                'fundamental_score': fund_score,
                'technical_score': tech_score,
                'sentiment_score': sentiment.get('confidence', 50),
                'overall_grade': fundamental.get('investment_grade', 'N/A')
            }
        }
    
    def get_best_value(self, sources: List[Dict], key: str) -> Any:
        """Get best non-empty value for a key"""
        for source in sources:
            value = source.get(key)
            if value and value != 'N/A' and value != 'Unknown':
                return value
        return 'N/A'
