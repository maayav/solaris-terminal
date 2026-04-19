// Terminal Header Component - Main navigation bar
import { Activity, Settings, Bell, Terminal } from 'lucide-react';
import { TimeFilter } from '@/components/filters/TimeFilter';
import { RegionFilter } from '@/components/filters/RegionFilter';
import { StatsHeader } from '@/components/panels/StatsHeader';
import { Button } from '@/components/ui/button';
import type { GdeltEvent } from '@/types/event';

interface TerminalHeaderProps {
  events: GdeltEvent[];
  isLoading?: boolean;
}

export function TerminalHeader({ events, isLoading }: TerminalHeaderProps) {
  return (
    <header className="h-12 bg-terminal-header border-b border-terminal-border flex items-center justify-between px-4 z-[100]">
      {/* Left section - Logo & Branding */}
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded bg-primary flex items-center justify-center">
            <Terminal className="h-4 w-4 text-primary-foreground" />
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-semibold tracking-tight">SOLARIS</span>
            <span className="text-2xs text-muted-foreground -mt-0.5">TERMINAL</span>
          </div>
        </div>

        <div className="h-6 w-px bg-terminal-border" />

        {/* Filters */}
        <div className="flex items-center gap-2">
          <TimeFilter />
          <RegionFilter />
        </div>
      </div>

      {/* Center section - Stats */}
      <div className="flex-1 flex items-center justify-center h-full">
        <StatsHeader events={events} isLoading={isLoading} />
      </div>

      {/* Right section - Status & Actions */}
      <div className="flex items-center gap-3">
        {/* Connection status */}
        <div className="flex items-center gap-2 text-2xs">
          <div className="flex items-center gap-1.5">
            <div className="w-1.5 h-1.5 rounded-full bg-severity-positive animate-pulse" />
            <span className="text-muted-foreground">GDELT</span>
          </div>
        </div>

        <div className="h-6 w-px bg-terminal-border" />

        {/* Actions */}
        <Button variant="ghost" size="sm" className="h-7 w-7 p-0">
          <Bell className="h-4 w-4 text-muted-foreground" />
        </Button>
        <Button variant="ghost" size="sm" className="h-7 w-7 p-0">
          <Settings className="h-4 w-4 text-muted-foreground" />
        </Button>
      </div>
    </header>
  );
}

export default TerminalHeader;
