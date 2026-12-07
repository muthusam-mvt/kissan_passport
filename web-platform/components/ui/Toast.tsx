import React from 'react';
import { cn } from '@/lib/utils';
import { CheckCircle, AlertCircle, AlertTriangle, Info, X } from 'lucide-react';

export interface ToastMessage {
  type: 'success' | 'error' | 'warning' | 'info';
  text: string;
}

interface ToastProps {
  message: ToastMessage | null;
  onClose: () => void;
  className?: string;
}

export function Toast({ message, onClose, className }: ToastProps) {
  if (!message) return null;

  const typeStyles = {
    success: 'bg-emerald-50 text-emerald-900 border-emerald-200',
    error: 'bg-rose-50 text-rose-900 border-rose-200',
    warning: 'bg-amber-50 text-amber-900 border-amber-200',
    info: 'bg-blue-50 text-blue-900 border-blue-200',
  }[message.type];

  const IconComponent = {
    success: CheckCircle,
    error: AlertCircle,
    warning: AlertTriangle,
    info: Info,
  }[message.type];

  return (
    <div
      className={cn(
        'p-4 rounded-xl text-sm border shadow-xs flex items-center justify-between gap-3 animate-in slide-in-from-top duration-200',
        typeStyles,
        className
      )}
    >
      <div className="flex items-center gap-2.5">
        <IconComponent className="w-4 h-4 shrink-0" />
        <span className="font-medium text-xs sm:text-sm">{message.text}</span>
      </div>
      <button
        onClick={onClose}
        className="p-1 rounded-md opacity-70 hover:opacity-100 hover:bg-black/5 transition"
      >
        <X className="w-3.5 h-3.5" />
      </button>
    </div>
  );
}
