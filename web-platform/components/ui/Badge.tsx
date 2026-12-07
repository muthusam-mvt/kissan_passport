'use client';

import React from 'react';
import { cn } from '@/lib/utils';
import { Award } from 'lucide-react';
import { useTranslation } from '@/lib/i18n';

export type BadgeVariant =
  | 'default'
  | 'success'
  | 'warning'
  | 'info'
  | 'danger'
  | 'purple'
  | 'outline';

interface BadgeProps {
  children: React.ReactNode;
  variant?: BadgeVariant;
  className?: string;
  dot?: boolean;
}

export function Badge({ children, variant = 'default', className, dot = false }: BadgeProps) {
  const variantStyles: Record<BadgeVariant, string> = {
    default: 'bg-slate-100 text-slate-800 border-slate-200',
    success: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    warning: 'bg-amber-50 text-amber-800 border-amber-200',
    info: 'bg-blue-50 text-blue-800 border-blue-200',
    danger: 'bg-rose-50 text-rose-800 border-rose-200',
    purple: 'bg-purple-50 text-purple-800 border-purple-200',
    outline: 'bg-transparent text-slate-700 border-slate-300',
  };

  const dotStyles: Record<BadgeVariant, string> = {
    default: 'bg-slate-500',
    success: 'bg-emerald-500',
    warning: 'bg-amber-500',
    info: 'bg-blue-500',
    danger: 'bg-rose-500',
    purple: 'bg-purple-500',
    outline: 'bg-slate-400',
  };

  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold border transition-colors',
        variantStyles[variant],
        className
      )}
    >
      {dot && <span className={cn('w-1.5 h-1.5 rounded-full', dotStyles[variant])} />}
      {children}
    </span>
  );
}

export function StatusBadge({ status }: { status: string | null | undefined }) {
  const { t } = useTranslation();
  if (!status) return <Badge variant="default">{t('common.unknown')}</Badge>;

  const s = status.toUpperCase();
  const translated = t(`status.${status}`);
  const displayLabel = translated !== `status.${status}` ? translated : status.replace('_', ' ');

  switch (s) {
    case 'VERIFIED':
    case 'ACCEPTED':
    case 'SETTLED':
    case 'RECONCILED':
    case 'ACTIVE':
      return <Badge variant="success" dot>{displayLabel}</Badge>;

    case 'SUBMITTED':
    case 'UNDER_REVIEW':
    case 'PENDING':
    case 'DISPATCHED':
      return <Badge variant="warning" dot>{displayLabel}</Badge>;

    case 'REJECTED':
    case 'CANCELLED':
    case 'INACTIVE':
    case 'REVOKED':
    case 'DISABLED':
      return <Badge variant="danger" dot>{displayLabel}</Badge>;

    case 'GRADE A PREMIUM':
    case 'PREMIUM':
      return (
        <Badge variant="success" className="gap-1">
          <Award className="w-3 h-3 text-emerald-600" />
          <span>{displayLabel}</span>
        </Badge>
      );

    case 'GRADE A STANDARD':
    case 'STANDARD':
      return <Badge variant="info">{displayLabel}</Badge>;

    case 'GRADE B':
      return <Badge variant="warning">{displayLabel}</Badge>;

    default:
      return <Badge variant="default">{displayLabel}</Badge>;
  }
}
