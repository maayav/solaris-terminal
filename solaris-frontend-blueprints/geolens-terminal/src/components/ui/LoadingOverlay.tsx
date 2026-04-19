// Loading Overlay Component
import { Loader2, Terminal } from 'lucide-react';

export function LoadingOverlay() {
  return (
    <div className="fixed inset-0 bg-background/80 backdrop-blur-sm z-[100] flex items-center justify-center">
      <div className="flex flex-col items-center gap-4">
        <div className="relative">
          <div className="w-16 h-16 rounded-lg bg-primary/10 flex items-center justify-center">
            <Terminal className="h-8 w-8 text-primary" />
          </div>
          <Loader2 className="absolute -bottom-1 -right-1 h-5 w-5 text-primary animate-spin" />
        </div>
        <div className="text-center">
          <p className="text-sm font-medium">Loading Events</p>
          <p className="text-xs text-muted-foreground">Connecting to GDELT...</p>
        </div>
      </div>
    </div>
  );
}

export function MapLoadingState() {
  return (
    <div className="absolute inset-0 bg-background/60 backdrop-blur-sm z-30 flex items-center justify-center">
      <div className="flex items-center gap-2 text-muted-foreground">
        <Loader2 className="h-4 w-4 animate-spin" />
        <span className="text-sm">Updating map...</span>
      </div>
    </div>
  );
}

export default LoadingOverlay;
