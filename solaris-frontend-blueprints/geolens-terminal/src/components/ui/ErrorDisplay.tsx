// Error Display Component
import { AlertTriangle, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';

interface ErrorDisplayProps {
  message: string;
  onRetry?: () => void;
}

export function ErrorDisplay({ message, onRetry }: ErrorDisplayProps) {
  return (
    <div className="absolute inset-0 bg-background/90 z-30 flex items-center justify-center">
      <div className="terminal-panel p-6 max-w-md text-center">
        <AlertTriangle className="h-10 w-10 text-severity-warning mx-auto mb-4" />
        <h3 className="text-sm font-medium mb-2">Connection Error</h3>
        <p className="text-xs text-muted-foreground mb-4">{message}</p>
        {onRetry && (
          <Button 
            variant="outline" 
            size="sm" 
            onClick={onRetry}
            className="gap-2"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Retry
          </Button>
        )}
      </div>
    </div>
  );
}

export default ErrorDisplay;
