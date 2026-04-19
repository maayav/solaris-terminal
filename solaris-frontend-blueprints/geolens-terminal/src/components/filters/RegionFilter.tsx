// Region Filter Component
import { Globe, ChevronDown } from 'lucide-react';
import { useEventStore } from '@/store/eventStore';
import { REGION_BOUNDS } from '@/utils/eventHelpers';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Button } from '@/components/ui/button';
import type { Region } from '@/types/event';

const REGION_OPTIONS: { value: Region; label: string }[] = [
  { value: 'global', label: 'Global' },
  { value: 'north-america', label: 'North America' },
  { value: 'emea', label: 'EMEA' },
  { value: 'apac', label: 'Asia-Pacific' },
  { value: 'latam', label: 'Latin America' },
];

export function RegionFilter() {
  const { region, setRegion } = useEventStore();
  const currentRegion = REGION_BOUNDS[region];

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button 
          variant="ghost" 
          size="sm"
          className="h-8 px-3 bg-secondary/50 border border-terminal-border hover:bg-accent gap-2"
        >
          <Globe className="h-3.5 w-3.5 text-muted-foreground" />
          <span className="text-xs font-medium">{currentRegion.name}</span>
          <ChevronDown className="h-3 w-3 text-muted-foreground" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent
        align="start"
        className="bg-card border-terminal-border min-w-[140px] z-[200]"
      >
        {REGION_OPTIONS.map((option) => (
          <DropdownMenuItem
            key={option.value}
            onClick={() => setRegion(option.value)}
            className={region === option.value ? "bg-accent" : ""}
          >
            {option.label}
          </DropdownMenuItem>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

export default RegionFilter;
