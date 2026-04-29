import pandas as pd
import numpy as np
import yfinance as yf
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
import joblib
import sys
import os
from pathlib import Path

# Add parent directory to path
backend_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.ml.lstm_model import LSTMStockPredictor
from app.services.ml.feature_engineering import FeatureEngineer
from datetime import datetime, timedelta

def fetch_training_data(symbols: list, start_date: str, end_date: str):
    """Fetch historical stock data"""
    print(f"📥 Fetching data for {len(symbols)} stocks...")
    all_data = []
    
    for symbol in symbols:
        try:
            print(f"   Downloading {symbol}...")
            df = yf.download(symbol, start=start_date, end=end_date, progress=False)
            df['symbol'] = symbol
            df.reset_index(inplace=True)
            df.columns = [col.lower() if isinstance(col, str) else col for col in df.columns]
            all_data.append(df)
        except Exception as e:
            print(f"   ⚠️ Error fetching {symbol}: {e}")
    
    return pd.concat(all_data, ignore_index=True) if all_data else None

def train_all_models():
    """Main training function"""
    
    print("=" * 60)
    print("🤖 TRAINING ML MODELS FOR SENSESTOCKS")
    print("=" * 60)
    
    # Create directories
    os.makedirs('app/ml_models', exist_ok=True)
    os.makedirs('training_data', exist_ok=True)
    
    # 1. Fetch training data
    print("\n[1/6] Fetching training data from Yahoo Finance...")
    indian_stocks = [
        'RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 
        'ICICIBANK.NS', 'HINDUNILVR.NS', 'ITC.NS', 'SBIN.NS'
    ]
    
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=3*365)).strftime('%Y-%m-%d')
    
    df = fetch_training_data(indian_stocks, start_date, end_date)
    
    if df is None or len(df) < 100:
        print("❌ ERROR: Not enough training data")
        return False
    
    print(f"   ✓ Fetched {len(df)} records")
    
    # 2. Feature engineering
    print("\n[2/6] Creating features...")
    engineer = FeatureEngineer()
    
    df_processed = pd.DataFrame()
    for symbol in df['symbol'].unique():
        symbol_df = df[df['symbol'] == symbol].copy()
        symbol_df_features = engineer.create_features(symbol_df)
        df_processed = pd.concat([df_processed, symbol_df_features])
    
    df_processed = df_processed.dropna()
    print(f"   ✓ Created {df_processed.shape[1]} features")
    
    # 3. Prepare datasets
    print("\n[3/6] Preparing train/test splits...")
    
    # For LSTM (sequences)
    lstm_data = df_processed['close'].values.reshape(-1, 1)
    X_lstm, y_lstm = engineer.create_sequences(lstm_data, seq_length=60)
    
    # For traditional ML
    feature_cols = [col for col in df_processed.columns if col not in ['close', 'symbol', 'date']]
    X_traditional = df_processed[feature_cols].values
    y_traditional = df_processed['close'].values[60:]  # Match LSTM length
    
    # Normalize
    X_traditional_scaled = engineer.normalize_features(pd.DataFrame(X_traditional), fit=True)
    
    # Split (80-20)
    split_idx = int(0.8 * len(X_lstm))
    X_lstm_train, X_lstm_test = X_lstm[:split_idx], X_lstm[split_idx:]
    y_lstm_train, y_lstm_test = y_lstm[:split_idx], y_lstm[split_idx:]
    
    X_trad_train, X_trad_test = X_traditional_scaled[:split_idx], X_traditional_scaled[split_idx:]
    y_trad_train, y_trad_test = y_traditional[:split_idx], y_traditional[split_idx:]
    
    print(f"   ✓ Training samples: {len(X_lstm_train)}")
    
    # 4. Train LSTM
    print("\n[4/6] Training LSTM model...")
    print("   This may take 5-10 minutes...")
    lstm_model = LSTMStockPredictor(seq_length=60, n_features=1)
    lstm_model.build_model()
    
    history = lstm_model.train(
        X_lstm_train, y_lstm_train,
        X_lstm_test, y_lstm_test,
        epochs=50,
        batch_size=32
    )
    
    lstm_model.save_model('app/ml_models/lstm_model.h5')
    print("   ✓ LSTM model saved")
    
    # 5. Train Random Forest
    print("\n[5/6] Training Random Forest...")
    rf_model = RandomForestRegressor(
        n_estimators=100,
        max_depth=20,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    )
    
    rf_model.fit(X_trad_train, y_trad_train)
    rf_score = rf_model.score(X_trad_test, y_trad_test)
    print(f"   ✓ Random Forest R² Score: {rf_score:.4f}")
    
    # 6. Train SVM
    print("\n[6/6] Training SVM...")
    svm_model = SVR(kernel='rbf', C=100, epsilon=0.1)
    svm_model.fit(X_trad_train, y_trad_train)
    svm_score = svm_model.score(X_trad_test, y_trad_test)
    print(f"   ✓ SVM R² Score: {svm_score:.4f}")
    
    # Save all models
    joblib.dump(rf_model, 'app/ml_models/random_forest.pkl')
    joblib.dump(svm_model, 'app/ml_models/svm_model.pkl')
    engineer.save_scaler('app/ml_models/scaler.pkl')
    
    print("\n" + "=" * 60)
    print("✅ ALL MODELS TRAINED AND SAVED SUCCESSFULLY!")
    print("=" * 60)
    print("\n📁 Models saved in: app/ml_models/")
    print("   - lstm_model.h5")
    print("   - random_forest.pkl")
    print("   - svm_model.pkl")
    print("   - scaler.pkl")
    print("\n🔄 Restart your backend server to load the new models.")
    
    return True

if __name__ == "__main__":
    try:
        success = train_all_models()
        if not success:
            print("\n❌ Training failed!")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Training interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
