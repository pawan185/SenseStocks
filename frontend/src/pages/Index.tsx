import Header from "@/components/Header";
import HeroSection from "@/components/HeroSection";
import UploadSection from "@/components/UploadSection";
import DashboardPreview from "@/components/DashboardPreview";
import Footer from "@/components/Footer";

const Index = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-background to-card/30">
      <Header />
      <HeroSection />
      <UploadSection />
      <DashboardPreview />
      <Footer />
    </div>
  );
};

export default Index;