import { X, SlidersHorizontal } from 'lucide-react';
import { EventFilters, EventSeverity, EventCategory, EventStatus } from '../types/event';

interface FilterPanelProps {
  isOpen: boolean;
  onClose: () => void;
  filters: EventFilters;
  onFilterChange: (filters: EventFilters) => void;
}

const severityOptions: { value: EventSeverity; label: string; color: string }[] = [
  { value: 'critical', label: 'Critical', color: 'bg-red-500' },
  { value: 'high', label: 'High', color: 'bg-orange-500' },
  { value: 'medium', label: 'Medium', color: 'bg-yellow-500' },
  { value: 'low', label: 'Low', color: 'bg-blue-500' },
];

const categoryOptions: { value: EventCategory; label: string }[] = [
  { value: 'conflict', label: 'Conflict' },
  { value: 'diplomatic', label: 'Diplomatic' },
  { value: 'economic', label: 'Economic' },
  { value: 'environmental', label: 'Environmental' },
  { value: 'health', label: 'Health' },
  { value: 'political', label: 'Political' },
  { value: 'social', label: 'Social' },
  { value: 'technological', label: 'Technological' },
];

const statusOptions: { value: EventStatus; label: string }[] = [
  { value: 'active', label: 'Active' },
  { value: 'resolved', label: 'Resolved' },
  { value: 'pending', label: 'Pending' },
];

export function FilterPanel({ isOpen, onClose, filters, onFilterChange }: FilterPanelProps) {
  const handleSeverityChange = (severity: EventSeverity) => {
    onFilterChange({
      ...filters,
      severity: filters.severity === severity ? undefined : severity
    });
  };

  const handleCategoryChange = (category: EventCategory) => {
    onFilterChange({
      ...filters,
      category: filters.category === category ? undefined : category
    });
  };

  const handleStatusChange = (status: EventStatus) => {
    onFilterChange({
      ...filters,
      status: filters.status === status ? undefined : status
    });
  };

  const handleClearFilters = () => {
    onFilterChange({});
  };

  const hasActiveFilters = Object.keys(filters).length > 0;

  return (
    <>
      {/* Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40"
          onClick={onClose}
        />
      )}

      {/* Panel */}
      <aside className={`
        fixed right-0 top-0 bottom-0 w-80 z-50
        glass-panel border-l border-white/10
        transform transition-transform duration-300 ease-out overflow-y-auto
        ${isOpen ? 'translate-x-0' : 'translate-x-full'}
      `}>
        <div className="p-4 border-b border-white/5 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <SlidersHorizontal size={18} className="text-cyan-400" />
            <h2 className="font-semibold">Filters</h2>
          </div>
          <div className="flex items-center gap-2">
            {hasActiveFilters && (
              <button
                onClick={handleClearFilters}
                className="text-xs text-cyan-400 hover:text-cyan-300 transition-colors"
              >
                Clear all
              </button>
            )}
            <button
              onClick={onClose}
              className="p-2 hover:bg-white/5 rounded-lg transition-colors"
            >
              <X size={18} />
            </button>
          </div>
        </div>

        <div className="p-4 space-y-6">
          {/* Severity Filter */}
          <div>
            <h3 className="text-sm font-medium text-gray-400 mb-3">Severity</h3>
            <div className="space-y-2">
              {severityOptions.map((option) => (
                <button
                  key={option.value}
                  onClick={() => handleSeverityChange(option.value)}
                  className={`
                    w-full flex items-center gap-3 px-3 py-2 rounded-lg transition-all
                    ${filters.severity === option.value
                      ? 'bg-white/10 border border-cyan-500/30'
                      : 'hover:bg-white/5 border border-transparent'
                    }
                  `}
                >
                  <div className={`w-3 h-3 rounded-full ${option.color}`} />
                  <span className="text-sm">{option.label}</span>
                  {filters.severity === option.value && (
                    <span className="ml-auto text-cyan-400 text-xs">✓</span>
                  )}
                </button>
              ))}
            </div>
          </div>

          {/* Category Filter */}
          <div>
            <h3 className="text-sm font-medium text-gray-400 mb-3">Category</h3>
            <div className="grid grid-cols-2 gap-2">
              {categoryOptions.map((option) => (
                <button
                  key={option.value}
                  onClick={() => handleCategoryChange(option.value)}
                  className={`
                    px-3 py-2 rounded-lg text-sm transition-all
                    ${filters.category === option.value
                      ? 'bg-cyan-500/20 text-cyan-400 border border-cyan-500/30'
                      : 'bg-white/5 hover:bg-white/10 text-gray-300 border border-transparent'
                    }
                  `}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>

          {/* Status Filter */}
          <div>
            <h3 className="text-sm font-medium text-gray-400 mb-3">Status</h3>
            <div className="flex gap-2">
              {statusOptions.map((option) => (
                <button
                  key={option.value}
                  onClick={() => handleStatusChange(option.value)}
                  className={`
                    flex-1 px-3 py-2 rounded-lg text-sm transition-all
                    ${filters.status === option.value
                      ? 'bg-cyan-500/20 text-cyan-400 border border-cyan-500/30'
                      : 'bg-white/5 hover:bg-white/10 text-gray-300 border border-transparent'
                    }
                  `}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>

          {/* Date Range */}
          <div>
            <h3 className="text-sm font-medium text-gray-400 mb-3">Date Range</h3>
            <div className="space-y-2">
              <input
                type="date"
                value={filters.start_date || ''}
                onChange={(e) => onFilterChange({ ...filters, start_date: e.target.value || undefined })}
                className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-lg text-sm focus:outline-none focus:border-cyan-500/50"
                placeholder="Start date"
              />
              <input
                type="date"
                value={filters.end_date || ''}
                onChange={(e) => onFilterChange({ ...filters, end_date: e.target.value || undefined })}
                className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-lg text-sm focus:outline-none focus:border-cyan-500/50"
                placeholder="End date"
              />
            </div>
          </div>

          {/* Impact Score */}
          <div>
            <h3 className="text-sm font-medium text-gray-400 mb-3">Minimum Impact Score</h3>
            <input
              type="range"
              min="0"
              max="10"
              step="0.5"
              value={filters.min_impact_score || 0}
              onChange={(e) => {
                const value = parseFloat(e.target.value);
                onFilterChange({
                  ...filters,
                  min_impact_score: value > 0 ? value : undefined
                });
              }}
              className="w-full accent-cyan-500"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>0</span>
              <span className="text-cyan-400 font-medium">
                {filters.min_impact_score?.toFixed(1) || '0.0'}
              </span>
              <span>10</span>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
}
