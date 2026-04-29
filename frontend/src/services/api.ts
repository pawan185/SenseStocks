import axios, { AxiosProgressEvent } from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface UploadResponse {
  job_id: string;
  filename: string;
  status: string;
  message: string;
}

export interface DashboardMetrics {
  positive_sentiment: number;
  sentiment_change: number;
  documents_processed: number;
  prediction_accuracy: number;
  accuracy_status: string;
}

export interface CompanyData {
  company: string;
  ticker: string;
  revenue: string;
  change: string;
  sentiment: string;
  ai_prediction: string;
  confidence: number;
}

export interface CompanyAnalysisResponse {
  live_data: boolean;
  companies: CompanyData[];
}

export interface SentimentTrend {
  labels: string[];
  positive: number[];
  negative: number[];
  neutral: number[];
}

// Upload API
export const uploadDocument = async (
  file: File,
  onUploadProgress?: (percentCompleted: number) => void
): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await api.post<UploadResponse>('/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent: AxiosProgressEvent) => {
        if (progressEvent.total) {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          if (onUploadProgress) {
            onUploadProgress(percentCompleted);
          }
        }
      },
    });
    return response.data;
  } catch (error: any) {
    throw error.response?.data || error.message;
  }
};

// Dashboard APIs
export const getDashboardMetrics = async (): Promise<DashboardMetrics> => {
  try {
    const response = await api.get<DashboardMetrics>('/dashboard/metrics');
    return response.data;
  } catch (error: any) {
    throw error.response?.data || error.message;
  }
};

export const getCompanyAnalysis = async (): Promise<CompanyAnalysisResponse> => {
  try {
    const response = await api.get<CompanyAnalysisResponse>('/dashboard/company-analysis');
    return response.data;
  } catch (error: any) {
    throw error.response?.data || error.message;
  }
};

export const getSentimentTrend = async (): Promise<SentimentTrend> => {
  try {
    const response = await api.get<SentimentTrend>('/dashboard/sentiment-trend');
    return response.data;
  } catch (error: any) {
    throw error.response?.data || error.message;
  }
};

// Export/Download API - NEW
export const downloadStructuredData = async (
  jobId: string,
  format: 'json' | 'csv' | 'excel'
): Promise<any> => {
  try {
    const response = await api.get(`/export/${jobId}/${format}`, {
      responseType: format === 'excel' ? 'blob' : 'json'
    });
    return response.data;
  } catch (error: any) {
    throw error.response?.data || error.message;
  }
};

// Health check
export const checkHealth = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error: any) {
    throw error.response?.data || error.message;
  }
};

export default api;
// Existing code...

// ADD: ML Prediction types
export interface MLPrediction {
  company_symbol: string;
  current_price: number;
  predicted_price: number;
  price_change_pct: number;
  confidence_score: number;
  confidence_breakdown: {
    lstm_confidence: number;
    rf_confidence: number;
    svm_confidence: number;
    overall_confidence: number;
    model_agreement: number;
  };
  individual_predictions: {
    lstm: number;
    random_forest: number;
    svm: number;
  };
  risk_level: string;
  recommendation: string;
  prediction_date: string;
}

// ADD: Get ML prediction
export const getMLPrediction = async (
  companySymbol: string,
  historicalData: any,
  fundamentalScores: any,
  technicalIndicators: any,
  sentimentScore: number
): Promise<MLPrediction> => {
  const response = await fetch(`${API_BASE_URL}/ml/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      company_symbol: companySymbol,
      historical_data: historicalData,
      fundamental_scores: fundamentalScores,
      technical_indicators: technicalIndicators,
      sentiment_score: sentimentScore,
    }),
  });
  
  if (!response.ok) throw new Error('ML Prediction failed');
  const result = await response.json();
  return result.data;
};

// ADD: Check model status
export const checkModelStatus = async () => {
  const response = await fetch(`${API_BASE_URL}/ml/model-status`);
  return response.json();
};
