import { cn } from '@/lib/utils';
import HUDPanel from './HUDPanel';

interface IntelItem {
  id: string;
  timestamp: string;
  type: 'alert' | 'update' | 'routine';
  message: string;
  source: string;
}

interface IntelFeedProps {
  items: IntelItem[];
  className?: string;
}

const IntelFeed = ({ items, className }: IntelFeedProps) => {
  return (
    <HUDPanel title="Intel Feed" className={cn('', className)} delay={300}>
      <div className="space-y-3 max-h-[200px] overflow-y-auto scrollbar-thin">
        {items.map((item, index) => (
          <div 
            key={item.id}
            className={cn(
              'flex flex-col gap-1 p-2 rounded-sm border-l-2 hud-interactive cursor-pointer',
              'transition-colors duration-200 hover:bg-void-surface/50',
              item.type === 'alert' && 'border-l-crimson-glow',
              item.type === 'update' && 'border-l-cyan-glow',
              item.type === 'routine' && 'border-l-text-muted'
            )}
            style={{ animationDelay: `${400 + index * 100}ms` }}
          >
            <div className="flex items-center justify-between">
              <span className="font-mono-data text-[10px] text-text-muted">
                {item.timestamp}
              </span>
              <span className="font-label text-[9px] uppercase tracking-wider text-text-muted">
                {item.source}
              </span>
            </div>
            <p className="font-label text-xs text-text-primary leading-relaxed">
              {item.message}
            </p>
          </div>
        ))}
      </div>
    </HUDPanel>
  );
};

export default IntelFeed;
