import os
from typing import Dict, Any, List
from pathlib import Path
import json
from PyPDF2 import PdfReader
from PIL import Image
import pytesseract
import requests
from bs4 import BeautifulSoup
import pandas as pd
from pdf2image import convert_from_path
import io

class DocumentParser:
    """
    Enhanced parser for multiple formats + embedded images
    """
    
    def __init__(self):
        self.supported_formats = {
            'pdf': self.parse_pdf_with_images,
            'png': self.parse_image,
            'jpg': self.parse_image,
            'jpeg': self.parse_image,
            'xlsx': self.parse_excel,
            'xls': self.parse_excel,
            'csv': self.parse_csv,
            'txt': self.parse_text,
            'json': self.parse_json,
        }
    
    async def parse_multiple_documents(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """Parse multiple documents at once"""
        results = []
        for file_path in file_paths:
            result = await self.parse_document(file_path)
            result['source_file'] = file_path
            results.append(result)
        return results
    
    async def parse_document(self, file_path: str) -> Dict[str, Any]:
        """Main parsing function"""
        try:
            extension = Path(file_path).suffix.lower().replace('.', '')
            
            # Check if it's a web scraping request
            if extension == 'json':
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    if 'url' in data and 'type' in data:
                        return await self.parse_url(data['url'])
            
            # Parse based on file type
            parser = self.supported_formats.get(extension)
            if not parser:
                raise ValueError(f"Unsupported format: {extension}")
            
            result = await parser(file_path)
            result['file_type'] = extension
            return result
            
        except Exception as e:
            return {
                'error': str(e),
                'file_type': 'unknown',
                'text': '',
                'images': []
            }
    
    async def parse_pdf_with_images(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text AND images from PDF
        Process images with OCR
        """
        try:
            # Step 1: Extract text
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
            # Step 2: Convert PDF pages to images and extract embedded images
            images_text = []
            try:
                # Convert each PDF page to image
                images = convert_from_path(file_path, dpi=300)
                
                for i, img in enumerate(images):
                    # OCR on the page image to catch any text in images
                    img_text = pytesseract.image_to_string(img)
                    if img_text.strip():
                        images_text.append({
                            'page': i+1,
                            'text': img_text,
                            'source': 'pdf_page_image'
                        })
            except Exception as img_error:
                print(f"Could not extract images from PDF: {img_error}")
            
            # Combine all text
            combined_text = text
            for img_data in images_text:
                combined_text += f"\n[IMAGE FROM PAGE {img_data['page']}]\n{img_data['text']}\n"
            
            return {
                'text': combined_text,
                'raw_text': text,
                'images_extracted': len(images_text),
                'images_data': images_text,
                'pages': len(reader.pages),
                'success': True
            }
        except Exception as e:
            return {'error': str(e), 'text': '', 'success': False}
    
    async def parse_image(self, file_path: str) -> Dict[str, Any]:
        """
        OCR processing for images
        Enhanced to detect charts, tables, graphs
        """
        try:
            image = Image.open(file_path)
            
            # OCR text extraction
            text = pytesseract.image_to_string(image)
            
            # Try to detect if it's a chart/graph
            image_type = self.detect_image_type(image, text)
            
            return {
                'text': text,
                'image_type': image_type,
                'dimensions': image.size,
                'success': True
            }
        except Exception as e:
            return {'error': str(e), 'text': '', 'success': False}
    
    def detect_image_type(self, image: Image, text: str) -> str:
        """Detect if image is chart, table, or document"""
        # Simple heuristic based on text content
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['chart', 'graph', 'revenue', 'profit', 'growth']):
            return 'financial_chart'
        elif any(keyword in text_lower for keyword in ['table', 'quarter', 'year']):
            return 'financial_table'
        else:
            return 'financial_document'
    
    async def parse_excel(self, file_path: str) -> Dict[str, Any]:
        """Parse Excel files"""
        try:
            excel_file = pd.ExcelFile(file_path)
            all_text = ""
            sheets_data = {}
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                all_text += df.to_string() + "\n"
                sheets_data[sheet_name] = df.to_dict('records')
            
            return {
                'text': all_text,
                'sheets': sheets_data,
                'success': True
            }
        except Exception as e:
            return {'error': str(e), 'text': '', 'success': False}
    
    async def parse_csv(self, file_path: str) -> Dict[str, Any]:
        """Parse CSV files"""
        try:
            df = pd.read_csv(file_path)
            text = df.to_string()
            
            return {
                'text': text,
                'data': df.to_dict('records'),
                'success': True
            }
        except Exception as e:
            return {'error': str(e), 'text': '', 'success': False}
    
    async def parse_text(self, file_path: str) -> Dict[str, Any]:
        """Parse plain text"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            return {
                'text': text,
                'success': True
            }
        except Exception as e:
            return {'error': str(e), 'text': '', 'success': False}
    
    async def parse_json(self, file_path: str) -> Dict[str, Any]:
        """Parse JSON files"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            return {
                'text': json.dumps(data, indent=2),
                'data': data,
                'success': True
            }
        except Exception as e:
            return {'error': str(e), 'text': '', 'success': False}
    
    async def parse_url(self, url: str) -> Dict[str, Any]:
        """Scrape web content"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = soup.find('title').get_text() if soup.find('title') else ""
            
            # Extract main content
            for script in soup(["script", "style"]):
                script.decompose()
            
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            return {
                'text': text,
                'title': title,
                'url': url,
                'success': True
            }
        except Exception as e:
            return {'error': str(e), 'text': '', 'success': False}
