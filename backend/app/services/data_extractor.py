import re
from typing import Dict, Any

class FinancialDataExtractor:
    """Extract financial data from parsed text"""
    
    def extract_all(self, text: str) -> Dict[str, Any]:
        """Extract all financial information"""
        
        return {
            'company': self.extract_company_name(text),
            'ticker': self.extract_ticker(text),
            'revenue': self.extract_revenue(text),
            'profit': self.extract_profit(text),
            'growth': self.extract_growth(text),
            'financials': self.extract_detailed_financials(text)
        }
    
    def extract_company_name(self, text: str) -> str:
        """Extract company name"""
        patterns = [
            r'([A-Z][A-Za-z\s&]+(?:Limited|Ltd|Corporation|Corp|Inc|Bank))',
            r'Company[:\s]+([A-Z][A-Za-z\s&]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                if len(name) > 5:
                    return name
        
        return "Unknown Company"
    
    def extract_ticker(self, text: str) -> str:
        """Extract ticker/scrip code"""
        patterns = [
            r'Scrip Code[:\s]+([A-Z0-9]+)',
            r'Symbol[:\s]+([A-Z0-9]+)',
            r'Ticker[:\s]+([A-Z0-9:]+)',
            r'BSE[:\s]*([0-9]{6})',
            r'NSE[:\s]*([A-Z]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "N/A"
    
    def extract_revenue(self, text: str) -> Dict[str, Any]:
        """Extract revenue with MUCH better pattern matching"""
        
        # Clean text first
        text_cleaned = text.replace(',', '').replace('₹', '').replace('Rs.', '').replace('Rs', '')
        
        patterns = [
            # Pattern 1: Table format - "Total revenue" followed by numbers
            r'Total\s+revenue[^\d]*?([\d.]+)',
            # Pattern 2: Revenue from operations
            r'Revenue\s+from\s+operations[^\d]*?([\d.]+)',
            # Pattern 3: Total income
            r'Total\s+income[^\d]*?([\d.]+)',
            # Pattern 4: Looking for "a. Total revenue" (like in your PDF)
            r'a\.\s*Total\s+revenue[^\d]*?([\d.]+)',
            # Pattern 5: Just "Revenue" with number
            r'(?:^|\s)Revenue[^\d]*?([\d.]+)',
        ]
        
        found_values = []
        
        for pattern in patterns:
            matches = re.finditer(pattern, text_cleaned, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                try:
                    value_str = match.group(1).strip()
                    value = float(value_str)
                    
                    # Skip very small or very large values (likely not revenue)
                    if 0.01 < value < 100000000:
                        found_values.append(value)
                        
                except (ValueError, IndexError):
                    continue
        
        # If we found values, pick the most reasonable one
        if found_values:
            # Remove duplicates and sort
            unique_values = sorted(set(found_values), reverse=True)
            
            # Pick the largest reasonable value (likely in lakhs or crores)
            for val in unique_values:
                # If value is between 0.1 and 10000, it's likely in Crores
                if 0.1 <= val <= 10000:
                    return {
                        'value': round(val, 2),
                        'unit': 'Cr',
                        'formatted': f'₹ {val:,.2f} Cr'
                    }
                # If value > 10000, it's likely in Lakhs, convert to Crores
                elif val > 10000:
                    val_cr = val / 100
                    return {
                        'value': round(val_cr, 2),
                        'unit': 'Cr',
                        'formatted': f'₹ {val_cr:,.2f} Cr'
                    }
        
        # Last resort: Look for ANY large numbers in financial context
        large_numbers = re.findall(r'\b([\d.]+)\b', text_cleaned)
        if large_numbers:
            for num_str in large_numbers:
                try:
                    val = float(num_str)
                    if 10 <= val <= 10000:  # Reasonable revenue range in Crores
                        return {
                            'value': round(val, 2),
                            'unit': 'Cr',
                            'formatted': f'₹ {val:,.2f} Cr'
                        }
                except ValueError:
                    continue
        
        # If absolutely nothing found, return 0
        print("⚠️ WARNING: Could not extract revenue from document")
        return {
            'value': 0,
            'unit': 'Cr',
            'formatted': '₹ 0.00 Cr'
        }
    
    def extract_profit(self, text: str) -> Dict[str, Any]:
        """Extract profit with better pattern matching"""
        
        text_cleaned = text.replace(',', '').replace('₹', '').replace('Rs.', '').replace('Rs', '')
        
        patterns = [
            r'Profit\s+for\s+the\s+period[^\d]*?([\d.]+)',
            r'Net\s+profit[^\d]*?([\d.]+)',
            r'Profit\s+after\s+tax[^\d]*?([\d.]+)',
            r'PAT[^\d]*?([\d.]+)',
        ]
        
        found_values = []
        
        for pattern in patterns:
            matches = re.finditer(pattern, text_cleaned, re.IGNORECASE)
            for match in matches:
                try:
                    value = float(match.group(1).strip())
                    if 0.01 < value < 100000:
                        found_values.append(value)
                except (ValueError, IndexError):
                    continue
        
        if found_values:
            # Pick largest reasonable value
            profit = max(found_values)
            
            if profit > 1000:  # Likely in lakhs
                profit = profit / 100  # Convert to crores
            
            return {
                'value': round(profit, 2),
                'unit': 'Cr',
                'formatted': f'₹ {profit:,.2f} Cr'
            }
        
        print("⚠️ WARNING: Could not extract profit from document")
        return {
            'value': 0,
            'unit': 'Cr',
            'formatted': '₹ 0.00 Cr'
        }
    
    def extract_growth(self, text: str) -> str:
        """Extract growth rate"""
        patterns = [
            r'Growth[:\s]*([+-]?\d+\.?\d*)\s*%',
            r'Change[:\s]*([+-]?\d+\.?\d*)\s*%',
            r'YoY[:\s]*([+-]?\d+\.?\d*)\s*%',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    value = float(match.group(1))
                    return f"+{value}%" if value >= 0 else f"{value}%"
                except ValueError:
                    pass
        
        return "+0%"
    
    def extract_detailed_financials(self, text: str) -> Dict[str, Any]:
        """Extract detailed financial line items"""
        return {
            'expenses': self.extract_expenses(text),
            'assets': self.extract_assets(text),
            'liabilities': self.extract_liabilities(text),
        }
    
    def extract_expenses(self, text: str) -> float:
        """Extract total expenses"""
        text_cleaned = text.replace(',', '')
        pattern = r'Total\s+expenses[^\d]*?([\d.]+)'
        match = re.search(pattern, text_cleaned, re.IGNORECASE)
        if match:
            try:
                value = float(match.group(1))
                return value / 100 if value > 1000 else value
            except ValueError:
                pass
        return 0
    
    def extract_assets(self, text: str) -> float:
        """Extract total assets"""
        text_cleaned = text.replace(',', '')
        pattern = r'Total\s+assets[^\d]*?([\d.]+)'
        match = re.search(pattern, text_cleaned, re.IGNORECASE)
        if match:
            try:
                value = float(match.group(1))
                return value / 100 if value > 1000 else value
            except ValueError:
                pass
        return 0
    
    def extract_liabilities(self, text: str) -> float:
        """Extract total liabilities"""
        text_cleaned = text.replace(',', '')
        pattern = r'Total\s+liabilities[^\d]*?([\d.]+)'
        match = re.search(pattern, text_cleaned, re.IGNORECASE)
        if match:
            try:
                value = float(match.group(1))
                return value / 100 if value > 1000 else value
            except ValueError:
                pass
        return 0
