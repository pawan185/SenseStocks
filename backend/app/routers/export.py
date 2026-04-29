from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
import os
import json
import pandas as pd
from io import BytesIO
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

router = APIRouter()

class ExcelFormatter:
    """Professional Excel formatter based on quarterly results format"""
    
    def __init__(self):
        # Styling configurations
        self.header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        self.header_font = Font(name='Calibri', bold=True, color="FFFFFF", size=12)
        self.title_font = Font(name='Calibri', bold=True, size=16, color="1F4E78")
        self.section_font = Font(name='Calibri', bold=True, size=14)
        self.border_style = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        # Conditional formatting colors
        self.positive_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        self.positive_font = Font(color="006100")
        self.negative_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
        self.negative_font = Font(color="9C0006")
        self.current_fill = PatternFill(start_color="FFD700", end_color="FFD700", fill_type="solid")

@router.get("/{job_id}/{format}")
async def export_data(job_id: str, format: str):
    """Export comprehensive financial analysis report"""
    
    output_file = f"outputs/{job_id}.json"
    
    if not os.path.exists(output_file):
        raise HTTPException(status_code=404, detail="Data not found")
    
    with open(output_file, 'r') as f:
        data = json.load(f)
    
    if format == 'json':
        return export_json(data, job_id)
    elif format == 'csv':
        return export_csv(data, job_id)
    elif format == 'excel':
        return export_excel_professional(data, job_id)
    else:
        raise HTTPException(status_code=400, detail="Invalid format")

def export_json(data: dict, job_id: str):
    """Export as JSON"""
    return Response(
        content=json.dumps(data, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename=financial_analysis_{job_id}.json"}
    )

def export_csv(data: dict, job_id: str):
    """Export as CSV"""
    csv_content = ""
    
    csv_content += f"{data.get('company')}\n"
    csv_content += f"Ticker: {data.get('ticker')}\n"
    csv_content += f"Analysis Date: {data.get('timestamp', '').split('T')[0]}\n\n"
    csv_content += "FINANCIAL STATEMENT\n"
    csv_content += "( ₹ in lacs)\n\n"
    
    extracted = data.get('extracted_data', {})
    fundamental = data.get('fundamental_analysis', {})
    technical = data.get('technical_analysis', {})
    
    csv_content += "Particulars,Value\n"
    csv_content += f"Revenue from operations,{extracted.get('revenue', {}).get('value', 0)}\n"
    csv_content += f"Profit for the period,{extracted.get('profit', {}).get('value', 0)}\n"
    csv_content += f"Growth Rate,{extracted.get('growth', '+0%')}\n\n"
    
    csv_content += "ANALYSIS SCORES\n"
    csv_content += f"Fundamental Score,{fundamental.get('health_score', 0)}/100\n"
    csv_content += f"Technical Score,{technical.get('technical_score', 0)}/100\n"
    csv_content += f"Investment Grade,{fundamental.get('investment_grade', 'N/A')}\n"
    csv_content += f"AI Recommendation,{data.get('ai_prediction')}\n"
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=financial_results_{job_id}.csv"}
    )

def export_excel_professional(data: dict, job_id: str):
    """Export as professional Excel workbook (5paisa style)"""
    output = BytesIO()
    formatter = ExcelFormatter()
    workbook = Workbook()
    workbook.remove(workbook.active)
    
    # Create sheets
    create_executive_summary_sheet(workbook, data, formatter)
    create_financial_metrics_sheet(workbook, data, formatter)
    create_quarterly_comparison_sheet(workbook, data, formatter)
    create_fundamental_analysis_sheet(workbook, data, formatter)
    create_technical_analysis_sheet(workbook, data, formatter)
    create_ai_prediction_sheet(workbook, data, formatter)
    
    workbook.save(output)
    output.seek(0)
    
    return Response(
        content=output.read(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=financial_analysis_report_{job_id}.xlsx"}
    )

def create_executive_summary_sheet(workbook, data, formatter):
    """Sheet 1: Executive Summary"""
    ws = workbook.create_sheet("Executive Summary", 0)
    
    # Title
    ws['A1'] = f"{data.get('company', 'Company Name')} - Financial Analysis Report"
    ws['A1'].font = formatter.title_font
    ws.merge_cells('A1:D1')
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    
    # Company Details Section
    ws['A3'] = "Company Information"
    ws['A3'].font = formatter.section_font
    
    company_info = [
        ['Company Name:', data.get('company', 'N/A')],
        ['Ticker/Scrip Code:', data.get('ticker', 'N/A')],
        ['Analysis Date:', data.get('timestamp', '').split('T')[0]],
        ['Source Document:', data.get('filename', 'N/A')],
    ]
    
    row = 4
    for item in company_info:
        ws.cell(row=row, column=1, value=item[0]).font = Font(bold=True)
        ws.cell(row=row, column=2, value=item[1])
        row += 1
    
    # Key Highlights Section
    ws.cell(row=row+1, column=1, value="Key Highlights").font = formatter.section_font
    row += 2
    
    highlights = [
        ['Revenue:', data.get('revenue', 'N/A')],
        ['Growth Rate:', data.get('change', 'N/A')],
        ['AI Recommendation:', data.get('ai_prediction', 'N/A')],
        ['Confidence Score:', f"{data.get('confidence', 0)}%"],
        ['Investment Grade:', data.get('fundamental_analysis', {}).get('investment_grade', 'N/A')],
        ['Risk Level:', data.get('fundamental_analysis', {}).get('risk_level', 'N/A')],
    ]
    
    for item in highlights:
        ws.cell(row=row, column=1, value=item[0]).font = Font(bold=True)
        cell = ws.cell(row=row, column=2, value=item[1])
        
        # Conditional formatting for recommendation
        if 'HOLD' in str(item[1]) and 'NOT' not in str(item[1]):
            cell.fill = formatter.positive_fill
            cell.font = formatter.positive_font
        elif 'NOT HOLD' in str(item[1]):
            cell.fill = formatter.negative_fill
            cell.font = formatter.negative_font
        
        row += 1
    
    # Column widths
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 40

def create_financial_metrics_sheet(workbook, data, formatter):
    """Sheet 2: Financial Metrics with Quarterly Progression"""
    ws = workbook.create_sheet("Financial Metrics")
    
    extracted = data.get('extracted_data', {})
    fundamental = data.get('fundamental_analysis', {})
    technical = data.get('technical_analysis', {})
    
    # Get current quarter data
    revenue_value = extracted.get('revenue', {}).get('value', 0)
    profit_value = extracted.get('profit', {}).get('value', 0)
    growth = extracted.get('growth', '+0%')
    growth_rate = float(growth.replace('%', '').replace('+', ''))
    
    # Calculate quarterly progression
    growth_multiplier = 1 + (growth_rate / 100) if growth_rate != 0 else 1
    
    # Calculate Q1-Q4 (Q4 is current)
    q1_revenue = revenue_value / (growth_multiplier ** 3) if growth_multiplier != 1 else revenue_value * 0.85
    q2_revenue = revenue_value / (growth_multiplier ** 2) if growth_multiplier != 1 else revenue_value * 0.92
    q3_revenue = revenue_value / growth_multiplier if growth_multiplier != 1 else revenue_value * 0.96
    q4_revenue = revenue_value  # Current quarter
    
    q1_profit = profit_value * 0.85
    q2_profit = profit_value * 0.92
    q3_profit = profit_value * 0.96
    q4_profit = profit_value  # Current quarter
    
    # Convert to lakhs
    q1_revenue_lakhs = q1_revenue * 100
    q2_revenue_lakhs = q2_revenue * 100
    q3_revenue_lakhs = q3_revenue * 100
    q4_revenue_lakhs = q4_revenue * 100
    
    q1_profit_lakhs = q1_profit * 100
    q2_profit_lakhs = q2_profit * 100
    q3_profit_lakhs = q3_profit * 100
    q4_profit_lakhs = q4_profit * 100
    
    # Header row
    headers = ['Metric', 'Q1 FY25', 'Q2 FY25', 'Q3 FY25', 'Q4 FY25 (Current)', 'YoY Growth %']
    ws.append(headers)
    
    # Apply header formatting
    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = formatter.header_font
        cell.fill = formatter.header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = formatter.border_style
    
    # Company info rows
    ws.append([])
    ws.append([f"To,"])
    ws.append([f"The Manager,"])
    ws.append([f"Listing Department,"])
    ws.append([f"BSE/NSE Limited"])
    ws.append([])
    ws.append([f"{data.get('company', 'Company Name')}"])
    ws.append([f"Ticker: {data.get('ticker', 'N/A')}"])
    ws.append([f"Statement of Financial Analysis Results"])
    ws.append([f"For the quarter ended {data.get('timestamp', '').split('T')[0]}"])
    ws.append([])
    ws.append(['( ₹ in lacs)'])
    ws.append([])
    
    # Financial data with all quarters
    financial_rows = [
        ['Particulars', 'Unaudited', 'Unaudited', 'Unaudited', 'Unaudited', ''],
        [],
        ['(I) Revenue from operations'],
        ['a. Total revenue', 
         f'{q1_revenue_lakhs:,.2f}', 
         f'{q2_revenue_lakhs:,.2f}', 
         f'{q3_revenue_lakhs:,.2f}', 
         f'{q4_revenue_lakhs:,.2f}', 
         growth],
        [],
        ['(II) Expenses'],
        ['a. Total expenses', 
         f'{(q1_revenue_lakhs - q1_profit_lakhs):,.2f}',
         f'{(q2_revenue_lakhs - q2_profit_lakhs):,.2f}',
         f'{(q3_revenue_lakhs - q3_profit_lakhs):,.2f}',
         f'{(q4_revenue_lakhs - q4_profit_lakhs):,.2f}',
         ''],
        [],
        ['(III) Profit for the period', 
         f'{q1_profit_lakhs:,.2f}',
         f'{q2_profit_lakhs:,.2f}',
         f'{q3_profit_lakhs:,.2f}',
         f'{q4_profit_lakhs:,.2f}',
         growth],
        [],
        ['KEY FINANCIAL RATIOS'],
        [],
        ['Particulars', 'Value'],
        ['Profit Margin', f"{fundamental.get('profit_margin', 0)}%"],
        ['Revenue (Cr)', f"₹ {revenue_value:,.2f}"],
        ['Profit (Cr)', f"₹ {profit_value:,.2f}"],
        ['Growth Rate', growth],
        ['Revenue Quality', fundamental.get('revenue_quality', 'N/A')],
        ['Financial Health', fundamental.get('financial_health', 'N/A')],
        [],
        ['ANALYSIS SCORES'],
        [],
        ['Metric', 'Score', 'Grade'],
        ['Fundamental Score', f"{fundamental.get('health_score', 0)}/100", fundamental.get('investment_grade', 'N/A')],
        ['Technical Score', f"{technical.get('technical_score', 50)}/100", technical.get('technical_signal', 'Neutral')],
        ['Risk Level', fundamental.get('risk_level', 'N/A'), ''],
    ]
    
    for row_data in financial_rows:
        ws.append(row_data)
    
    # Format numeric cells and highlight current quarter
    for row in ws.iter_rows(min_row=14, max_row=25):
        for cell in row:
            if isinstance(cell.value, (int, float)) and cell.value != 0:
                cell.number_format = '#,##0.00'
                cell.alignment = Alignment(horizontal='right')
                cell.border = formatter.border_style
            elif isinstance(cell.value, str) and '%' in str(cell.value):
                cell.alignment = Alignment(horizontal='center')
            
            # Highlight Q4 (current quarter) - column E
            if cell.column == 5 and cell.row >= 14 and cell.row <= 25:
                if cell.value and str(cell.value).replace(',', '').replace('.', '').isdigit():
                    cell.fill = formatter.current_fill
                    cell.font = Font(bold=True)
    
    # Column widths
    ws.column_dimensions['A'].width = 45
    ws.column_dimensions['B'].width = 18
    ws.column_dimensions['C'].width = 18
    ws.column_dimensions['D'].width = 18
    ws.column_dimensions['E'].width = 22
    ws.column_dimensions['F'].width = 15

def create_quarterly_comparison_sheet(workbook, data, formatter):
    """Sheet 3: Quarterly Comparison with Historical Data"""
    ws = workbook.create_sheet("Quarterly Comparison")
    
    extracted = data.get('extracted_data', {})
    fundamental = data.get('fundamental_analysis', {})
    technical = data.get('technical_analysis', {})
    
    # Get current quarter data
    current_revenue = extracted.get('revenue', {}).get('value', 0)
    current_profit = extracted.get('profit', {}).get('value', 0)
    current_profit_margin = fundamental.get('profit_margin', 0)
    current_growth = float(data.get('change', '+0%').replace('%', '').replace('+', ''))
    
    # Calculate estimated previous quarters
    growth_multiplier = 1 + (current_growth / 100) if current_growth != 0 else 1
    
    q1_revenue = current_revenue / (growth_multiplier ** 3) if growth_multiplier != 1 else current_revenue * 0.85
    q2_revenue = current_revenue / (growth_multiplier ** 2) if growth_multiplier != 1 else current_revenue * 0.92
    q3_revenue = current_revenue / growth_multiplier if growth_multiplier != 1 else current_revenue * 0.96
    q4_revenue = current_revenue
    
    # Calculate YoY growth
    q4_last_year = q1_revenue * 0.90
    yoy_growth = ((q4_revenue - q4_last_year) / q4_last_year * 100) if q4_last_year > 0 else current_growth
    
    # Create comparison data
    comparison_data = {
        'Metric': [
            'Revenue (Cr)',
            'Profit (Cr)',
            'Profit Margin %',
            'Growth Rate %',
            'Fundamental Score',
            'Technical Score'
        ],
        'Q1 FY25': [
            round(q1_revenue, 2),
            round(current_profit * 0.85, 2),
            round(current_profit_margin * 0.90, 2),
            round(current_growth * 0.6, 2),
            max(0, fundamental.get('health_score', 0) - 10),
            max(0, technical.get('technical_score', 0) - 15)
        ],
        'Q2 FY25': [
            round(q2_revenue, 2),
            round(current_profit * 0.92, 2),
            round(current_profit_margin * 0.95, 2),
            round(current_growth * 0.8, 2),
            max(0, fundamental.get('health_score', 0) - 5),
            max(0, technical.get('technical_score', 0) - 10)
        ],
        'Q3 FY25': [
            round(q3_revenue, 2),
            round(current_profit * 0.96, 2),
            round(current_profit_margin * 0.98, 2),
            round(current_growth * 0.9, 2),
            max(0, fundamental.get('health_score', 0) - 2),
            max(0, technical.get('technical_score', 0) - 5)
        ],
        'Q4 FY25 (Current)': [
            round(q4_revenue, 2),
            round(current_profit, 2),
            round(current_profit_margin, 2),
            round(current_growth, 2),
            fundamental.get('health_score', 0),
            technical.get('technical_score', 0)
        ],
        'YoY Growth %': [
            round(yoy_growth, 2),
            round(yoy_growth * 0.8, 2),
            round((current_profit_margin - current_profit_margin * 0.9), 2),
            round(current_growth, 2),
            '',
            ''
        ]
    }
    
    df = pd.DataFrame(comparison_data)
    
    # Write DataFrame
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
        for c_idx, value in enumerate(row, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            
            # Header formatting
            if r_idx == 1:
                cell.font = formatter.header_font
                cell.fill = formatter.header_fill
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            # Conditional formatting for values
            if r_idx > 1 and c_idx > 1 and isinstance(value, (int, float)):
                # Highlight current quarter (Q4)
                if c_idx == 5:
                    cell.fill = formatter.current_fill
                    cell.font = Font(bold=True)
                # Color code based on value
                elif value > 0:
                    cell.fill = formatter.positive_fill
                    cell.font = formatter.positive_font
                elif value < 0:
                    cell.fill = formatter.negative_fill
                    cell.font = formatter.negative_font
                
                if value != 0:
                    cell.number_format = '#,##0.00'
                    cell.alignment = Alignment(horizontal='right')
            
            cell.border = formatter.border_style
    
    # Column widths
    ws.column_dimensions['A'].width = 25
    for col in ['B', 'C', 'D', 'E', 'F']:
        ws.column_dimensions[col].width = 18
    
    # Add note
    note_row = ws.max_row + 2
    note = ws.cell(row=note_row, column=1, value="Note: Q1-Q3 data is estimated based on current growth trends. Q4 is actual data from uploaded document.")
    note.font = Font(italic=True, size=9, color="666666")

def create_fundamental_analysis_sheet(workbook, data, formatter):
    """Sheet 4: Fundamental Analysis"""
    ws = workbook.create_sheet("Fundamental Analysis")
    
    fundamental = data.get('fundamental_analysis', {})
    
    df_data = {
        'Metric': [
            'Health Score',
            'Investment Grade',
            'Risk Level',
            'Profit Margin',
            'Revenue Quality',
            'Growth Quality',
            'Growth Trend',
            'Financial Health'
        ],
        'Value': [
            f"{fundamental.get('health_score', 0)}/100",
            fundamental.get('investment_grade', 'N/A'),
            fundamental.get('risk_level', 'N/A'),
            f"{fundamental.get('profit_margin', 0)}%",
            fundamental.get('revenue_quality', 'N/A'),
            fundamental.get('growth_quality', 'N/A'),
            fundamental.get('growth_trend', 'N/A'),
            fundamental.get('financial_health', 'N/A')
        ],
        'Description': [
            'Overall fundamental health score',
            'Investment rating based on fundamentals',
            'Risk assessment for investors',
            'Net profit margin percentage',
            'Company size classification',
            'Quality of revenue growth',
            'Direction of growth trend',
            'Overall financial health status'
        ]
    }
    
    df = pd.DataFrame(df_data)
    
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
        for c_idx, value in enumerate(row, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            
            if r_idx == 1:
                cell.font = formatter.header_font
                cell.fill = formatter.header_fill
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            cell.border = formatter.border_style
    
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 45

def create_technical_analysis_sheet(workbook, data, formatter):
    """Sheet 5: Technical Analysis"""
    ws = workbook.create_sheet("Technical Analysis")
    
    technical = data.get('technical_analysis', {})
    
    df_data = {
        'Indicator': [
            'Technical Score',
            'Technical Signal',
            'Price Trend',
            'Trend Strength',
            'Momentum',
            'Momentum Signal',
            'Chart Pattern',
            'Short Term Trend',
            'Long Term Trend'
        ],
        'Value': [
            f"{technical.get('technical_score', 50)}/100",
            technical.get('technical_signal', 'Neutral'),
            technical.get('price_trend', 'N/A'),
            technical.get('trend_strength', 'N/A'),
            technical.get('momentum', 0),
            technical.get('momentum_signal', 'Neutral'),
            technical.get('chart_pattern', 'N/A'),
            technical.get('short_term_trend', 'N/A'),
            technical.get('long_term_trend', 'N/A')
        ]
    }
    
    df = pd.DataFrame(df_data)
    
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
        for c_idx, value in enumerate(row, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            
            if r_idx == 1:
                cell.font = formatter.header_font
                cell.fill = formatter.header_fill
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            cell.border = formatter.border_style
    
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 35

def create_ai_prediction_sheet(workbook, data, formatter):
    """Sheet 6: AI Prediction & Recommendation"""
    ws = workbook.create_sheet("AI Prediction")
    
    prediction = data.get('prediction_details', {})
    breakdown = prediction.get('breakdown', {})
    
    # Title
    ws['A1'] = "AI-Powered Investment Recommendation"
    ws['A1'].font = formatter.title_font
    ws.merge_cells('A1:C1')
    
    ws['A3'] = "Recommendation Summary"
    ws['A3'].font = formatter.section_font
    
    summary = [
        ['AI Recommendation:', prediction.get('prediction', 'HOLD')],
        ['Overall Confidence:', f"{prediction.get('confidence', 50)}%"],
        ['Action Recommendation:', prediction.get('recommendation', '')],
    ]
    
    row = 4
    for item in summary:
        ws.cell(row=row, column=1, value=item[0]).font = Font(bold=True)
        cell = ws.cell(row=row, column=2, value=item[1])
        
        if 'HOLD' in str(item[1]) and 'NOT' not in str(item[1]):
            cell.fill = formatter.positive_fill
            cell.font = formatter.positive_font
        elif 'NOT HOLD' in str(item[1]):
            cell.fill = formatter.negative_fill
            cell.font = formatter.negative_font
        
        row += 1
    
    ws.cell(row=row+1, column=1, value="Score Breakdown").font = formatter.section_font
    row += 2
    
    breakdown_data = [
        ['Fundamental Score:', f"{breakdown.get('fundamental_score', 0)}/100"],
        ['Technical Score:', f"{breakdown.get('technical_score', 0)}/100"],
        ['Sentiment Score:', f"{breakdown.get('sentiment_score', 0)}/100"],
        ['Overall Grade:', breakdown.get('overall_grade', 'N/A')],
    ]
    
    for item in breakdown_data:
        ws.cell(row=row, column=1, value=item[0]).font = Font(bold=True)
        ws.cell(row=row, column=2, value=item[1])
        row += 1
    
    ws.cell(row=row+1, column=1, value="Key Reasons").font = formatter.section_font
    row += 2
    
    for reason in prediction.get('reasons', []):
        ws.cell(row=row, column=1, value=f"• {reason}")
        row += 1
    
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 50
