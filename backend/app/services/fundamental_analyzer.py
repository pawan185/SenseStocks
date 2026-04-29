from typing import Dict, Any

class FundamentalAnalyzer: 
    """
    Calculate fundamental metrics from extracted financial data
    No external API calls - everything from uploaded documents
    """
    
    def analyze(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate fundamental analysis metrics
        """
        try:
            revenue_value = extracted_data.get('revenue', {}).get('value', 0)
            profit_value = extracted_data.get('profit', {}).get('value', 0)
            growth_str = extracted_data.get('growth', '+0%')
            financials = extracted_data.get('financials', {})
            
            # Parse growth rate
            growth_rate = self.parse_growth(growth_str)
            
            # Calculate fundamental metrics
            fundamental_metrics = {
                # Basic metrics
                'revenue_cr': revenue_value,
                'profit_cr': profit_value,
                'growth_rate': growth_rate,
                
                # Profitability metrics
                'profit_margin': self.calculate_profit_margin(revenue_value, profit_value),
                'revenue_quality': self.assess_revenue_quality(revenue_value),
                
                # Growth assessment
                'growth_quality': self.assess_growth_quality(growth_rate),
                'growth_trend': self.determine_growth_trend(growth_rate),
                
                # Valuation metrics (from extracted data)
                'eps': financials.get('eps', 0),
                'pe_ratio': financials.get('pe_ratio', 0),
                'book_value': financials.get('book_value', 0),
                'market_cap': financials.get('market_cap', 'N/A'),
                
                # Financial health
                'financial_health': self.assess_financial_health(revenue_value, profit_value, growth_rate),
                'health_score': self.calculate_health_score(revenue_value, profit_value, growth_rate),
                
                # Investment metrics
                'investment_grade': self.calculate_investment_grade(revenue_value, profit_value, growth_rate),
                'risk_level': self.assess_risk_level(revenue_value, profit_value, growth_rate),
            }
            
            return fundamental_metrics
            
        except Exception as e:
            return {
                'error': str(e),
                'health_score': 0,
                'investment_grade': 'Unknown'
            }
    
    def parse_growth(self, growth_str: str) -> float:
        """Parse growth string to float"""
        try:
            return float(growth_str.replace('%', '').replace('+', ''))
        except:
            return 0.0
    
    def calculate_profit_margin(self, revenue: float, profit: float) -> float:
        """Calculate profit margin %"""
        if revenue > 0:
            return round((profit / revenue) * 100, 2)
        return 0.0
    
    def assess_revenue_quality(self, revenue: float) -> str:
        """Assess revenue quality"""
        if revenue >= 10000:  # 10,000 Cr+
            return "Large Cap"
        elif revenue >= 1000:  # 1,000-10,000 Cr
            return "Mid Cap"
        elif revenue >= 100:   # 100-1,000 Cr
            return "Small Cap"
        else:
            return "Micro Cap"
    
    def assess_growth_quality(self, growth_rate: float) -> str:
        """Assess growth quality"""
        if growth_rate >= 20:
            return "Exceptional Growth"
        elif growth_rate >= 15:
            return "High Growth"
        elif growth_rate >= 10:
            return "Good Growth"
        elif growth_rate >= 5:
            return "Moderate Growth"
        elif growth_rate >= 0:
            return "Slow Growth"
        else:
            return "Negative Growth"
    
    def determine_growth_trend(self, growth_rate: float) -> str:
        """Determine growth trend"""
        if growth_rate >= 15:
            return "Strong Upward"
        elif growth_rate >= 5:
            return "Upward"
        elif growth_rate >= -5:
            return "Stable"
        else:
            return "Declining"
    
    def assess_financial_health(self, revenue: float, profit: float, growth: float) -> str:
        """Overall financial health assessment"""
        score = 0
        
        # Revenue score
        if revenue >= 1000:
            score += 3
        elif revenue >= 100:
            score += 2
        else:
            score += 1
        
        # Profitability score
        if profit > 0:
            profit_margin = (profit / revenue * 100) if revenue > 0 else 0
            if profit_margin >= 15:
                score += 3
            elif profit_margin >= 10:
                score += 2
            else:
                score += 1
        
        # Growth score
        if growth >= 15:
            score += 3
        elif growth >= 5:
            score += 2
        elif growth >= 0:
            score += 1
        
        # Determine health
        if score >= 8:
            return "Excellent"
        elif score >= 6:
            return "Good"
        elif score >= 4:
            return "Average"
        else:
            return "Poor"
    
    def calculate_health_score(self, revenue: float, profit: float, growth: float) -> int:
        """Calculate health score (0-100)"""
        score = 0
        
        # Revenue component (30 points)
        if revenue >= 10000:
            score += 30
        elif revenue >= 1000:
            score += 25
        elif revenue >= 100:
            score += 20
        else:
            score += 10
        
        # Profitability component (40 points)
        if profit > 0 and revenue > 0:
            profit_margin = (profit / revenue) * 100
            if profit_margin >= 20:
                score += 40
            elif profit_margin >= 15:
                score += 35
            elif profit_margin >= 10:
                score += 30
            elif profit_margin >= 5:
                score += 20
            else:
                score += 10
        
        # Growth component (30 points)
        if growth >= 20:
            score += 30
        elif growth >= 15:
            score += 25
        elif growth >= 10:
            score += 20
        elif growth >= 5:
            score += 15
        elif growth >= 0:
            score += 10
        else:
            score += 5
        
        return min(score, 100)
    
    def calculate_investment_grade(self, revenue: float, profit: float, growth: float) -> str:
        """Calculate investment grade"""
        health_score = self.calculate_health_score(revenue, profit, growth)
        
        if health_score >= 85:
            return "AAA - Excellent"
        elif health_score >= 75:
            return "AA - Very Good"
        elif health_score >= 65:
            return "A - Good"
        elif health_score >= 55:
            return "BBB - Average"
        elif health_score >= 45:
            return "BB - Below Average"
        else:
            return "B - Poor"
    
    def assess_risk_level(self, revenue: float, profit: float, growth: float) -> str:
        """Assess investment risk level"""
        health_score = self.calculate_health_score(revenue, profit, growth)
        
        if health_score >= 75:
            return "Low Risk"
        elif health_score >= 55:
            return "Medium Risk"
        else:
            return "High Risk"
