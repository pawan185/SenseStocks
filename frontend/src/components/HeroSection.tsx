import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ArrowRight, FileText, Brain, TrendingUp, Zap } from "lucide-react";
import heroImage from "@/assets/hero-bg.jpg";

const HeroSection = () => {
  return (
    <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
      {/* Background Image */}
      <div 
        className="absolute inset-0 bg-cover bg-center bg-no-repeat opacity-20"
        style={{ backgroundImage: `url(${heroImage})` }}
      />
      
      {/* Gradient Overlay */}
      <div className="absolute inset-0 bg-gradient-to-br from-background via-background/90 to-background/50" />
      
      <div className="container mx-auto px-4 py-20 relative z-10">
        <div className="max-w-4xl mx-auto text-center">
          <div className="mb-6 inline-flex items-center space-x-2 bg-primary/10 border border-primary/20 rounded-full px-4 py-2">
            <Zap className="w-4 h-4 text-primary" />
            <span className="text-sm font-medium text-primary">SenseStocks - Structured ,Analytics and Prediction</span>
          </div>
          
          <h1 className="text-5xl md:text-7xl font-bold mb-6 bg-gradient-to-r from-foreground via-primary to-accent bg-clip-text text-transparent leading-tight">
            Transform Unstructured Data into Structured Data
            <br />
            for Stock Analysis and Prediction
          </h1>
          
          <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto leading-relaxed">
            Extract insights from quarterly reports, analyze sentiment from news articles, 
            and get AI-powered stock predictions with our advanced SenseStocks platform.
          </p>
          
          {/* <div className="flex flex-col sm:flex-row gap-4 justify-center mb-12">
            <Button size="lg" className="bg-gradient-to-r from-primary to-accent hover:opacity-90 transition-opacity">
              Start Analyzing
              <ArrowRight className="ml-2 w-4 h-4" />
            </Button>
            <Button size="lg" variant="outline" className="border-primary/30 hover:bg-primary/10">
              Watch Demo
            </Button>
          </div> */}
          
          {/* Feature Cards */}
          <div className="grid md:grid-cols-3 gap-6 mt-16">
            <Card className="p-6 bg-gradient-to-br from-card to-card/50 border-primary/20 hover:border-primary/40 transition-colors">
              <div className="w-12 h-12 bg-primary/20 rounded-lg flex items-center justify-center mb-4 mx-auto">
                <FileText className="w-6 h-6 text-primary" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Multi-Format Processing</h3>
              <p className="text-muted-foreground text-sm">
                Process PDFs, HTML, scanned images with OCR and multilingual support
              </p>
            </Card>
            
            <Card className="p-6 bg-gradient-to-br from-card to-card/50 border-accent/20 hover:border-accent/40 transition-colors">
              <div className="w-12 h-12 bg-accent/20 rounded-lg flex items-center justify-center mb-4 mx-auto">
                <Brain className="w-6 h-6 text-accent" />
              </div>
              <h3 className="text-lg font-semibold mb-2">AI Sentiment Analysis</h3>
              <p className="text-muted-foreground text-sm">
                Advanced NLP models analyze market sentiment and extract key insights
              </p>
            </Card>
            
            <Card className="p-6 bg-gradient-to-br from-card to-card/50 border-success/20 hover:border-success/40 transition-colors">
              <div className="w-12 h-12 bg-success/20 rounded-lg flex items-center justify-center mb-4 mx-auto">
                <TrendingUp className="w-6 h-6 text-success" />
              </div>
              <h3 className="text-lg font-semibold mb-2">Stock Predictions</h3>
              <p className="text-muted-foreground text-sm">
                ML-powered predictions with actionable HOLD/NOT HOLD recommendations
              </p>
            </Card>
          </div>
        </div>
      </div>
    </section>
  );
};

export default HeroSection;