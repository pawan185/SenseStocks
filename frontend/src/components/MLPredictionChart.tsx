import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { MLPrediction } from "@/services/api";

interface Props {
  prediction: MLPrediction | null;
}

export default function MLPredictionChart({ prediction }: Props) {
  if (!prediction) return null;

  const getRiskColor = (risk: string) => {
    switch (risk.toLowerCase()) {
      case 'low': return 'bg-green-500';
      case 'medium': return 'bg-yellow-500';
      case 'high': return 'bg-red-500';
      default: return 'bg-gray-500';
    }
  };

  const getRecommendationColor = (rec: string) => {
    if (rec.includes('Buy')) return 'bg-green-600';
    if (rec.includes('Sell')) return 'bg-red-600';
    return 'bg-blue-600';
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle>ML-Based Price Prediction</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {/* Main Prediction */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-500">Current Price</p>
              <p className="text-2xl font-bold">₹{prediction.current_price.toFixed(2)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Predicted Price (30 days)</p>
              <p className="text-2xl font-bold text-blue-600">
                ₹{prediction.predicted_price.toFixed(2)}
              </p>
              <p className={`text-sm ${prediction.price_change_pct > 0 ? 'text-green-600' : 'text-red-600'}`}>
                {prediction.price_change_pct > 0 ? '+' : ''}
                {prediction.price_change_pct.toFixed(2)}%
              </p>
            </div>
          </div>

          {/* Confidence & Recommendation */}
          <div className="flex gap-2">
            <Badge className={getRiskColor(prediction.risk_level)}>
              Risk: {prediction.risk_level}
            </Badge>
            <Badge className={getRecommendationColor(prediction.recommendation)}>
              {prediction.recommendation}
            </Badge>
            <Badge variant="outline">
              Confidence: {(prediction.confidence_score * 100).toFixed(1)}%
            </Badge>
          </div>

          {/* Individual Model Predictions */}
          <div>
            <p className="text-sm font-semibold mb-2">Model Predictions</p>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-sm">LSTM:</span>
                <span className="text-sm font-medium">
                  ₹{prediction.individual_predictions.lstm.toFixed(2)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm">Random Forest:</span>
                <span className="text-sm font-medium">
                  ₹{prediction.individual_predictions.random_forest.toFixed(2)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm">SVM:</span>
                <span className="text-sm font-medium">
                  ₹{prediction.individual_predictions.svm.toFixed(2)}
                </span>
              </div>
            </div>
          </div>

          {/* Confidence Breakdown */}
          <div>
            <p className="text-sm font-semibold mb-2">Confidence Breakdown</p>
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <div className="w-24 text-sm">Model Agreement</div>
                <div className="flex-1 bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-blue-600 h-2 rounded-full" 
                    style={{ width: `${prediction.confidence_breakdown.model_agreement * 100}%` }}
                  />
                </div>
                <div className="w-12 text-sm text-right">
                  {(prediction.confidence_breakdown.model_agreement * 100).toFixed(0)}%
                </div>
              </div>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
