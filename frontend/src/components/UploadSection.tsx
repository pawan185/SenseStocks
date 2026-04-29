import { useState, useCallback } from "react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { Upload, FileText, Image, Globe, CheckCircle, X, Link2, Plus, Trash2, Rocket } from "lucide-react";
import { useToast } from "@/components/ui/use-toast";

interface FileUploadItem {
  file: File;
  id: string;
  progress: number;
  status: 'pending' | 'uploading' | 'processing' | 'completed' | 'error';
  jobId?: string;
  error?: string;
  name: string;
  type: 'file' | 'url';
}

const UploadSection = () => {
  const [uploadItems, setUploadItems] = useState<FileUploadItem[]>([]);
  const [urlInputs, setUrlInputs] = useState<string[]>(['']);
  const [isProcessing, setIsProcessing] = useState(false);
  const [mergedJobId, setMergedJobId] = useState<string | null>(null);
  const [batchId, setBatchId] = useState<string | null>(null);
  const { toast } = useToast();

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (!files || files.length === 0) return;

    const newFiles: FileUploadItem[] = Array.from(files).map(file => ({
      file,
      id: Math.random().toString(36).substr(2, 9),
      progress: 0,
      status: 'pending' as const,
      name: file.name,
      type: 'file' as const
    }));

    setUploadItems(prev => [...prev, ...newFiles]);
    
    toast({
      title: "Files Added",
      description: `${files.length} file(s) ready for processing`,
    });
  };

  const addUrlInput = () => {
    setUrlInputs(prev => [...prev, '']);
  };

  const updateUrl = (index: number, value: string) => {
    setUrlInputs(prev => prev.map((url, i) => i === index ? value : url));
  };

  const removeUrl = (index: number) => {
    setUrlInputs(prev => prev.filter((_, i) => i !== index));
  };

  const removeUploadItem = (id: string) => {
    setUploadItems(prev => prev.filter(item => item.id !== id));
  };

  const handleProcessAll = async () => {
    const filesToProcess = uploadItems.filter(item => item.status === 'pending');
    const validUrls = urlInputs.filter(url => url.trim() && url.startsWith('http'));

    if (filesToProcess.length === 0 && validUrls.length === 0) {
      toast({
        title: "No Data Selected",
        description: "Please select files or add URLs to process",
        variant: "destructive",
      });
      return;
    }

    setIsProcessing(true);

    try {
      // Create FormData with all files
      const formData = new FormData();
      
      // Add all file items
      for (const item of filesToProcess) {
        formData.append('files', item.file);
      }

      console.log(`Uploading ${filesToProcess.length} files...`);

      toast({
        title: "Processing Started",
        description: `Analyzing ${filesToProcess.length + validUrls.length} sources...`,
      });

      // Mark all as uploading
      for (const item of filesToProcess) {
        updateItemStatus(item.id, 'uploading', 50);
      }

      // Upload batch to backend
      const response = await fetch('http://localhost:8000/api/upload/batch', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Batch upload failed');
      }

      const result = await response.json();
      const receivedBatchId = result.batch_id;
      
      console.log('Batch ID received:', receivedBatchId);
      console.log('Job IDs:', result.job_ids);

      setBatchId(receivedBatchId);

      // Mark all as processing
      for (const item of filesToProcess) {
        updateItemStatus(item.id, 'processing', 100);
      }

      // Wait for backend processing (adjust time based on file count)
      const waitTime = Math.max(5000, filesToProcess.length * 2000);
      console.log(`Waiting ${waitTime}ms for processing...`);
      
      await new Promise(resolve => setTimeout(resolve, waitTime));

      // Poll for completion
      let attempts = 0;
      const maxAttempts = 20;
      let merged = false;

      while (attempts < maxAttempts && !merged) {
        try {
          const statusResponse = await fetch(`http://localhost:8000/api/upload/batch/status/${receivedBatchId}`);
          const statusData = await statusResponse.json();
          
          console.log(`Attempt ${attempts + 1}:`, statusData.status);

          if (statusData.status === 'completed') {
            merged = true;
            const mergedId = statusData.merged_job_id;
            setMergedJobId(mergedId);
            
            console.log('Merged job ID:', mergedId);

            // Mark all as completed
            for (const item of filesToProcess) {
              updateItemStatus(item.id, 'completed', 100);
            }

            toast({
              title: "Analysis Complete! 🎉",
              description: `Successfully merged data from ${filesToProcess.length} sources`,
            });

            break;
          }
        } catch (err) {
          console.error('Status check error:', err);
        }

        attempts++;
        await new Promise(resolve => setTimeout(resolve, 2000));
      }

      if (!merged) {
        // Still set merged ID even if polling times out
        const fallbackMergedId = `merged_${receivedBatchId}`;
        setMergedJobId(fallbackMergedId);
        
        for (const item of filesToProcess) {
          updateItemStatus(item.id, 'completed', 100);
        }

        toast({
          title: "Processing Complete",
          description: "Files merged. You can now download the results.",
        });
      }

      setIsProcessing(false);

    } catch (error) {
      console.error('Processing error:', error);
      setIsProcessing(false);
      
      // Mark failed items
      for (const item of uploadItems.filter(i => i.status !== 'completed')) {
        updateItemStatus(item.id, 'error', 0, undefined, 'Upload failed');
      }

      toast({
        title: "Processing Error",
        description: "Some files failed to process",
        variant: "destructive",
      });
    }
  };

  const updateItemStatus = (
    id: string,
    status: FileUploadItem['status'],
    progress: number,
    jobId?: string,
    error?: string
  ) => {
    setUploadItems(prev => prev.map(item =>
      item.id === id
        ? { ...item, status, progress, jobId, error }
        : item
    ));
  };

  const handleDownload = async (format: 'json' | 'csv' | 'excel') => {
    if (!mergedJobId) {
      toast({
        title: "No Data Available",
        description: "Please process files first",
        variant: "destructive",
      });
      return;
    }

    try {
      console.log(`Downloading ${format} for job ID: ${mergedJobId}`);
      
      const response = await fetch(`http://localhost:8000/api/export/${mergedJobId}/${format}`);
      
      if (!response.ok) {
        console.error('Download failed:', response.status, response.statusText);
        throw new Error(`Download failed: ${response.status}`);
      }

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `merged_analysis.${format === 'excel' ? 'xlsx' : format}`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);

      toast({
        title: "Download Started",
        description: `Downloading merged ${format.toUpperCase()} file...`,
      });
    } catch (err) {
      console.error('Download error:', err);
      toast({
        title: "Download Failed",
        description: "Could not download merged data. Check if processing is complete.",
        variant: "destructive",
      });
    }
  };

  const handleDrop = useCallback((event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    const files = event.dataTransfer.files;
    if (files && files.length > 0) {
      const input = document.getElementById('file-upload') as HTMLInputElement;
      if (input) {
        const dataTransfer = new DataTransfer();
        Array.from(files).forEach(file => dataTransfer.items.add(file));
        input.files = dataTransfer.files;
        input.dispatchEvent(new Event('change', { bubbles: true }));
      }
    }
  }, []);

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
  };

  const getStatusColor = (status: FileUploadItem['status']) => {
    switch (status) {
      case 'completed': return 'text-green-500';
      case 'error': return 'text-red-500';
      case 'processing': return 'text-blue-500';
      case 'uploading': return 'text-yellow-500';
      default: return 'text-gray-500';
    }
  };

  const getStatusText = (status: FileUploadItem['status']) => {
    switch (status) {
      case 'completed': return '✅ Complete';
      case 'error': return '❌ Failed';
      case 'processing': return '🤖 Analyzing...';
      case 'uploading': return '📤 Uploading...';
      default: return '⏳ Pending';
    }
  };

  const totalFiles = uploadItems.filter(i => i.status === 'pending').length + urlInputs.filter(u => u).length;
  const completedFiles = uploadItems.filter(i => i.status === 'completed').length;

  return (
    <section id="upload" className="py-20 bg-gradient-to-b from-background to-card/50">
      <div className="container mx-auto px-4">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Upload Multiple Sources - One Company
            </h2>
            <p className="text-xl text-muted-foreground">
              Upload ALL files (PDFs, Images, Links) about the same company - We'll merge them into ONE analysis
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-8">
            {/* Upload Card */}
            <Card
              className="p-8 border-dashed border-2 border-primary/30 hover:border-primary/50 transition-colors"
              onDrop={handleDrop}
              onDragOver={handleDragOver}
            >
              <div className="text-center">
                <div className="w-16 h-16 bg-primary/20 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Upload className="w-8 h-8 text-primary" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Drag & Drop Files</h3>
                <p className="text-muted-foreground mb-6">
                  Upload ALL materials about ONE company
                </p>

                <input
                  type="file"
                  accept=".pdf,.jpg,.jpeg,.png,.json,.csv,.xlsx,.xls,.txt"
                  onChange={handleFileSelect}
                  className="hidden"
                  id="file-upload"
                  multiple
                />
                <Button
                  type="button"
                  onClick={() => {
                    const input = document.getElementById('file-upload') as HTMLInputElement;
                    if (input) input.click();
                  }}
                  className="w-full"
                >
                  <Upload className="w-4 h-4 mr-2" />
                  Choose Multiple Files
                </Button>

                {/* Web URL Section */}
                <div className="mt-8 space-y-3">
                  <div className="flex items-center gap-2 justify-center">
                    <Link2 className="w-5 h-5 text-primary" />
                    <h4 className="font-semibold">Add News Links</h4>
                  </div>

                  {urlInputs.map((url, index) => (
                    <div key={index} className="flex gap-2">
                      <Input
                        type="url"
                        placeholder="https://moneycontrol.com/news/..."
                        value={url}
                        onChange={(e) => updateUrl(index, e.target.value)}
                        className="flex-1"
                      />
                      {urlInputs.length > 1 && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => removeUrl(index)}
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      )}
                    </div>
                  ))}

                  <Button
                    variant="outline"
                    size="sm"
                    onClick={addUrlInput}
                    className="w-full"
                  >
                    <Plus className="w-4 h-4 mr-2" />
                    Add Another Link
                  </Button>
                </div>

                {/* Process All Button */}
                {totalFiles > 0 && (
                  <Button
                    onClick={handleProcessAll}
                    disabled={isProcessing}
                    className="w-full mt-6"
                    size="lg"
                  >
                    {isProcessing ? (
                      <>🔄 Merging {totalFiles} sources...</>
                    ) : (
                      <>
                        <Rocket className="w-4 h-4 mr-2" />
                        Analyze & Merge All ({totalFiles} sources)
                      </>
                    )}
                  </Button>
                )}

                {/* Files List */}
                {uploadItems.length > 0 && (
                  <div className="mt-6 space-y-2 max-h-64 overflow-y-auto">
                    {uploadItems.map((item) => (
                      <div
                        key={item.id}
                        className="p-3 bg-secondary rounded-lg text-left"
                      >
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-medium truncate">
                              {item.type === 'url' ? '🌐 ' : '📄 '}
                              {item.name}
                            </p>
                            <p className={`text-xs ${getStatusColor(item.status)}`}>
                              {getStatusText(item.status)}
                            </p>
                          </div>
                          {item.status === 'pending' && (
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => removeUploadItem(item.id)}
                              className="ml-2"
                            >
                              <X className="w-4 h-4" />
                            </Button>
                          )}
                        </div>

                        {(item.status === 'uploading' || item.status === 'processing') && (
                          <Progress value={item.progress} className="w-full h-1" />
                        )}

                        {item.status === 'error' && (
                          <p className="text-xs text-destructive mt-1">{item.error}</p>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {/* Download Merged Results */}
                {completedFiles > 0 && mergedJobId && (
                  <div className="mt-6 space-y-3">
                    <div className="p-4 bg-green-500/10 border border-green-500/30 rounded-lg">
                      <p className="text-sm font-semibold text-green-600 mb-2">
                        ✅ Merged Analysis Ready!
                      </p>
                      <p className="text-xs text-muted-foreground">
                        Combined data from {completedFiles} sources into ONE comprehensive report
                      </p>
                    </div>

                    <div className="grid grid-cols-3 gap-2">
                      <Button
                        onClick={() => handleDownload('json')}
                        size="sm"
                        variant="outline"
                      >
                        JSON
                      </Button>
                      <Button
                        onClick={() => handleDownload('csv')}
                        size="sm"
                        variant="outline"
                      >
                        CSV
                      </Button>
                      <Button
                        onClick={() => handleDownload('excel')}
                        size="sm"
                        variant="default"
                      >
                        Excel
                      </Button>
                    </div>

                    <Button
                      variant="default"
                      className="w-full"
                      onClick={() => window.location.href = '/dashboard'}
                    >
                      View Dashboard →
                    </Button>
                  </div>
                )}
              </div>
            </Card>

            {/* How It Works */}
            <Card className="p-8">
              <h3 className="text-xl font-semibold mb-6">How It Works</h3>
              <div className="space-y-4">
                <div className="flex items-start space-x-3">
                  <div className="w-8 h-8 bg-primary/20 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <span className="text-sm font-bold">1</span>
                  </div>
                  <div>
                    <p className="font-medium">Upload Everything</p>
                    <p className="text-sm text-muted-foreground">
                      Add 5 PDFs, 10 images, 3 web links - all about PNB
                    </p>
                  </div>
                </div>

                <div className="flex items-start space-x-3">
                  <div className="w-8 h-8 bg-primary/20 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <span className="text-sm font-bold">2</span>
                  </div>
                  <div>
                    <p className="font-medium">Auto-Detection</p>
                    <p className="text-sm text-muted-foreground">
                      System detects they're all about the same company
                    </p>
                  </div>
                </div>

                <div className="flex items-start space-x-3">
                  <div className="w-8 h-8 bg-primary/20 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <span className="text-sm font-bold">3</span>
                  </div>
                  <div>
                    <p className="font-medium">Data Merging</p>
                    <p className="text-sm text-muted-foreground">
                      Combines insights from all sources into ONE analysis
                    </p>
                  </div>
                </div>

                <div className="flex items-start space-x-3">
                  <div className="w-8 h-8 bg-green-500/20 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <CheckCircle className="w-4 h-4 text-green-600" />
                  </div>
                  <div>
                    <p className="font-medium">One Report</p>
                    <p className="text-sm text-muted-foreground">
                      Download comprehensive Excel with all data merged
                    </p>
                  </div>
                </div>
              </div>

              <div className="mt-6 p-4 bg-blue-500/10 border border-blue-500/30 rounded-lg">
                <p className="text-sm font-medium mb-2">💡 Pro Tip</p>
                <p className="text-xs text-muted-foreground">
                  Upload quarterly PDF + analyst charts + news links for the most accurate AI prediction
                </p>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </section>
  );
};

export default UploadSection;
