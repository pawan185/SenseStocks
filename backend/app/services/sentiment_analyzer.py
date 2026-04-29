import re
from typing import Dict, Any, Optional
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import torch
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """
    Enhanced sentiment analysis for financial text using FinBERT + keyword fallback
    Returns: Bullish, Bearish, or Neutral with confidence scores
    """
    
    def __init__(self):
        # Positive/Bullish keywords
        self.positive_keywords = [
            'profit', 'growth', 'increase', 'rise', 'gain', 'strong', 'positive',
            'improved', 'better', 'higher', 'up', 'surge', 'jump', 'boost',
            'expansion', 'record', 'beat', 'exceed', 'outperform', 'robust',
            'momentum', 'breakthrough', 'success', 'achievement', 'revenue growth',
            'margin expansion', 'upgrade', 'buy', 'overweight', 'accumulate'
        ]
        
        # Negative/Bearish keywords
        self.negative_keywords = [
            'loss', 'decline', 'decrease', 'fall', 'drop', 'weak', 'negative',
            'worse', 'lower', 'down', 'plunge', 'crash', 'concern', 'risk',
            'challenge', 'difficulty', 'pressure', 'slowdown', 'miss', 'underperform',
            'disappointing', 'warning', 'cut', 'reduce', 'downgrade', 'sell',
            'underweight', 'avoid', 'bankruptcy', 'debt', 'litigation'
        ]
        
        # Initialize FinBERT model (lazy loading)
        self.finbert_model = None
        self.finbert_tokenizer = None
        self.sentiment_pipeline = None
        self._model_loaded = False
        
    def _load_finbert(self):
        """Load FinBERT model (called only when needed)"""
        if self._model_loaded:
            return True
            
        try:
            logger.info("Loading FinBERT model...")
            model_name = "ProsusAI/finbert"
            
            # Load tokenizer and model
            self.finbert_tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.finbert_model = AutoModelForSequenceClassification.from_pretrained(model_name)
            
            # Create sentiment pipeline
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model=self.finbert_model,
                tokenizer=self.finbert_tokenizer,
                device=0 if torch.cuda.is_available() else -1  # Use GPU if available
            )
            
            self._model_loaded = True
            logger.info("FinBERT model loaded successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load FinBERT model: {e}")
            logger.warning("Falling back to keyword-based sentiment analysis")
            return False
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Main sentiment analysis function with FinBERT + keyword fallback
        
        Args:
            text: Financial text to analyze
            
        Returns:
            Dictionary with sentiment, score, confidence, and factors
        """
        if not text or len(text.strip()) < 10:
            return self._neutral_response()
        
        # Try FinBERT first
        finbert_result = self._analyze_with_finbert(text)
        
        # Get keyword-based analysis as backup
        keyword_result = self._analyze_with_keywords(text)
        
        # If FinBERT worked, combine both approaches
        if finbert_result:
            combined_result = self._combine_results(finbert_result, keyword_result)
            return combined_result
        
        # Fall back to keyword-based only
        logger.warning("Using keyword-based sentiment analysis")
        return keyword_result
    
    def _analyze_with_finbert(self, text: str) -> Optional[Dict[str, Any]]:
        """Analyze sentiment using FinBERT model"""
        try:
            # Load model if not already loaded
            if not self._load_finbert():
                return None
            
            # Split text into chunks (FinBERT max 512 tokens)
            chunks = self._split_text(text, max_length=512)
            
            # Analyze each chunk
            chunk_sentiments = []
            for chunk in chunks[:5]:  # Limit to first 5 chunks
                result = self.sentiment_pipeline(chunk)[0]
                chunk_sentiments.append(result)
            
            # Aggregate results
            aggregated = self._aggregate_finbert_results(chunk_sentiments)
            
            return aggregated
            
        except Exception as e:
            logger.error(f"FinBERT analysis failed: {e}")
            return None
    
    def _analyze_with_keywords(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using keyword matching (original method)"""
        text_lower = text.lower()
        
        # Count positive and negative keywords
        positive_count = sum(1 for word in self.positive_keywords if word in text_lower)
        negative_count = sum(1 for word in self.negative_keywords if word in text_lower)
        
        total = positive_count + negative_count
        if total == 0:
            return self._neutral_response()
        
        # Calculate sentiment score
        positive_ratio = positive_count / total
        
        # Determine sentiment
        if positive_ratio >= 0.6:
            sentiment = 'Bullish'
            score = positive_ratio
        elif positive_ratio <= 0.4:
            sentiment = 'Bearish'
            score = 1 - positive_ratio
        else:
            sentiment = 'Neutral'
            score = 0.5
        
        # Extract factors
        positive_factors = self._extract_factors(text, self.positive_keywords)
        negative_factors = self._extract_factors(text, self.negative_keywords)
        
        return {
            'sentiment': sentiment,
            'score': round(score, 2),
            'confidence': int(score * 100),
            'positive_factors': positive_factors[:3],
            'negative_factors': negative_factors[:3],
            'method': 'keyword',
            'polarity': self._calculate_polarity(positive_count, negative_count)
        }
    
    def _aggregate_finbert_results(self, results: list) -> Dict[str, Any]:
        """Aggregate FinBERT results from multiple chunks"""
        if not results:
            return self._neutral_response()
        
        # Count sentiment labels
        label_counts = {'positive': 0, 'negative': 0, 'neutral': 0}
        total_score = 0.0
        
        for result in results:
            label = result['label'].lower()
            score = result['score']
            
            label_counts[label] += 1
            total_score += score
        
        # Determine overall sentiment
        max_label = max(label_counts, key=label_counts.get)
        avg_confidence = total_score / len(results)
        
        # Map to our format
        sentiment_map = {
            'positive': 'Bullish',
            'negative': 'Bearish',
            'neutral': 'Neutral'
        }
        
        sentiment = sentiment_map[max_label]
        
        # Calculate polarity score (-1 to 1)
        pos_ratio = label_counts['positive'] / len(results)
        neg_ratio = label_counts['negative'] / len(results)
        polarity = pos_ratio - neg_ratio
        
        return {
            'sentiment': sentiment,
            'score': round(avg_confidence, 2),
            'confidence': int(avg_confidence * 100),
            'positive_factors': [],
            'negative_factors': [],
            'method': 'finbert',
            'polarity': round(polarity, 2),
            'label_distribution': label_counts
        }
    
    def _combine_results(self, finbert_result: Dict, keyword_result: Dict) -> Dict[str, Any]:
        """Combine FinBERT and keyword-based results for better accuracy"""
        
        # Weight: 70% FinBERT, 30% keywords
        finbert_weight = 0.7
        keyword_weight = 0.3
        
        # Calculate combined confidence
        combined_confidence = (
            finbert_result['confidence'] * finbert_weight +
            keyword_result['confidence'] * keyword_weight
        )
        
        # Calculate combined polarity
        combined_polarity = (
            finbert_result['polarity'] * finbert_weight +
            keyword_result['polarity'] * keyword_weight
        )
        
        # Determine final sentiment based on both
        if finbert_result['sentiment'] == keyword_result['sentiment']:
            # Both agree - high confidence
            final_sentiment = finbert_result['sentiment']
            confidence_boost = 1.1  # 10% boost for agreement
        else:
            # Disagree - use FinBERT but lower confidence
            final_sentiment = finbert_result['sentiment']
            confidence_boost = 0.9  # 10% reduction for disagreement
        
        final_confidence = min(int(combined_confidence * confidence_boost), 100)
        
        return {
            'sentiment': final_sentiment,
            'score': round(combined_confidence / 100, 2),
            'confidence': final_confidence,
            'positive_factors': keyword_result['positive_factors'],
            'negative_factors': keyword_result['negative_factors'],
            'method': 'hybrid',
            'polarity': round(combined_polarity, 2),
            'finbert_sentiment': finbert_result['sentiment'],
            'keyword_sentiment': keyword_result['sentiment'],
            'models_agree': finbert_result['sentiment'] == keyword_result['sentiment']
        }
    
    def _split_text(self, text: str, max_length: int = 512) -> list:
        """Split text into chunks for FinBERT (max 512 tokens)"""
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0
        
        for word in words:
            current_length += len(word) + 1  # +1 for space
            if current_length > max_length:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = len(word)
            else:
                current_chunk.append(word)
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks if chunks else [text]
    
    def _extract_factors(self, text: str, keywords: list) -> list:
        """Extract sentences containing keywords"""
        factors = []
        sentences = re.split(r'[.!?]', text)
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            for keyword in keywords:
                if keyword in sentence_lower and len(sentence.strip()) > 20:
                    factors.append(sentence.strip())
                    break
        
        return factors
    
    def _calculate_polarity(self, positive_count: int, negative_count: int) -> float:
        """Calculate polarity score from -1 (bearish) to 1 (bullish)"""
        total = positive_count + negative_count
        if total == 0:
            return 0.0
        return (positive_count - negative_count) / total
    
    def _neutral_response(self) -> Dict[str, Any]:
        """Return neutral sentiment response"""
        return {
            'sentiment': 'Neutral',
            'score': 0.5,
            'confidence': 50,
            'positive_factors': [],
            'negative_factors': [],
            'method': 'default',
            'polarity': 0.0
        }
    
    def get_model_status(self) -> Dict[str, bool]:
        """Check if FinBERT model is loaded"""
        return {
            'finbert_loaded': self._model_loaded,
            'finbert_available': self.sentiment_pipeline is not None
        }
