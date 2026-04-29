import { useState } from "react";
import { Button } from "@/components/ui/button";
import { BarChart3, FileText, TrendingUp, Brain } from "lucide-react";
import { useToast } from "@/components/ui/use-toast";
import { DropdownMenu, DropdownMenuTrigger, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator } from "@/components/ui/dropdown-menu";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { SignInDialog, SignUpDialog } from "@/components/AuthDialog";

const Header = () => {
  const [signedIn, setSignedIn] = useState(false);
  const [signInOpen, setSignInOpen] = useState(false);
  const [signUpOpen, setSignUpOpen] = useState(false);
  const { toast } = useToast();
  return (
    <header className="border-b border-border bg-card/50 backdrop-blur-sm sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4">
        <nav className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-gradient-to-br from-primary to-accent rounded-lg flex items-center justify-center">
              <BarChart3 className="w-5 h-5 text-primary-foreground" />
            </div>
            <span className="text-xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              SenseStocks
            </span>
          </div>
          
          <div className="hidden md:flex items-center space-x-6">
            <a href="#upload" className="text-muted-foreground hover:text-foreground transition-colors">
              Upload
            </a>
            <a href="#dashboard" className="text-muted-foreground hover:text-foreground transition-colors">
              Dashboard
            </a>
            <a href="#analytics" className="text-muted-foreground hover:text-foreground transition-colors">
              Analytics
            </a>
            <a href="#predictions" className="text-muted-foreground hover:text-foreground transition-colors">
              Predictions
            </a>
          </div>
          
          <div className="flex items-center space-x-2">
            {!signedIn ? (
              <>
                <Button variant="ghost" type="button" onClick={() => setSignInOpen(true)} aria-label="Open login dialog">
                  Log in
                </Button>
                <Button variant="outline" type="button" onClick={() => setSignUpOpen(true)} aria-label="Open sign up dialog">
                  Sign up
                </Button>
                <Button
                  variant="default"
                  type="button"
                  onClick={() => {
                    const el = document.getElementById('upload');
                    if (el) {
                      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
                    } else {
                      window.location.hash = '#upload';
                    }
                  }}
                  aria-label="Get started by uploading documents"
                  className="bg-gradient-to-r from-primary to-accent hover:opacity-90 transition-opacity"
                >
                  Get Started
                </Button>
              </>
            ) : (
              <DropdownMenu>
                <DropdownMenuTrigger className="focus:outline-none" asChild>
                  <Button variant="ghost" className="p-0">
                    <Avatar className="h-8 w-8">
                      <AvatarFallback>FA</AvatarFallback>
                    </Avatar>
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end">
                  <DropdownMenuLabel>Signed in</DropdownMenuLabel>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem onClick={() => { setSignedIn(false); toast({ title: 'Logged out' }); }}>
                    Log out
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            )}
          </div>
        </nav>
        <SignInDialog
          open={signInOpen}
          onOpenChange={setSignInOpen}
          onSuccess={() => {
            setSignedIn(true);
            setSignInOpen(false);
            toast({ title: "Welcome back!" });
          }}
        />
        <SignUpDialog
          open={signUpOpen}
          onOpenChange={setSignUpOpen}
          onSuccess={() => {
            setSignedIn(true);
            setSignUpOpen(false);
            toast({ title: "Account created" });
          }}
        />
      </div>
    </header>
  );
};

export default Header;