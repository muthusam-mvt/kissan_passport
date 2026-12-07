import React from 'react';
import { cn } from '@/lib/utils';

export interface StatCardProps {
  label: string;
  value: string | number;
  subtext?: string;
  accent?: 'emerald' | 'amber' | 'blue' | 'purple' | 'slate';
  className?: string;
  badge?: string;
}

export function StatCard({
  label,
  value,
  subtext,
  accent = 'slate',
  className,
  badge,
}: StatCardProps) {
  const accentClasses = {
    emerald: {
      label: 'text-emerald-700',
      value: 'text-emerald-700',
      badge: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    },
    amber: {
      label: 'text-amber-700',
      value: 'text-amber-600',
      badge: 'bg-amber-100 text-amber-800 border-amber-200',
    },
    blue: {
      label: 'text-blue-700',
      value: 'text-blue-700',
      badge: 'bg-blue-50 text-blue-800 border-blue-200',
    },
    purple: {
      label: 'text-purple-700',
      value: 'text-purple-700',
      badge: 'bg-purple-50 text-purple-800 border-purple-200',
    },
    slate: {
      label: 'text-slate-500',
      value: 'text-slate-900',
      badge: 'bg-slate-100 text-slate-800 border-slate-200',
    },
  }[accent];

  return (
    <div
      className={cn(
        'bg-white p-5 rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition flex flex-col justify-between',
        className
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <span className={cn('text-xs font-semibold uppercase tracking-wider', accentClasses.label)}>
          {label}
        </span>
        {badge && (
          <span
            className={cn(
              'text-xs font-bold px-2 py-0.5 rounded-full border leading-tight whitespace-nowrap',
              accentClasses.badge
            )}
          >
            {badge}
          </span>
        )}
      </div>

      <div className="mt-2">
        <p className={cn('text-2xl font-bold tracking-tight', accentClasses.value)}>
          {value}
        </p>
        {subtext && <p className="text-xs text-slate-500 mt-1">{subtext}</p>}
      </div>
    </div>
  );
}
