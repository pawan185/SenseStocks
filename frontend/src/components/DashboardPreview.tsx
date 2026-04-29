import { useEffect, useState } from 'react';
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { TrendingUp, TrendingDown, DollarSign, BarChart3, AlertTriangle, Activity } from "lucide-react";
import { getDashboardMetrics, getCompanyAnalysis, type DashboardMetrics, type CompanyAnalysisResponse } from '@/services/api';

const DashboardPreview = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [analysis, setAnalysis] = useState<CompanyAnalysisResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchDashboardData();
    
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchDashboardData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [metricsData, analysisData] = await Promise.all([
        getDashboardMetrics(),
        getCompanyAnalysis(),
      ]);
      
      setMetrics(metricsData);
      setAnalysis(analysisData);
      setError(null);
      setLoading(false);
    } catch (err: any) {
      console.error('Dashboard error:', err);
      // Fallback to sample data on error
      setError('Using sample data');
      setLoading(false);
    }
  };

  // Fallback sample data (used if API fails)
  const sampleData = {
    companies: [
      {
        company: "Apple Inc.",
        ticker: "AAPL",
        revenue: "$394.3B",
        change: "+5.2%",
        sentiment: "Bullish",
        ai_prediction: "HOLD",
        confidence: 85
      },
      {
        company: "Microsoft Corp.",
        ticker: "MSFT", 
        revenue: "$211.9B",
        change: "+3.8%",
        sentiment: "Bullish",
        ai_prediction: "HOLD",
        confidence: 92
      },
      {
        company: "Tesla Inc.",
        ticker: "TSLA",
        revenue: "$96.8B",
        change: "-2.1%",
        sentiment: "Bearish",
        ai_prediction: "NOT HOLD",
        confidence: 78
      }
    ]
  };

  // Use real data if available, otherwise use sample data
  const displayMetrics = metrics || {
    positive_sentiment: 73,
    sentiment_change: 12.5,
    documents_processed: 1247,
    prediction_accuracy: 89,
    accuracy_status: "High"
  };

  const displayCompanies = analysis?.companies.length ? analysis.companies : sampleData.companies;

  if (loading) {
    return (
      <section id="dashboard" className="py-20">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-center py-12">
            <Activity className="w-12 h-12 animate-spin" />
          </div>
        </div>
      </section>
    );
  }

  return (
    <section id="dashboard" className="py-20">
      <div className="container mx-auto px-4">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Real-Time Financial Dashboard
            </h2>
            <p className="text-xl text-muted-foreground">
              Get instant insights with our AI-powered analytics
            </p>
          </div>
          
          {/* Key Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <Card className="p-6 bg-gradient-to-br from-card to-success/10 border-success/20">
              <div className="flex items-center justify-between mb-4">
                <div className="w-12 h-12 bg-success/20 rounded-lg flex items-center justify-center">
                  <TrendingUp className="w-6 h-6 text-success" />
                </div>
                <Badge variant="secondary" className="text-success bg-success/10">
                  +{displayMetrics.sentiment_change}%
                </Badge>
              </div>
              <h3 className="text-2xl font-bold text-success">{displayMetrics.positive_sentiment}%</h3>
              <p className="text-muted-foreground">Positive Sentiment</p>
            </Card>
            
            <Card className="p-6 bg-gradient-to-br from-card to-primary/10 border-primary/20">
              <div className="flex items-center justify-between mb-4">
                <div className="w-12 h-12 bg-primary/20 rounded-lg flex items-center justify-center">
                  <BarChart3 className="w-6 h-6 text-primary" />
                </div>
                <Badge variant="secondary" className="text-primary bg-primary/10">Active</Badge>
              </div>
              <h3 className="text-2xl font-bold">{displayMetrics.documents_processed.toLocaleString()}</h3>
              <p className="text-muted-foreground">Documents Processed</p>
            </Card>
            
            <Card className="p-6 bg-gradient-to-br from-card to-accent/10 border-accent/20">
              <div className="flex items-center justify-between mb-4">
                <div className="w-12 h-12 bg-accent/20 rounded-lg flex items-center justify-center">
                  <DollarSign className="w-6 h-6 text-accent" />
                </div>
                <Badge variant="secondary" className="text-accent bg-accent/10">
                  {displayMetrics.accuracy_status}
                </Badge>
              </div>
              <h3 className="text-2xl font-bold">{displayMetrics.prediction_accuracy}%</h3>
              <p className="text-muted-foreground">Prediction Accuracy</p>
            </Card>
          </div>
          
          {/* Company Analysis Table */}
          <Card className="p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold">Company Analysis</h3>
              <Badge variant="outline" className={analysis?.live_data ? 'animate-pulse' : ''}>
                {analysis?.live_data && <span className="w-2 h-2 bg-red-500 rounded-full mr-2 inline-block" />}
                {error ? 'Sample Data' : 'Live Data'}
              </Badge>
            </div>
            
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-3 px-4 font-medium text-muted-foreground">Company</th>
                    <th className="text-left py-3 px-4 font-medium text-muted-foreground">Revenue</th>
                    <th className="text-left py-3 px-4 font-medium text-muted-foreground">Change</th>
                    <th className="text-left py-3 px-4 font-medium text-muted-foreground">Sentiment</th>
                    <th className="text-left py-3 px-4 font-medium text-muted-foreground">AI Prediction</th>
                    <th className="text-left py-3 px-4 font-medium text-muted-foreground">Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {displayCompanies.map((company, index) => (
                    <tr key={index} className="border-b border-border/50 hover:bg-muted/30 transition-colors">
                      <td className="py-4 px-4">
                        <div>
                          <p className="font-medium">{company.company}</p>
                          <p className="text-sm text-muted-foreground">{company.ticker}</p>
                        </div>
                      </td>
                      <td className="py-4 px-4 font-medium">{company.revenue}</td>
                      <td className="py-4 px-4">
                        <div className={`flex items-center space-x-1 ${company.change.startsWith('+') ? 'text-financial-positive' : 'text-financial-negative'}`}>
                          {company.change.startsWith('+') ? 
                            <TrendingUp className="w-4 h-4" /> : 
                            <TrendingDown className="w-4 h-4" />
                          }
                          <span className="font-medium">{company.change}</span>
                        </div>
                      </td>
                      <td className="py-4 px-4">
                        <Badge 
                          variant={company.sentiment === 'Bullish' ? 'default' : 'destructive'}
                          className={company.sentiment === 'Bullish' ? 'bg-success/20 text-success border-success/30' : ''}
                        >
                          {company.sentiment}
                        </Badge>
                      </td>
                      <td className="py-4 px-4">
                        <div className="flex items-center space-x-2">
                          {company.ai_prediction === 'NOT HOLD' && <AlertTriangle className="w-4 h-4 text-destructive" />}
                          <Badge 
                            variant={company.ai_prediction === 'HOLD' ? 'default' : company.ai_prediction === 'BUY' ? 'default' : 'destructive'}
                            className={
                              company.ai_prediction === 'HOLD' ? 'bg-primary/20 text-primary border-primary/30' : 
                              company.ai_prediction === 'BUY' ? 'bg-success/20 text-success border-success/30' : ''
                            }
                          >
                            {company.ai_prediction}
                          </Badge>
                        </div>
                      </td>
                      <td className="py-4 px-4">
                        <div className="flex items-center space-x-2">
                          <div className="w-16 bg-border rounded-full h-2">
                            <div 
                              className={`h-2 rounded-full ${company.confidence >= 80 ? 'bg-success' : 'bg-accent'}`}
                              style={{ width: `${company.confidence}%` }}
                            />
                          </div>
                          <span className="text-sm font-medium">{company.confidence}%</span>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </div>
      </div>
    </section>
  );
};

export default DashboardPreview;
