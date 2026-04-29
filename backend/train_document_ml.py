import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os

def generate_training_data():
    """Generate synthetic training data based on document features"""
    
    print("📊 Generating training data from document patterns...")
    
    # Generate 1000 sample companies with extracted features
    np.random.seed(42)
    n_samples = 1000
    
    data = []
    for i in range(n_samples):
        # Simulate extracted features from documents
        fundamental_score = np.random.uniform(20, 100)
        technical_score = np.random.uniform(20, 100)
        sentiment_score = np.random.uniform(0, 100)
        growth_rate = np.random.uniform(-20, 40)
        revenue_millions = np.random.uniform(100, 10000)
        
        # Calculate target (HOLD = 1, NOT HOLD = 0)
        # Based on weighted scores (similar to rule-based)
        combined_score = (
            fundamental_score * 0.4 + 
            technical_score * 0.3 + 
            sentiment_score * 0.2 +
            (growth_rate + 20) * 0.5  # Normalize growth
        )
        
        # Add some noise
        combined_score += np.random.normal(0, 5)
        
        # Decision threshold
        target = 1 if combined_score >= 55 else 0
        
        data.append({
            'fundamental_score': fundamental_score,
            'technical_score': technical_score,
            'sentiment_score': sentiment_score,
            'growth_rate': growth_rate,
            'revenue': revenue_millions,
            'target': target
        })
    
    df = pd.DataFrame(data)
    print(f"   ✓ Generated {len(df)} training samples")
    return df

def train_document_ml():
    """Train ML models on document features"""
    
    print("=" * 60)
    print("🤖 TRAINING DOCUMENT-BASED ML MODELS")
    print("=" * 60)
    
    # Create directory
    os.makedirs('app/ml_models', exist_ok=True)
    
    # 1. Generate training data
    print("\n[1/4] Generating training data...")
    df = generate_training_data()
    
    # 2. Prepare features
    print("\n[2/4] Preparing features...")
    feature_columns = ['fundamental_score', 'technical_score', 
                       'sentiment_score', 'growth_rate', 'revenue']
    
    X = df[feature_columns].values
    y = df['target'].values
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    print(f"   ✓ Training samples: {len(X_train)}")
    print(f"   ✓ Test samples: {len(X_test)}")
    
    # 3. Train Random Forest
    print("\n[3/4] Training Random Forest...")
    rf_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42
    )
    rf_model.fit(X_train_scaled, y_train)
    
    rf_accuracy = rf_model.score(X_test_scaled, y_test)
    print(f"   ✓ Accuracy: {rf_accuracy:.2%}")
    
    # 4. Train Gradient Boosting
    print("\n[4/4] Training Gradient Boosting...")
    gb_model = GradientBoostingClassifier(
        n_estimators=100,
        max_depth=5,
        random_state=42
    )
    gb_model.fit(X_train_scaled, y_train)
    
    gb_accuracy = gb_model.score(X_test_scaled, y_test)
    print(f"   ✓ Accuracy: {gb_accuracy:.2%}")
    
    # 5. Save models
    print("\n[5/5] Saving models...")
    joblib.dump(rf_model, 'app/ml_models/document_rf.pkl')
    joblib.dump(gb_model, 'app/ml_models/document_gb.pkl')
    joblib.dump(scaler, 'app/ml_models/document_scaler.pkl')
    
    # Save feature names
    joblib.dump(feature_columns, 'app/ml_models/feature_names.pkl')
    
    print("\n" + "=" * 60)
    print("✅ DOCUMENT ML MODELS TRAINED SUCCESSFULLY!")
    print("=" * 60)
    print(f"\n📈 Model Performance:")
    print(f"   Random Forest: {rf_accuracy:.1%} accuracy")
    print(f"   Gradient Boost: {gb_accuracy:.1%} accuracy")
    print("\n📁 Models saved in: app/ml_models/")
    print("   - document_rf.pkl")
    print("   - document_gb.pkl")
    print("   - document_scaler.pkl")
    print("   - feature_names.pkl")
    print("\n🔄 Next: Restart your backend server!")
    print("   uvicorn app.main:app --reload")
    
if __name__ == "__main__":
    train_document_ml()
